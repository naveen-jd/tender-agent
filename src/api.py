import asyncio
import logging
import time
from typing import List, Dict, Any, Optional
from datetime import datetime

from fastapi import FastAPI, HTTPException, BackgroundTasks, Query
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi import Request
import uvicorn

from .models import (
    TenderSearchQuery, TenderResearchResult, TenderDetails,
    TenderAnalysisRequest, TenderAnalysisResult
)
from .tender_researcher_agent import TenderResearcherAgent
from .analyzer_agent import TenderAnalyzerAgent

# AWS cache is optional (only for AWS deployments)
try:
    from .aws_cache import aws_cache
    AWS_CACHE_AVAILABLE = True
except ImportError:
    AWS_CACHE_AVAILABLE = False
    print("AWS cache not available (boto3 not installed)")

# Initialize logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize agents
tender_agent = TenderResearcherAgent()
analyzer_agent = TenderAnalyzerAgent()

# Create FastAPI app
app = FastAPI(
    title="Tender Researcher Agent",
    description="AI-powered tender research and analysis system",
    version="1.0.0"
)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Tender Researcher Agent API",
        "version": "1.0.0",
        "endpoints": {
            "research": "/research - Search for tenders",
            "analyze": "/analyze - Analyze tender data",
            "details": "/details - Get tender details",
            "health": "/health - Health check",
            "ui": "/ui - Web interface"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "services": {
            "tender_agent": "available",
            "analyzer_agent": "available"
        }
    }


@app.post("/research", response_model=TenderResearchResult)
async def research_tenders(query: TenderSearchQuery):
    """
    Perform comprehensive tender research.

    Searches across configured tender sources for opportunities matching the given criteria.
    """
    start_time = time.time()

    try:
        logger.info(f"Research request received: keywords={query.keywords}, max_results={query.max_results}")

        # Validate input
        if not query.keywords:
            raise HTTPException(status_code=400, detail="At least one keyword is required")

        # Check cache first (if available)
        query_dict = query.dict()
        cached_result = None
        if AWS_CACHE_AVAILABLE:
            cached_result = await aws_cache.get_cached_search_results(query_dict)

        if cached_result:
            logger.info("Returning cached results")
            cached_result['cached'] = True
            return TenderResearchResult(**cached_result)

        # Perform research
        result = await tender_agent.research_tenders(query)

        # Cache the results (if available)
        result_dict = result.dict()
        if AWS_CACHE_AVAILABLE:
            await aws_cache.cache_search_results(query_dict, result_dict)

        # Log analytics (if available)
        processing_time = time.time() - start_time
        if AWS_CACHE_AVAILABLE:
            await aws_cache.log_search_request(query_dict, result.total_found, processing_time)

        logger.info(f"Research completed: found {result.total_found} tenders in {processing_time:.2f}s")
        result_dict['cached'] = False
        return result

    except Exception as e:
        logger.error(f"Research error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Research failed: {str(e)}")


