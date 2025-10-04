# 🚀 AWS Serverless Deployment Guide - Tender Researcher Agent

This guide provides a complete AWS serverless deployment using Lambda, API Gateway, DynamoDB, S3, and CloudFront.

## 🏗️ **Architecture Overview**

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   API Gateway   │────│   Lambda        │────│   DynamoDB      │
│                 │    │   (Container)   │    │   Cache         │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   CloudFront    │────│   S3 Bucket     │    │   Playwright    │
│   CDN           │    │   Static Assets │    │   Scraping      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📋 **Prerequisites**

### 1. AWS Account Setup
```bash
# Install AWS CLI
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install

# Configure AWS credentials
aws configure

# Verify configuration
aws sts get-caller-identity
```

### 2. Install AWS SAM CLI
```bash
# Linux
wget https://github.com/aws/aws-sam-cli/releases/latest/download/aws-sam-cli-linux-x86_64.zip
unzip aws-sam-cli-linux-x86_64.zip -d sam-installation
sudo ./sam-installation/install

# Verify installation
sam --version
```

### 3. Install Docker
```bash
# Required for building Lambda container images
sudo apt-get update
sudo apt-get install docker.io
sudo usermod -aG docker $USER
```

## 🚀 **One-Command Deployment**

```bash
# Make deployment script executable
chmod +x deploy-aws.sh

# Deploy everything (this may take 10-15 minutes first time)
./deploy-aws.sh
```

## 📊 **Detailed Manual Deployment**

### Step 1: Build and Push Container Image
```bash
# Get your AWS Account ID
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
REGION=us-east-1

# Create ECR repository
aws ecr create-repository --repository-name tender-researcher-agent --region ${REGION}

# Login to ECR
aws ecr get-login-password --region ${REGION} | docker login --username AWS --password-stdin ${ACCOUNT_ID}.dcr.ecr.${REGION}.amazonaws.com

# Build and push image
docker build -f Dockerfile.lambda -t tender-researcher-agent:latest .
docker tag tender-researcher-agent:latest ${ACCOUNT_ID}.dcr.ecr.${REGION}.amazonaws.com/tender-researcher-agent:latest
docker push ${ACCOUNT_ID}.dcr.ecr.${REGION}.amazonaws.com/tender-researcher-agent:latest
```

### Step 2: Deploy with SAM
```bash
# Build the application
sam build --template template.yaml

# Deploy to AWS
sam deploy \
    --template template.yaml \
    --stack-name tender-researcher-agent \
    --parameter-overrides "Stage=prod" \
    --capabilities CAPABILITY_IAM CAPABILITY_AUTO_EXPAND \
    --region us-east-1
```

## 🔧 **Configuration Options**

### Environment Variables
Set these in your SAM template or via AWS Console:

```yaml
Environment:
  Variables:
    DYNAMODB_TABLE: !Ref TenderCacheTable
    S3_BUCKET: !Ref StaticAssetsBucket
    CLOUDFRONT_URL: !Sub "https://${CloudFrontDistribution.DomainName}"
    PYTHONPATH: /var/task/src
    LOG_LEVEL: INFO
    MAX_CONCURRENT_SCRAPES: 3
    SCRAPER_TIMEOUT: 60
```

### Scaling Configuration
```yaml
# In template.yaml
Properties:
  MemorySize: 2048  # 2GB RAM for Playwright
  Timeout: 900      # 15 minutes for scraping
  ReservedConcurrentExecutions: 10  # Control costs
```

## 📊 **Cost Optimization**

### 1. Lambda Costs
- **Free tier**: 1M requests + 400,000 GB-seconds/month
- **Paid**: $0.0000166667 per GB-second + $0.20 per 1M requests
- **Estimated**: $10-30/month for moderate usage

### 2. DynamoDB Costs
- **Free tier**: 25GB storage + 200M requests/month
- **Paid**: $0.25/GB/month + $1.25 per million requests
- **Estimated**: $2-5/month

### 3. S3 Costs
- **Free tier**: 5GB storage + 20,000 GET requests
- **Paid**: $0.023/GB/month + $0.0004 per 1,000 requests
- **Estimated**: $1-3/month

### 4. API Gateway Costs
- **Free tier**: 1M requests/month
- **Paid**: $3.50 per million requests
- **Estimated**: $1-5/month

### 5. CloudFront Costs
- **Free tier**: 1TB data transfer + 10M requests
- **Paid**: $0.085/GB + $0.0075 per 10k requests
- **Estimated**: $2-8/month

**Total Estimated Cost**: $15-50/month for moderate usage

## 🔍 **Monitoring & Troubleshooting**

### View Application Logs
```bash
# Using SAM CLI
sam logs -n TenderResearcherFunction --stack-name tender-researcher-agent

# Using AWS CLI
aws logs tail /aws/lambda/tender-researcher-agent-prod --follow
```

### CloudWatch Metrics
```bash
# View Lambda metrics
aws cloudwatch get-metric-statistics \
    --namespace AWS/Lambda \
    --metric-name Duration \
    --start-time 2024-01-01T00:00:00Z \
    --end-time 2024-01-02T00:00:00Z \
    --period 3600 \
    --statistics Average \
    --dimensions Name=FunctionName,Value=tender-researcher-agent-prod
```

