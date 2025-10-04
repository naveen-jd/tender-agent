#!/bin/bash
# Railway Deployment Script for Tender Researcher Agent

set -e

echo "🚂 Deploying Tender Researcher Agent to Railway"
echo "==============================================="

# Check if Railway CLI is installed
if ! command -v railway &> /dev/null; then
    echo "Installing Railway CLI..."
    curl -fsSL https://railway.app/install.sh | sh
fi

# Login to Railway (if not already logged in)
echo "🔐 Logging into Railway..."
railway login

# Initialize Railway project (if not already done)
if [ ! -f "railway.toml" ]; then
    echo "📁 No railway.toml found. Creating new Railway project..."
    echo "Please go to https://railway.app and create a new project"
    echo "Then connect your GitHub repository to Railway"
    echo ""
    echo "Railway will auto-detect your Python app and deploy it!"
    exit 0
fi

# Link to existing project (if railway.toml exists)
echo "🔗 Linking to Railway project..."
railway link

# Set environment variables
echo "⚙️  Setting environment variables..."
railway variables set PYTHONPATH=src
railway variables set LOG_LEVEL=INFO

# Deploy
echo "🚀 Deploying to Railway..."
railway up

# Get the deployment URL
echo "📊 Getting deployment information..."
railway domain

echo ""
echo "🎉 Deployment Complete!"
echo "======================"
echo ""
echo "🌐 Your app should be available at the domain shown above"
echo ""
echo "🧪 Test your deployment:"
echo "curl https://your-railway-url.up.railway.app/health"
echo ""
echo "🖥️  Web UI: https://your-railway-url.up.railway.app/ui"
echo "📖 API Docs: https://your-railway-url.up.railway.app/docs"
echo ""
echo "💰 Cost: $5/month (Hobby plan)"
echo ""
echo "📝 Railway automatically:"
echo "• Builds your Docker container"
echo "• Deploys to production"
echo "• Provides SSL certificates"
echo "• Handles scaling"
echo ""
echo "🎯 Next: Push code changes to GitHub to auto-deploy!"

