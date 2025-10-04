#!/bin/bash
# Vercel Deployment Script for Tender Researcher Agent

set -e

echo "▲ Deploying Tender Researcher Agent to Vercel"
echo "=============================================="

# Check if Vercel CLI is installed
if ! command -v vercel &> /dev/null; then
    echo "Installing Vercel CLI..."
    npm install -g vercel
fi

# Check if logged in to Vercel
if ! vercel whoami &> /dev/null; then
    echo "🔐 Please login to Vercel:"
    vercel login
fi

# Deploy to Vercel
echo "🚀 Deploying to Vercel..."
echo "Note: Vercel has a 30-second timeout limit for serverless functions"
echo "Heavy scraping operations may timeout - consider Railway for production"
echo ""

# Deploy with specific configuration
vercel --prod

# Get deployment URLs
echo ""
echo "🎉 Deployment Complete!"
echo "======================"
echo ""
echo "🌐 Vercel will show you the deployment URLs above"
echo ""
echo "🧪 Test your deployment:"
echo "curl https://your-vercel-url.vercel.app/health"
echo ""
echo "🖥️  Web UI: https://your-vercel-url.vercel.app/ui"
echo "📖 API Docs: https://your-vercel-url.vercel.app/docs"
echo ""
echo "💰 Cost: FREE (Hobby plan)"
echo "   - 100GB bandwidth/month"
echo "   - 100k serverless invocations/month"
echo "   - 100 hours build time/month"
echo ""
echo "⚠️  Limitations:"
echo "• 30-second function timeout"
echo "• 1008MB RAM limit"
echo "• No persistent storage"
echo ""
echo "💡 For heavy scraping, consider Railway ($5/month) instead"
echo ""
echo "🔄 To update: Just push to your Git branch, Vercel auto-deploys!"