@app.post("/analyze", response_model=TenderAnalysisResult)
async def analyze_tender(request: TenderAnalysisRequest):
    """
    Analyze tender data.

    Performs various types of analysis on tender information including validation,
    opportunity scoring, categorization, and risk assessment.
    """
    try:
        logger.info(f"Analysis request: tender_id={request.tender_data.tender_id}, type={request.analysis_type}")

        # Validate analysis type
        supported_types = ["validate", "score", "categorize", "risk_assess"]
        if request.analysis_type not in supported_types:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported analysis type. Supported: {', '.join(supported_types)}"
            )

        # Perform analysis
        result = await analyzer_agent.analyze_tender(request)

        logger.info(f"Analysis completed: tender_id={result.tender_id}")
        return result

    except Exception as e:
        logger.error(f"Analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.get("/details", response_model=TenderDetails)
async def get_tender_details(url: str = Query(..., description="Tender URL to fetch details for")):
    """
    Get detailed information for a specific tender URL.

    Retrieves comprehensive tender information including documents and extracted data.
    """
    try:
        logger.info(f"Details request: url={url}")

        if not url or not url.startswith(('http://', 'https://')):
            raise HTTPException(status_code=400, detail="Valid URL is required")

        # Get tender details
        details = await tender_agent.get_tender_details(url)

        if not details:
            raise HTTPException(status_code=404, detail="Tender details not found or could not be retrieved")

        logger.info(f"Details retrieved: tender_id={details.tender_id}")
        return details

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Details error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get tender details: {str(e)}")


@app.post("/batch-research")
async def batch_research_tenders(
    queries: List[TenderSearchQuery],
    background_tasks: BackgroundTasks
):
    """
    Perform batch tender research.

    Processes multiple research queries concurrently for improved performance.
    """
    try:
        logger.info(f"Batch research request: {len(queries)} queries")

        if not queries:
            raise HTTPException(status_code=400, detail="At least one query is required")

        if len(queries) > 10:
            raise HTTPException(status_code=400, detail="Maximum 10 queries allowed in batch")

        # Process queries concurrently
        async def process_query(query: TenderSearchQuery) -> TenderResearchResult:
            return await tender_agent.research_tenders(query)

        # Execute all queries
        results = await asyncio.gather(
            *[process_query(query) for query in queries],
            return_exceptions=True
        )

        # Handle exceptions in results
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Query {i} failed: {str(result)}")
                # Return error result for failed queries
                processed_results.append({
                    "error": f"Query failed: {str(result)}",
                    "query_index": i
                })
            else:
                processed_results.append(result)

        logger.info(f"Batch research completed: {len(processed_results)} results")
        return {
            "total_queries": len(queries),
            "successful_queries": len([r for r in processed_results if "error" not in r]),
            "results": processed_results
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Batch research error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Batch research failed: {str(e)}")


@app.post("/validate-batch")
async def validate_tenders_batch(
    tenders: List[TenderDetails],
    analysis_type: str = Query("validate", description="Type of analysis to perform")
):
    """
    Validate multiple tenders in batch.

    Performs the same analysis on multiple tender records concurrently.
    """
    try:
        logger.info(f"Batch validation request: {len(tenders)} tenders, type={analysis_type}")

        if not tenders:
            raise HTTPException(status_code=400, detail="At least one tender is required")

        if len(tenders) > 50:
            raise HTTPException(status_code=400, detail="Maximum 50 tenders allowed in batch")

        # Create analysis requests
        analysis_requests = [
            TenderAnalysisRequest(
                tender_data=tender,
                analysis_type=analysis_type
            ) for tender in tenders
        ]

        # Process analyses concurrently
        async def process_analysis(request: TenderAnalysisRequest) -> TenderAnalysisResult:
            return await analyzer_agent.analyze_tender(request)

        results = await asyncio.gather(
            *[process_analysis(request) for request in analysis_requests],
            return_exceptions=True
        )

        # Process results
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Analysis {i} failed: {str(result)}")
                processed_results.append({
                    "error": f"Analysis failed: {str(result)}",
                    "tender_index": i
                })
            else:
                processed_results.append(result)

        return {
            "total_tenders": len(tenders),
            "analysis_type": analysis_type,
            "results": processed_results
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Batch validation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Batch validation failed: {str(e)}")


@app.get("/sources")
async def get_sources():
    """Get information about configured tender sources."""
    try:
        sources_info = {}
        for name, source in tender_agent.sources.items():
            sources_info[name] = {
                "name": source.name,
                "base_url": source.base_url,
                "region": source.region,
                "category": source.category,
                "enabled": source.enabled
            }

        return {
            "sources": sources_info,
            "total_sources": len(sources_info),
            "enabled_sources": len([s for s in sources_info.values() if s["enabled"]])
        }

    except Exception as e:
        logger.error(f"Error getting sources: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get sources: {str(e)}")


@app.get("/ui", response_class=HTMLResponse)
async def web_interface(request: Request):
    """Web interface for tender research."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/ui/search")
async def search_interface(request: Request):
    """Search interface."""
    return templates.TemplateResponse("search.html", {"request": request})


@app.get("/ui/results")
async def results_interface(request: Request):
    """Results display interface."""
    return templates.TemplateResponse("results.html", {"request": request})


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    logger.info("Starting Tender Researcher Agent API")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down Tender Researcher Agent API")


if __name__ == "__main__":
    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
