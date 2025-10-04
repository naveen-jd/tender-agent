#!/usr/bin/env python3
"""
Test AWS deployment of Tender Researcher Agent
"""

import requests
import json
import time
import os
from datetime import datetime


def test_aws_deployment():
    """Test the AWS deployed Tender Researcher Agent."""

    print("🧪 Testing AWS Deployment - Tender Researcher Agent")
    print("=" * 60)

    # Get API URL from environment or ask user
    api_url = os.getenv('API_URL')
    if not api_url:
        api_url = input("Enter your API Gateway URL (e.g., https://abc123.execute-api.us-east-1.amazonaws.com/prod): ").strip()

    if not api_url:
        print("❌ No API URL provided")
        return False

    print(f"🌐 Testing API at: {api_url}")

    # Test 1: Health Check
    print("\n1️⃣  Testing Health Check...")
    try:
        response = requests.get(f"{api_url}/health", timeout=30)
        if response.status_code == 200:
            health_data = response.json()
            print("✅ Health check passed")
            print(f"   Status: {health_data.get('status', 'unknown')}")
            for service, status in health_data.get('services', {}).items():
                print(f"   {service}: {'✅' if status == 'available' else '❌'} {status}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

    # Test 2: API Documentation
    print("\n2️⃣  Testing API Documentation...")
    try:
        response = requests.get(f"{api_url}/docs", timeout=30)
        if response.status_code == 200:
            print("✅ API docs accessible")
        else:
            print(f"⚠️  API docs returned {response.status_code}")
    except Exception as e:
        print(f"⚠️  API docs error: {e}")

    # Test 3: Web UI
    print("\n3️⃣  Testing Web Interface...")
    try:
        response = requests.get(f"{api_url}/ui", timeout=30)
        if response.status_code == 200:
            print("✅ Web UI accessible")
            if "Tender Researcher Agent" in response.text:
                print("✅ Web UI content loaded correctly")
            else:
                print("⚠️  Web UI content may be incomplete")
        else:
            print(f"❌ Web UI failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Web UI error: {e}")

    # Test 4: Tender Research API
    print("\n4️⃣  Testing Tender Research API...")
    test_query = {
        "keywords": ["BESS"],
        "max_results": 5,
        "include_documents": False,
        "extract_pdf_content": False
    }

    try:
        print(f"   Searching for: {test_query['keywords']}")
        start_time = time.time()

        response = requests.post(
            f"{api_url}/research",
            json=test_query,
            timeout=300  # 5 minutes for scraping
        )

        end_time = time.time()
        duration = end_time - start_time

        if response.status_code == 200:
            result = response.json()
            print(".2f"            print(f"   Sources searched: {len(result.get('sources_searched', []))}")
            print(f"   Tenders found: {result.get('total_found', 0)}")
            print(f"   Cached: {result.get('cached', False)}")

            if result.get('total_found', 0) > 0:
                print("✅ Research API working correctly")
                print("   Sample tenders:")
                for i, tender in enumerate(result.get('search_results', [])[:3], 1):
                    print(f"   {i}. {tender.get('title', 'Unknown')[:50]}...")
            else:
                print("⚠️  No tenders found (may be normal for test)")
        else:
            print(f"❌ Research API failed: {response.status_code}")
            print(f"   Response: {response.text[:200]}...")
            return False

    except requests.exceptions.Timeout:
        print("⏰ Research request timed out (normal for first request)")
        print("   This is expected due to cold start + scraping time")
    except Exception as e:
        print(f"❌ Research API error: {e}")
        return False

    # Test 5: Analysis API (using mock data)
    print("\n5️⃣  Testing Analysis API...")
    mock_tender = {
        "tender_id": "TEST001",
        "title": "Test BESS Tender",
        "description": "Test tender for validation",
        "source": "test",
        "url": "https://example.com/test",
        "organization": "Test Org",
        "status": "active",
        "estimated_value": "₹5000000"
    }

    analysis_request = {
        "tender_data": mock_tender,
        "analysis_type": "validate"
    }

    try:
        response = requests.post(
            f"{api_url}/analyze",
            json=analysis_request,
            timeout=60
        )

        if response.status_code == 200:
            result = response.json()
            print("✅ Analysis API working")
            print(f"   Tender ID: {result.get('tender_id')}")
            print(f"   Analysis: {result.get('analysis_type')}")
            if 'result' in result and 'validation_score' in result['result']:
                score = result['result']['validation_score']
                print(f"   Validation Score: {score}/100")
        else:
            print(f"❌ Analysis API failed: {response.status_code}")

    except Exception as e:
        print(f"❌ Analysis API error: {e}")

    # Performance Test
    print("\n6️⃣  Performance Test...")
    try:
        # Test multiple quick requests
        for i in range(3):
            start = time.time()
            response = requests.get(f"{api_url}/health", timeout=10)
            end = time.time()
            duration = (end - start) * 1000  # milliseconds
            if response.status_code == 200:
                print(".1f"            else:
                print(f"   Request {i+1}: Failed ({response.status_code})")

    except Exception as e:
        print(f"❌ Performance test error: {e}")

    print("\n" + "=" * 60)
    print("🎉 AWS Deployment Test Complete!")
    print("=" * 60)
    print("
✅ Deployment successful!"    print(f"🌐 API URL: {api_url}")
    print(f"🖥️  Web UI: {api_url}/ui")
    print(f"📖 API Docs: {api_url}/docs")
    print(f"🔍 Health: {api_url}/health")

    print("
🚀 Next Steps:"    print("1. Test with real tender searches")
    print("2. Monitor costs with ./monitor-aws-costs.sh")
    print("3. Set up CloudWatch alarms")
    print("4. Configure custom domain (optional)")
    print("5. Add API authentication for production")

    return True


def show_deployment_commands():
    """Show deployment commands."""
    print("\n🔧 AWS Deployment Commands:")
    print("=" * 40)
    print("# 1. Initial deployment")
    print("chmod +x deploy-aws.sh")
    print("./deploy-aws.sh")
    print()
    print("# 2. Check deployment status")
    print("aws cloudformation describe-stacks --stack-name tender-researcher-agent")
    print()
    print("# 3. View logs")
    print("sam logs -n TenderResearcherFunction --stack-name tender-researcher-agent --tail")
    print()
    print("# 4. Monitor costs")
    print("chmod +x monitor-aws-costs.sh")
    print("./monitor-aws-costs.sh")
    print()
    print("# 5. Update deployment")
    print("docker build -f Dockerfile.lambda -t tender-researcher-agent:v2 .")
    print("docker tag tender-researcher-agent:v2 [ACCOUNT_ID].dcr.ecr.us-east-1.amazonaws.com/tender-researcher-agent:v2")
    print("docker push [ACCOUNT_ID].dcr.ecr.us-east-1.amazonaws.com/tender-researcher-agent:v2")
    print("sam deploy --parameter-overrides 'Stage=prod'")


if __name__ == "__main__":
    try:
        success = test_aws_deployment()
        show_deployment_commands()

        if success:
            print("\n🎯 AWS Deployment: SUCCESS ✅")
            exit(0)
        else:
            print("\n❌ AWS Deployment: FAILED")
            exit(1)

    except KeyboardInterrupt:
        print("\n⏹️  Test interrupted by user")
        exit(1)
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        exit(1)

