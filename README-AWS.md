# 🚀 Tender Researcher Agent - AWS Serverless Deployment

Complete production-ready AWS serverless deployment using Lambda containers, API Gateway, DynamoDB, S3, and CloudFront.

## 🎯 **One-Click AWS Deployment**

```bash
# Clone and deploy
git clone <your-repo>
cd tender-researcher-agent

# Deploy everything to AWS
./deploy-aws.sh
```

That's it! Your Tender Researcher Agent will be live on AWS in 10-15 minutes.

## 🏗️ **AWS Architecture**

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  CloudFront │────│   API       │────│  Lambda     │
│     CDN     │    │  Gateway    │    │ Container   │
└─────────────┘    └─────────────┘    └─────────────┘
       │                   │                   │
       ▼                   ▼                   ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│     S3      │    │  DynamoDB   │    │ Playwright  │
│ Static      │    │   Cache     │    │ Scraping    │
│  Assets     │    │             │    │            │
└─────────────┘    └─────────────┘    └─────────────┘
```

## 📊 **AWS Services Used**

| Service | Purpose | Configuration |
|---------|---------|---------------|
| **Lambda** | Main application (FastAPI) | 2GB RAM, 15min timeout, container image |
| **API Gateway** | REST API endpoints | CORS enabled, 100 req/s throttling |
| **DynamoDB** | Search result caching | On-demand pricing, 24h TTL |
| **S3** | Static assets & PDFs | Private bucket, CloudFront access |
| **CloudFront** | CDN for assets | Global distribution, HTTPS |
| **ECR** | Container registry | Private repository |
| **CloudWatch** | Monitoring & logs | Alarms for errors & duration |
| **SAM** | Infrastructure as Code | Automated deployment |

## 🚀 **Quick Start**

### Prerequisites
```bash
# Install AWS CLI & SAM
pip install awscli aws-sam-cli
aws configure  # Your AWS credentials

# Install Docker
sudo apt install docker.io
```

### Deploy
```bash
# One command deployment
./deploy-aws.sh

# Get your URLs
API_URL=$(aws cloudformation describe-stacks --stack-name tender-researcher-agent --query 'Stacks[0].Outputs[?OutputKey==`ApiUrl`].OutputValue' --output text)
echo "🌐 API: $API_URL"
echo "🖥️  UI: $API_URL/ui"
```

## 🧪 **Test Your Deployment**

```bash
# Run comprehensive tests
python3 test-aws-deployment.py

# Manual testing
curl https://your-api-url/health
curl -X POST https://your-api-url/research \
  -H "Content-Type: application/json" \
  -d '{"keywords": ["BESS"], "max_results": 5}'
```

## 📈 **Performance & Costs**

### Performance
- **Cold Start**: ~30-60 seconds (Lambda container)
- **Warm Requests**: <1 second (cached results)
- **Fresh Search**: 30-120 seconds (scraping)
- **Concurrent**: Up to 1000+ requests (auto-scaling)

### Cost Estimate ($/month)
- **Lambda**: $10-25 (2GB RAM, moderate usage)
- **API Gateway**: $1-5 (requests)
- **DynamoDB**: $2-5 (caching)
- **S3 + CloudFront**: $3-10 (assets + CDN)
- **Total**: $15-50/month

**Free Tier Coverage**: First 1M requests + 400K GB-seconds free!

## 🔍 **Monitoring Dashboard**

### View Logs
```bash
# Real-time logs
sam logs -n TenderResearcherFunction --stack-name tender-researcher-agent --tail

# CloudWatch metrics
aws cloudwatch get-metric-statistics \
  --namespace AWS/Lambda \
  --metric-name Invocations \
  --start-time 2024-01-01T00:00:00Z \
  --end-time 2024-01-02T00:00:00Z \
  --statistics Sum \
  --dimensions Name=FunctionName,Value=tender-researcher-prod
```

### Cost Monitoring
```bash
# Daily cost report
./monitor-aws-costs.sh

# Set up billing alerts in AWS Console
# AWS Budgets → Create budget → $50/month alert
```

## 🔧 **Configuration**

### Environment Variables
```yaml
# In template.yaml or AWS Console
PYTHONPATH: /var/task/src
LOG_LEVEL: INFO
MAX_CONCURRENT_SCRAPES: 3
SCRAPER_TIMEOUT: 60
DYNAMODB_TABLE: tender-researcher-cache-prod
S3_BUCKET: tender-researcher-assets-123456789-prod
```

### Scaling Settings
```yaml
# Lambda concurrency
ReservedConcurrentExecutions: 5  # Reduce cold starts
Timeout: 900  # 15 minutes for scraping

