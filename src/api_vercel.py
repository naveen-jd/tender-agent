"""
Lightweight Vercel API for Tender Researcher Agent
Uses mock/demo functionality to avoid timeout limits
"""

import time
from typing import List, Dict, Any, Optional
from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi import Request
from mangum import Mangum

from .models import TenderSearchQuery, TenderDetails, TenderAnalysisRequest
from .analyzer_agent import TenderAnalyzerAgent

# Initialize FastAPI app
app = FastAPI(
    title="Tender Researcher Agent (Vercel)",
    description="Lightweight demo version for Vercel deployment",
    version="1.0.0"
)

# Initialize analyzer (lightweight)
analyzer_agent = TenderAnalyzerAgent()

# Mock data for demo purposes
MOCK_TENDERS = [
    {
        "title": "Supply and Installation of Battery Energy Storage System (BESS) for Solar PV Plant",
        "tender_id": "TNEB/BESS/2024/001",
        "url": "https://tntenders.gov.in/nicgep/app?tenderId=TNEB/BESS/2024/001",
        "source": "tntenders",
        "description": "Tamil Nadu Electricity Board invites bids for the supply and installation of 5MW/10MWh Battery Energy Storage System for the solar photovoltaic plant located at Tirunelveli district.",
        "published_date": "2024-09-15T10:00:00Z",
        "closing_date": "2024-10-15T17:00:00Z",
        "estimated_value": "₹8,50,00,000",
        "organization": "Tamil Nadu Electricity Board (TNEB)",
        "location": "Tirunelveli District, Tamil Nadu",
        "status": "active"
    },
    {
        "title": "Design, Supply and Commissioning of 2MW Battery Energy Storage System",
        "tender_id": "TN/TANGEDCO/BESS/2024/045",
        "url": "https://tntenders.gov.in/nicgep/app?tenderId=TN/TANGEDCO/BESS/2024/045",
        "source": "tntenders",
        "description": "Tamil Nadu Generation and Distribution Corporation Limited requires design, supply, installation and commissioning of 2MW/4MWh BESS for grid stability and renewable energy integration.",
        "published_date": "2024-09-20T09:30:00Z",
        "closing_date": "2024-10-25T15:00:00Z",
        "estimated_value": "₹3,20,00,000",
        "organization": "Tamil Nadu Generation and Distribution Corporation Ltd (TANGEDCO)",
        "location": "Chennai, Tamil Nadu",
        "status": "active"
    },
    {
        "title": "Battery Energy Storage System for Microgrid Application",
        "tender_id": "TNEB/MICROGRID/BESS/2024/089",
        "url": "https://tntenders.gov.in/nicgep/app?tenderId=TNEB/MICROGRID/BESS/2024/089",
        "source": "tntenders",
        "description": "Supply and installation of 500kW/1MWh Battery Energy Storage System for rural electrification microgrid project in Ramanathapuram district.",
        "published_date": "2024-09-10T11:00:00Z",
        "closing_date": "2024-10-10T16:30:00Z",
        "estimated_value": "₹85,00,000",
        "organization": "Tamil Nadu Electricity Board (TNEB)",
        "location": "Ramanathapuram District, Tamil Nadu",
        "status": "active"
    }
]


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Tender Researcher Agent (Vercel Demo)",
        "version": "1.0.0",
        "note": "This is a lightweight demo version for Vercel. For full functionality, use Railway deployment.",
        "endpoints": {
            "research": "/research - Search tenders (mock data)",
            "analyze": "/analyze - Analyze tender data",
            "health": "/health - Health check",
            "ui": "/ui - Web interface"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "vercel-demo",
        "note": "Lightweight demo version - no scraping capabilities"
    }


