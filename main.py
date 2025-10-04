#!/usr/bin/env python3
"""
Main entry point for Tender Researcher Agent
Launches the FastAPI application from the src directory
"""

import sys
import os

# Add src to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import and run the FastAPI app
from api import app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8000)))