# API Gateway throttling
ThrottlingBurstLimit: 100
ThrottlingRateLimit: 50
```

## 🔄 **Updates & Maintenance**

### Update Application
```bash
# Build new version
docker build -f Dockerfile.lambda -t tender-researcher-agent:v2 .
docker tag tender-researcher-agent:v2 [ACCOUNT_ID].dcr.ecr.us-east-1.amazonaws.com/tender-researcher-agent:v2
docker push [ACCOUNT_ID].dcr.ecr.us-east-1.amazonaws.com/tender-researcher-agent:v2

# Deploy update
sam deploy --parameter-overrides "Stage=prod"
```

### Rollback
```bash
sam rollback --stack-name tender-researcher-agent
```

## 🔒 **Security Features**

- ✅ **Private S3 buckets** (no public access)
- ✅ **CloudFront signed URLs** for assets
- ✅ **API Gateway throttling** (DDoS protection)
- ✅ **IAM least privilege** (minimal permissions)
- ✅ **HTTPS everywhere** (CloudFront + API Gateway)
- ✅ **Container scanning** (ECR vulnerability scans)

### Production Security
```yaml
# Add to template.yaml for production
Auth:
  ApiKeyRequired: true
  # Or
  Authorizers:
    CognitoAuthorizer:
      UserPoolArn: !GetAtt UserPool.Arn
```

## 📱 **API Endpoints**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/research` | POST | Search tenders |
| `/analyze` | POST | Analyze tender |
| `/details` | GET | Get tender details |
| `/batch-research` | POST | Batch search |
| `/ui` | GET | Web interface |
| `/docs` | GET | API documentation |

### Example API Calls

```bash
# Health check
curl https://your-api-url/health

# Search tenders
curl -X POST https://your-api-url/research \
  -H "Content-Type: application/json" \
  -d '{
    "keywords": ["BESS", "battery storage"],
    "max_results": 25,
    "include_documents": true
  }'

# Analyze tender
curl -X POST https://your-api-url/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "tender_data": {...},
    "analysis_type": "score"
  }'
```

## 🚨 **Troubleshooting**

### Common Issues

#### 1. **Deployment Fails**
```bash
# Check CloudFormation events
aws cloudformation describe-stack-events --stack-name tender-researcher-agent

# Check SAM build logs
sam build --debug
```

#### 2. **Lambda Timeout**
```bash
# Increase timeout in template.yaml
Timeout: 900  # 15 minutes

# Or optimize scraping
MAX_CONCURRENT_SCRAPES: 2
```

#### 3. **High Costs**
```bash
# Set concurrency limits
ReservedConcurrentExecutions: 10

# Monitor usage
./monitor-aws-costs.sh
```

#### 4. **Cold Starts**
```bash
# Use provisioned concurrency
ReservedConcurrentExecutions: 3

# Or implement keep-warm (ping /health every 5 minutes)
```

## 🎯 **Production Checklist**

- [x] **Infrastructure**: SAM template with all services
- [x] **Security**: IAM roles, private buckets, HTTPS
- [x] **Monitoring**: CloudWatch alarms and logs
- [x] **Scaling**: Auto-scaling configuration
- [x] **Caching**: DynamoDB for performance
- [x] **CDN**: CloudFront for global delivery
- [x] **Testing**: Comprehensive test suite
- [x] **Documentation**: Complete deployment guide
- [x] **Cost Control**: Budget alerts and monitoring

## 🎉 **Success Metrics**

After deployment, you should see:
- ✅ Health check returns `{"status": "healthy"}`
- ✅ Web UI loads at `/ui`
- ✅ API docs available at `/docs`
- ✅ Tender search returns results
- ✅ Analysis provides scoring
- ✅ CloudWatch shows successful invocations
- ✅ Costs stay within $50/month budget

## 📞 **Support**

- **AWS Documentation**: https://docs.aws.amazon.com/serverless-application-model/
- **SAM CLI**: https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/serverless-sam-cli-install.html
- **Lambda Containers**: https://docs.aws.amazon.com/lambda/latest/dg/images-create.html

---

**Deployment Time**: 10-15 minutes
**Monthly Cost**: $15-50
**Availability**: 99.9% (AWS SLA)
**Scalability**: Unlimited (pay per use)

**Your Tender Researcher Agent is now running on AWS serverless! 🎉**

Test it out: Search for "BESS" tenders and see the AI analysis in action!