### Common Issues & Solutions

#### 1. Container Image Too Large
```bash
# Check image size
docker images tender-researcher-agent

# Optimize by using multi-stage builds or smaller base images
# Use python:3.11-slim instead of full image
```

#### 2. Timeout Errors
```bash
# Increase timeout in template.yaml
Timeout: 900  # 15 minutes

# Or optimize scraping code to be faster
```

#### 3. Memory Issues
```bash
# Increase memory allocation
MemorySize: 3072  # 3GB

# Monitor memory usage in CloudWatch
```

#### 4. Cold Start Issues
```bash
# Use provisioned concurrency
ReservedConcurrentExecutions: 5

# Or implement keep-warm strategy
```

## 🧪 **Testing Your Deployment**

### 1. Health Check
```bash
curl https://your-api-url/health
```

### 2. Test Research Endpoint
```bash
curl -X POST https://your-api-url/research \
  -H "Content-Type: application/json" \
  -d '{
    "keywords": ["BESS"],
    "max_results": 10,
    "include_documents": false
  }'
```

### 3. Test Web UI
```bash
open https://your-api-url/ui
```

### 4. Check CloudWatch Logs
```bash
sam logs -n TenderResearcherFunction --stack-name tender-researcher-agent --tail
```

## 🔄 **Updates & Rollbacks**

### Update Deployment
```bash
# Build new image
docker build -f Dockerfile.lambda -t tender-researcher-agent:v2 .
docker tag tender-researcher-agent:v2 ${ACCOUNT_ID}.dcr.ecr.${REGION}.amazonaws.com/tender-researcher-agent:v2
docker push ${ACCOUNT_ID}.dcr.ecr.${REGION}.amazonaws.com/tender-researcher-agent:v2

# Update SAM deployment
sam deploy --parameter-overrides "Stage=prod"
```

### Rollback
```bash
# Rollback to previous version
sam rollback --stack-name tender-researcher-agent
```

## 🔒 **Security Best Practices**

### 1. API Gateway Security
```yaml
# In template.yaml
Auth:
  ApiKeyRequired: true  # For production

# Or use Cognito
Auth:
  Authorizers:
    CognitoAuthorizer:
      UserPoolArn: !GetAtt UserPool.Arn
```

### 2. VPC Configuration
```yaml
# For enhanced security, put Lambda in VPC
VpcConfig:
  SecurityGroupIds:
    - !Ref LambdaSecurityGroup
  SubnetIds:
    - !Ref PrivateSubnet
```

### 3. IAM Permissions
- Use least privilege principle
- Separate roles for different functions
- Enable CloudTrail for auditing

## 📈 **Performance Optimization**

### 1. Caching Strategy
- DynamoDB for search results (24-hour cache)
- CloudFront for static assets
- Lambda container reuse for warm starts

### 2. Concurrent Execution
```yaml
# Control concurrency to manage costs
ReservedConcurrentExecutions: 10
```

### 3. Memory vs CPU Optimization
- 2GB RAM provides good balance for Playwright
- Consider ARM64 architecture for better price/performance

## 🎯 **Production Checklist**

- [ ] **Security**: Enable API keys or authentication
- [ ] **Monitoring**: Set up CloudWatch alarms
- [ ] **Logging**: Configure structured logging
- [ ] **Backup**: Enable DynamoDB point-in-time recovery
- [ ] **Scaling**: Set appropriate concurrency limits
- [ ] **Cost**: Configure billing alerts
- [ ] **CDN**: Verify CloudFront is working
- [ ] **Testing**: Test all endpoints thoroughly

## 💡 **Advanced Features**

### Custom Domain
```yaml
# Add to template.yaml
ApiGatewayDomain:
  Type: AWS::ApiGateway::DomainName
  Properties:
    DomainName: api.yourdomain.com
    CertificateArn: !Ref CertificateArn
```

### API Versioning
```yaml
# Use stages for versioning
sam deploy --parameter-overrides "Stage=v2"
```

### CI/CD Pipeline
```yaml
# GitHub Actions example
name: Deploy to AWS
on:
  push:
    branches: [ main ]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: aws-actions/setup-sam@v2
      - run: sam build
      - run: sam deploy --no-confirm-changeset
```

## 📞 **Support & Resources**

- **AWS SAM Documentation**: https://docs.aws.amazon.com/serverless-application-model/
- **Lambda Container Images**: https://docs.aws.amazon.com/lambda/latest/dg/images-create.html
- **API Gateway**: https://docs.aws.amazon.com/apigateway/
- **DynamoDB**: https://docs.aws.amazon.com/dynamodb/
- **CloudFront**: https://docs.aws.amazon.com/cloudfront/

---

**Total Setup Time**: 15-30 minutes
**Monthly Cost**: $15-50 for moderate usage
**Performance**: Sub-second for cached requests, 30-120 seconds for fresh searches
**Scalability**: Auto-scales to handle thousands of concurrent requests

Your Tender Researcher Agent is now fully deployed on AWS serverless infrastructure! 🎉

