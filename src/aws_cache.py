"""
AWS service integration for Tender Researcher Agent
"""

import os
import json
import hashlib
import time
from typing import Dict, Any, Optional, List
from datetime import datetime

import boto3
from botocore.exceptions import ClientError


class AWSCache:
    """AWS service integration using DynamoDB and S3"""

    def __init__(self):
        self.dynamodb_table = os.getenv('DYNAMODB_TABLE', 'tender-research-cache')
        self.s3_bucket = os.getenv('S3_BUCKET', 'tender-research-assets')
        self.cloudfront_url = os.getenv('CLOUDFRONT_URL', '')

        # Initialize AWS clients
        self.dynamodb = boto3.resource('dynamodb')
        self.s3_client = boto3.client('s3')
        self.table = self.dynamodb.Table(self.dynamodb_table)

    def _generate_search_key(self, query: Dict[str, Any]) -> str:
        """Generate a unique key for search queries."""
        # Create a deterministic key from search parameters
        key_data = {
            'keywords': sorted(query.get('keywords', [])),
            'max_results': query.get('max_results', 50),
            'sources': sorted(query.get('sources', []))
        }
        key_string = json.dumps(key_data, sort_keys=True)
        return hashlib.sha256(key_string.encode()).hexdigest()

    async def get_cached_search_results(self, query: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Get cached search results from DynamoDB."""
        try:
            search_key = self._generate_search_key(query)

            response = self.table.get_item(
                Key={
                    'search_key': search_key,
                    'timestamp': 0  # Always get the latest (we'll add sorting later)
                }
            )

            if 'Item' in response:
                item = response['Item']
                # Check if cache is still valid (24 hours)
                if time.time() - item.get('timestamp', 0) < 86400:
                    return json.loads(item['data'])

            return None

        except ClientError as e:
            print(f"Error retrieving from cache: {e}")
            return None

    async def cache_search_results(self, query: Dict[str, Any], results: Dict[str, Any]):
        """Cache search results in DynamoDB."""
        try:
            search_key = self._generate_search_key(query)

            self.table.put_item(
                Item={
                    'search_key': search_key,
                    'timestamp': int(time.time()),
                    'data': json.dumps(results),
                    'query_keywords': ','.join(query.get('keywords', [])),
                    'result_count': len(results.get('search_results', []))
                }
            )

        except ClientError as e:
            print(f"Error caching results: {e}")

    async def store_pdf_document(self, tender_id: str, filename: str, content: bytes) -> Optional[str]:
        """Store PDF document in S3."""
        try:
            key = f"pdfs/{tender_id}/{filename}"

            self.s3_client.put_object(
                Bucket=self.s3_bucket,
                Key=key,
                Body=content,
                ContentType='application/pdf',
                Metadata={
                    'tender_id': tender_id,
                    'uploaded_at': datetime.now().isoformat()
                }
            )

            # Return CloudFront URL if available, otherwise S3 URL
            if self.cloudfront_url:
                return f"{self.cloudfront_url}/{key}"
            else:
                return f"https://{self.s3_bucket}.s3.amazonaws.com/{key}"

        except ClientError as e:
            print(f"Error storing PDF in S3: {e}")
            return None

    async def get_pdf_url(self, tender_id: str, filename: str) -> Optional[str]:
        """Get PDF URL from S3."""
        try:
            key = f"pdfs/{tender_id}/{filename}"

            # Generate pre-signed URL (valid for 1 hour)
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': self.s3_bucket,
                    'Key': key
                },
                ExpiresIn=3600  # 1 hour
            )

            return url

        except ClientError as e:
            print(f"Error generating PDF URL: {e}")
            return None

    async def store_static_asset(self, key: str, content: bytes, content_type: str = 'text/html') -> Optional[str]:
        """Store static assets (HTML, CSS, JS) in S3."""
        try:
            self.s3_client.put_object(
                Bucket=self.s3_bucket,
                Key=f"static/{key}",
                Body=content,
                ContentType=content_type,
                CacheControl='max-age=3600'  # Cache for 1 hour
            )

            if self.cloudfront_url:
                return f"{self.cloudfront_url}/static/{key}"
            else:
                return f"https://{self.s3_bucket}.s3.amazonaws.com/static/{key}"

        except ClientError as e:
            print(f"Error storing static asset: {e}")
            return None

    async def log_search_request(self, query: Dict[str, Any], results_count: int, processing_time: float):
        """Log search requests for analytics."""
        try:
            # This could be stored in DynamoDB or sent to CloudWatch
            # For now, we'll just print to logs
            print(f"Search logged: keywords={query.get('keywords', [])}, "
                  f"results={results_count}, time={processing_time:.2f}s")

        except Exception as e:
            print(f"Error logging search: {e}")


# Global cache instance
aws_cache = AWSCache()