@app.post("/research")
async def research_tenders(query: TenderSearchQuery):
    """
    Demo tender research using mock data.
    In production, this would scrape real tender websites.
    """
    start_time = time.time()

    # Simulate search delay
    time.sleep(0.5)

    # Filter mock data based on keywords
    results = []
    for tender in MOCK_TENDERS:
        if any(keyword.lower() in tender['title'].lower() or
               keyword.lower() in tender['description'].lower()
               for keyword in query.keywords):
            results.append(tender)

    # Limit results
    results = results[:query.max_results]

    response_data = {
        "query": query.dict(),
        "search_results": results,
        "total_found": len(results),
        "sources_searched": ["demo-database"],
        "execution_time": time.time() - start_time,
        "note": "This is demo data. Full scraping requires Railway deployment.",
        "cached": False
    }

    return response_data


@app.post("/analyze")
async def analyze_tender(request: TenderAnalysisRequest):
    """
    Analyze tender data using the analyzer agent.
    """
    try:
        result = await analyzer_agent.analyze_tender(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.get("/ui")
async def web_interface():
    """Simple demo web interface."""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Tender Researcher Agent - Vercel Demo</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body>
        <div class="container mt-5">
            <div class="row">
                <div class="col-12 text-center">
                    <h1 class="display-4">🎯 Tender Researcher Agent</h1>
                    <p class="lead">Vercel Demo Version</p>
                    <div class="alert alert-info">
                        <strong>Demo Mode:</strong> This is a lightweight demo using mock data.
                        For full scraping capabilities, deploy to Railway ($5/month).
                    </div>
                </div>
            </div>

            <div class="row mt-4">
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-body">
                            <h5 class="card-title">🚀 Test API</h5>
                            <p class="card-text">Try the demo API endpoints:</p>
                            <a href="/docs" class="btn btn-primary">API Documentation</a>
                            <button onclick="testHealth()" class="btn btn-outline-success ms-2">Test Health</button>
                        </div>
                    </div>
                </div>

                <div class="col-md-6">
                    <div class="card">
                        <div class="card-body">
                            <h5 class="card-title">💰 Upgrade Options</h5>
                            <p class="card-text">For full functionality:</p>
                            <ul class="list-unstyled">
                                <li>✅ Railway: $5/month (recommended)</li>
                                <li>✅ AWS: $15-50/month (enterprise)</li>
                                <li>❌ Vercel: Limited by 30s timeout</li>
                            </ul>
                        </div>
                    </div>
                </div>
            </div>

            <div class="row mt-4">
                <div class="col-12">
                    <div class="card">
                        <div class="card-header">
                            <h5>📊 Demo Tender Data</h5>
                        </div>
                        <div class="card-body">
                            <div class="table-responsive">
                                <table class="table table-striped">
                                    <thead>
                                        <tr>
                                            <th>Title</th>
                                            <th>Organization</th>
                                            <th>Value</th>
                                            <th>Status</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        <tr>
                                            <td>Supply and Installation of Battery Energy Storage System (BESS)</td>
                                            <td>TNEB</td>
                                            <td>₹8,50,00,000</td>
                                            <td><span class="badge bg-success">Active</span></td>
                                        </tr>
                                        <tr>
                                            <td>Design, Supply and Commissioning of 2MW BESS</td>
                                            <td>TANGEDCO</td>
                                            <td>₹3,20,00,000</td>
                                            <td><span class="badge bg-success">Active</span></td>
                                        </tr>
                                        <tr>
                                            <td>Battery Energy Storage System for Microgrid</td>
                                            <td>TNEB</td>
                                            <td>₹85,00,000</td>
                                            <td><span class="badge bg-success">Active</span></td>
                                        </tr>
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
        <script>
            async function testHealth() {
                try {
                    const response = await fetch('/health');
                    const data = await response.json();
                    alert('✅ Health Check Passed!\\nStatus: ' + data.status);
                } catch (error) {
                    alert('❌ Health Check Failed: ' + error.message);
                }
            }
        </script>
    </body>
    </html>
    """

    return HTMLResponse(content=html_content)


# Create Vercel handler
handler = Mangum(app, lifespan="off")


if __name__ == "__main__":
    # For local testing
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
