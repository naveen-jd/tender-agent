# 🚀 Tender Researcher Agent - Serverless Deployment Guide

This guide provides multiple serverless deployment options for the Tender Researcher Agent. Choose the option that best fits your needs and infrastructure preferences.

## 📊 Deployment Options Comparison

| Platform | Best For | Pros | Cons | Cost Estimate |
|----------|----------|------|------|---------------|
| **Google Cloud Run** ⭐ | Full-featured deployment | Best performance, handles Playwright, easy scaling | GCP account required | $0-50/month |
| **Railway** ⭐ | Quick deployment | Simple setup, good performance, persistent data | Not fully serverless | $5-15/month |
| **Render** | Simple hosting | Easy deployment, good for APIs | Limited customization | $7-25/month |
| **Vercel** | Web-focused | Great for UI, fast deployments | Limited for heavy scraping | Free-$20/month |
| **AWS Lambda** | Enterprise | Scalable, robust, full control | Complex setup | $0-30/month |

## 🥇 **Recommended: Google Cloud Run (Best Overall)**

### Prerequisites
- Google Cloud Platform account
- `gcloud` CLI installed and authenticated
- Docker installed locally

### Step-by-Step Deployment

1. **Set up Google Cloud Project**
   ```bash
   # Login to Google Cloud
   gcloud auth login

   # Set your project ID
   gcloud config set project YOUR_PROJECT_ID

   # Enable required APIs
   gcloud services enable cloudbuild.googleapis.com
   gcloud services enable run.googleapis.com
   gcloud services enable containerregistry.googleapis.com
   ```

2. **Update the deployment script**
   ```bash
   # Edit deploy_cloudrun.sh and replace 'your-gcp-project-id' with your actual project ID
   nano deploy_cloudrun.sh
   ```

3. **Deploy**
   ```bash
   chmod +x deploy_cloudrun.sh
   ./deploy_cloudrun.sh
   ```

4. **Access Your Application**
   - Web UI: `https://your-service-url/ui`
   - API Docs: `https://your-service-url/docs`
   - Health Check: `https://your-service-url/health`

### Cloud Run Configuration Details

- **Memory**: 2GB (handles Playwright and PDF processing)
- **CPU**: 2 vCPUs (for concurrent scraping)
- **Max Instances**: 10 (scales automatically)
- **Timeout**: 900s (15 minutes for long scraping operations)
- **Concurrency**: 20 requests per instance

## 🥈 **Alternative: Railway (Easiest Setup)**

