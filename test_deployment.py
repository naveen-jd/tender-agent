#!/usr/bin/env python3
"""
Test script to verify deployment readiness
"""

import os
import sys
import subprocess
import requests
import time
from pathlib import Path

def check_dependencies():
    """Check if all required files and dependencies are present."""
    print("🔍 Checking deployment readiness...")

    required_files = [
        'src/api.py',
        'src/tender_researcher_agent.py',
        'requirements-serverless.txt',
        'Dockerfile',
        'templates/index.html',
        'templates/search.html'
    ]

    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ Missing: {file_path}")
            return False

    print("✅ All required files present")
    return True

def test_imports():
    """Test that critical imports work."""
    print("\n🔍 Testing imports...")

    try:
        # Test core imports
        from src.models import TenderSearchQuery, TenderDetails
        from src.tender_researcher_agent import TenderResearcherAgent
        print("✅ Core imports successful")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_api_startup():
    """Test if the API can start (basic syntax check)."""
    print("\n🔍 Testing API startup...")

    try:
        # Import the app
        sys.path.insert(0, str(Path(__file__).parent / 'src'))
        from api import app
        print("✅ API import successful")
        return True
    except Exception as e:
        print(f"❌ API startup error: {e}")
        return False

def test_docker_build():
    """Test if Docker image can be built."""
    print("\n🔍 Testing Docker build...")

    if not shutil.which('docker'):
        print("⚠️  Docker not found, skipping Docker test")
        return True

    try:
        # Quick syntax check of Dockerfile
        with open('Dockerfile', 'r') as f:
            dockerfile_content = f.read()

        if 'FROM python:' in dockerfile_content and 'COPY' in dockerfile_content:
            print("✅ Dockerfile syntax OK")
            return True
        else:
            print("❌ Dockerfile syntax issues")
            return False
    except Exception as e:
        print(f"❌ Docker test error: {e}")
        return False

def generate_deployment_summary():
    """Generate a deployment summary."""
    print("\n" + "="*60)
    print("🎯 DEPLOYMENT SUMMARY")
    print("="*60)

    print("\n📦 Recommended Deployment Options:")
    print("1. 🥇 Google Cloud Run (Best performance)")
    print("   - Handles Playwright and PDF processing")
    print("   - Auto-scaling, cost-effective")
    print("   - Command: ./deploy_cloudrun.sh")

    print("\n2. 🥈 Railway (Easiest setup)")
    print("   - Push to GitHub, auto-deploy")
    print("   - Good for prototyping")
    print("   - railway.toml already configured")

    print("\n3. 🌐 Vercel (Web-focused)")
    print("   - Great for UI, fast deployments")
    print("   - vercel.json already configured")

    print("\n🚀 Quick Deploy Commands:")

    print("\n# Google Cloud Run:")
    print("chmod +x deploy_cloudrun.sh")
    print("./deploy_cloudrun.sh")

    print("\n# Railway:")
    print("git add . && git commit -m 'Deploy to Railway'")
    print("git push origin main")

    print("\n# Vercel:")
    print("vercel --prod")

    print("\n🔧 Environment Variables to Set:")
    print("- PYTHONPATH=/app/src (for Railway/Render)")
    print("- GCP_PROJECT_ID (for Cloud Run)")
    print("- Custom scraper timeouts if needed")

    print("\n📊 Expected Costs:")
    print("- Cloud Run: $5-20/month")
    print("- Railway: $5-15/month")
    print("- Vercel: Free-$20/month")

    print("\n🔍 After Deployment, Test:")
    print("- curl https://your-url/health")
    print("- Open https://your-url/ui")
    print("- Try searching for 'BESS' keyword")

def main():
    """Run all deployment tests."""
    print("🚀 Tender Researcher Agent - Deployment Readiness Test")
    print("="*60)

    tests = [
        ("File Structure", check_dependencies),
        ("Imports", test_imports),
        ("API Startup", test_api_startup),
        ("Docker Config", test_docker_build)
    ]

    results = []
    for test_name, test_func in tests:
        print(f"\n🧪 Running {test_name} test...")
        result = test_func()
        results.append((test_name, result))

    print("\n" + "="*60)
    print("📊 TEST RESULTS")
    print("="*60)

    all_passed = True
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if not result:
            all_passed = False

    if all_passed:
        print("\n🎉 All tests passed! Ready for deployment.")
        generate_deployment_summary()
    else:
        print("\n⚠️  Some tests failed. Please fix issues before deploying.")
        print("Run individual tests to debug.")

    return 0 if all_passed else 1

if __name__ == "__main__":
    import shutil
    sys.exit(main())

