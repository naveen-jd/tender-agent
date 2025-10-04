#!/bin/bash
# AWS SAM Deployment Script for Tender Researcher Agent

set -e

# Configuration
STACK_NAME="tender-researcher-agent"
STAGE="prod"
REGION="${AWS_DEFAULT_REGION:-us-east-1}"
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

echo "🚀 Deploying Tender Researcher Agent to AWS"
echo "Account ID: ${ACCOUNT_ID}"
echo "Region: ${REGION}"
echo "Stack: ${STACK_NAME}"
echo "Stage: ${STAGE}"

# Check prerequisites
echo "📋 Checking prerequisites..."

if ! command -v sam &> /dev/null; then
    echo "❌ AWS SAM CLI not found. Install from: https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/serverless-sam-cli-install.html"
    exit 1
fi

if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found. Install Docker first."
    exit 1
fi

# Check AWS credentials
if ! aws sts get-caller-identity &> /dev/null; then
    echo "❌ AWS credentials not configured. Run 'aws configure' first."
    exit 1
fi

echo "✅ Prerequisites OK"

# Create ECR repository if it doesn't exist
echo "🏗️  Setting up ECR repository..."
aws ecr describe-repositories --repository-names tender-researcher-agent --region ${REGION} 2>/dev/null || \
aws ecr create-repository --repository-name tender-researcher-agent --region ${REGION} --image-scanning-configuration scanOnPush=true

# Build and push Docker image to ECR
echo "🏗️  Building Docker image..."
ECR_URI="${ACCOUNT_ID}.dcr.ecr.${REGION}.amazonaws.com/tender-researcher-agent"

# Login to ECR
aws ecr get-login-password --region ${REGION} | docker login --username AWS --password-stdin ${ECR_URI}

# Build for Lambda
docker build -f Dockerfile.lambda -t tender-researcher-agent:latest .

# Tag for ECR
docker tag tender-researcher-agent:latest ${ECR_URI}:latest

# Push to ECR
echo "📤 Pushing image to ECR..."
docker push ${ECR_URI}:latest

echo "✅ Image pushed to ECR"

# Build SAM application
echo "📦 Building SAM application..."
sam build --template template.yaml --parameter-overrides "Stage=${STAGE}"

# Deploy with SAM
echo "🚀 Deploying to AWS..."
sam deploy \
    --template template.yaml \
    --stack-name ${STACK_NAME} \
    --parameter-overrides "Stage=${STAGE}" \
    --capabilities CAPABILITY_IAM CAPABILITY_AUTO_EXPAND \
    --region ${REGION} \
    --no-confirm-changeset \
    --resolve-s3

# Get outputs
echo "📊 Getting deployment outputs..."
API_URL=$(aws cloudformation describe-stacks --stack-name ${STACK_NAME} --query 'Stacks[0].Outputs[?OutputKey==`ApiUrl`].OutputValue' --output text --region ${REGION})
BUCKET_NAME=$(aws cloudformation describe-stacks --stack-name ${STACK_NAME} --query 'Stacks[0].Outputs[?OutputKey==`BucketName`].OutputValue' --output text --region ${REGION})
CLOUDFRONT_URL=$(aws cloudformation describe-stacks --stack-name ${STACK_NAME} --query 'Stacks[0].Outputs[?OutputKey==`CloudFrontUrl`].OutputValue' --output text --region ${REGION})

echo ""
echo "🎉 Deployment Complete!"
echo "========================================"
echo "🌐 API URL: ${API_URL}"
echo "🖥️  Web UI: ${API_URL}/ui"
echo "📖 API Docs: ${API_URL}/docs"
echo "🔍 Health Check: ${API_URL}/health"
echo "🪣 S3 Bucket: ${BUCKET_NAME}"
echo "☁️  CloudFront: ${CLOUDFRONT_URL}"
echo "========================================"

# Test the deployment
echo ""
echo "🧪 Testing deployment..."
if curl -s "${API_URL}/health" > /dev/null; then
    echo "✅ Health check passed"
else
    echo "⚠️  Health check failed - deployment may still be in progress"
fi

echo ""
echo "📝 Next steps:"
echo "1. Test the API: curl '${API_URL}/health'"
echo "2. Open web UI: ${API_URL}/ui"
echo "3. Check CloudWatch logs for any issues"
echo "4. Monitor costs in AWS Cost Explorer"
echo ""
echo "💡 Useful AWS commands:"
echo "• View logs: sam logs -n TenderResearcherFunction --stack-name ${STACK_NAME}"
echo "• Update: sam deploy --parameter-overrides 'Stage=${STAGE}'"
echo "• Delete: aws cloudformation delete-stack --stack-name ${STACK_NAME}"