### Prerequisites
- Railway account (https://railway.app)
- GitHub repository

### Step-by-Step Deployment

1. **Connect Repository**
   - Create new Railway project
   - Connect your GitHub repository
   - Railway will auto-detect Python application

2. **Configure Environment**
   ```bash
   # Railway will use railway.toml automatically
   # Add environment variables if needed:
   # PYTHONPATH=/app/src
   ```

3. **Deploy**
   - Push to main branch or deploy manually
   - Railway builds and deploys automatically

4. **Access Your Application**
   - URL provided by Railway
   - Web UI: `https://your-app.railway.app/ui`

## 🌐 **Web-Focused: Vercel (For UI + Light API)**

### Prerequisites
- Vercel account (https://vercel.com)
- GitHub repository

### Step-by-Step Deployment

1. **Install Vercel CLI**
   ```bash
   npm install -g vercel
   ```

2. **Deploy**
   ```bash
   # Login to Vercel
   vercel login

   # Deploy (will use vercel.json configuration)
   vercel --prod
   ```

3. **Configure for Serverless**
   - Vercel functions have 30s timeout limit
   - Heavy scraping may need optimization
   - Consider using external scraping service

## ☁️ **Enterprise: AWS Lambda + API Gateway**

### Prerequisites
- AWS account with Lambda, API Gateway, ECR access
- AWS CLI configured
- Docker for container images

### Step-by-Step Deployment

1. **Create ECR Repository**
   ```bash
   aws ecr create-repository --repository-name tender-researcher-agent
   ```

2. **Build and Push Image**
   ```bash
   # Get AWS account ID
   ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
   REGION=us-east-1

   # Build and tag
   docker build -t tender-researcher-agent .
   docker tag tender-researcher-agent:latest ${ACCOUNT_ID}.dcr.ecr.${REGION}.amazonaws.com/tender-researcher-agent:latest

   # Push to ECR
   aws ecr get-login-password --region ${REGION} | docker login --username AWS --password-stdin ${ACCOUNT_ID}.dcr.ecr.${REGION}.amazonaws.com
   docker push ${ACCOUNT_ID}.dcr.ecr.${REGION}.amazonaws.com/tender-researcher-agent:latest
   ```

3. **Create Lambda Function**
   - Use container image from ECR
   - Set memory to 2048 MB
   - Set timeout to 15 minutes
   - Add API Gateway trigger

## 🔧 **Optimization Tips for Serverless**

### 1. **Reduce Cold Start Times**
```python
# In api.py, add pre-warming
@app.on_event("startup")
async def startup_event():
    # Pre-load heavy dependencies
    from .tender_researcher_agent import TenderResearcherAgent
    # Cache agent instance
    app.state.agent = TenderResearcherAgent()
```

### 2. **Optimize for Size**
- Use `requirements-serverless.txt` (excludes heavy optional dependencies)
- Consider lazy loading of Playwright
- Use smaller base images

### 3. **Handle Timeouts**
```python
# For long-running operations, consider:
# - Streaming responses
# - Background processing with webhooks
# - Queue-based architecture
```

### 4. **Environment Variables**
```bash
# Set in your serverless platform:
export PYTHONPATH=/app/src
export MAX_CONCURRENT_SCRAPES=3  # Reduce for serverless
export SCRAPER_TIMEOUT=30  # Shorter timeouts
```

## 📊 **Cost Optimization**

### Cloud Run
- **Free tier**: 2 million requests/month
- **Pay per use**: $0.0001 per request + compute time
- **Typical cost**: $5-20/month for moderate usage

### Railway
- **Hobby plan**: $5/month (512MB RAM, 1GB storage)
- **Pro plan**: $15/month (8GB RAM, 32GB storage)

### Vercel
- **Free tier**: 100GB bandwidth, serverless functions
- **Pro plan**: $20/month (1000GB bandwidth)

## 🔍 **Monitoring & Logging**

### Cloud Run
```bash
# View logs
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=tender-researcher-agent"

# Monitor performance
gcloud monitoring dashboards create --config-from-file=dashboard.json
```

### Railway
- Built-in logs and metrics in dashboard
- Real-time monitoring
- Error tracking

## 🚨 **Troubleshooting Common Issues**

### 1. **Timeout Errors**
- Increase function timeout in serverless config
- Optimize scraping operations
- Consider breaking long operations into smaller tasks

### 2. **Memory Issues**
- Increase memory allocation (2GB minimum for Playwright)
- Optimize PDF processing
- Use streaming for large responses

### 3. **Cold Starts**
- Keep functions warm with scheduled pings
- Minimize dependencies
- Use provisioned concurrency (AWS Lambda)

### 4. **CORS Issues**
- Configure CORS in your serverless platform
- Add proper headers in FastAPI

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 🔐 **Security Considerations**

1. **API Authentication**
   - Add API key authentication for production
   - Use JWT tokens for user sessions

2. **Rate Limiting**
   - Implement rate limiting to prevent abuse
   - Use Redis or serverless-compatible caching

3. **Data Privacy**
   - Ensure proper handling of tender data
   - Implement data retention policies

4. **SSL/TLS**
   - All serverless platforms provide SSL certificates
   - No additional configuration needed

## 📞 **Support & Resources**

- **Google Cloud Run**: https://cloud.google.com/run/docs
- **Railway**: https://docs.railway.app/
- **Vercel**: https://vercel.com/docs
- **FastAPI Deployment**: https://fastapi.tiangolo.com/deployment/

## 🎯 **Quick Start Commands**

```bash
# For Cloud Run (recommended)
chmod +x deploy_cloudrun.sh
./deploy_cloudrun.sh

# For Railway
# Just push to GitHub, Railway handles the rest

# For Vercel
vercel --prod

# Test deployment
curl https://your-service-url/health
curl https://your-service-url/ui
```

Choose the platform that best fits your needs and budget. **Cloud Run** is recommended for the best balance of performance, ease of use, and cost-effectiveness for this application.

