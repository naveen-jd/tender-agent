# Tender Researcher Agent

An AI-powered microservice for intelligent government tender research and analysis, built as part of the AgentOrchestra hierarchical multi-agent framework. This agent combines web search, content scraping, PDF processing, and AI analysis to help identify and evaluate tender opportunities across multiple government sources.

## Features

- **Multi-Source Tender Search**: Search tenders across government websites including Tamil Nadu and other state portals
- **Advanced Web Scraping**: Playwright-based content extraction with intelligent parsing
- **PDF Document Processing**: Automatic extraction of tender details from PDF attachments
- **AI-Powered Analysis**: Intelligent validation, opportunity scoring, categorization, and risk assessment
- **RESTful API**: FastAPI-based microservice architecture with comprehensive endpoints
- **Web Interface**: User-friendly web UI for tender search and analysis
- **Concurrent Processing**: Handles multiple research tasks simultaneously
- **Comprehensive Testing**: Full test suite with mocks and integration tests

## Architecture

The Tender Researcher Agent consists of several key components:

- **TenderResearcherAgent**: Main orchestration class for tender research
- **TNTendersScraper**: Specialized scraper for Tamil Nadu government e-Procurement System
- **PDFProcessor**: Handles PDF document processing and content extraction
- **AnalyzerAgent**: AI-powered analysis for tender validation and opportunity scoring
- **API Layer**: FastAPI REST endpoints with web interface
- **Source Configuration**: JSON-based configuration for tender sources

## Installation

### Local Development

1. **Clone and setup**:
   ```bash
   cd tender_researcher_agent
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Install Playwright browsers**:
   ```bash
   playwright install
   ```

3. **Run the service**:
   ```bash
   python -m src.api
   ```

### Docker Deployment

1. **Build and run with Docker Compose**:
   ```bash
   docker-compose up --build
   ```

2. **Or build manually**:
   ```bash
   docker build -t tender-researcher-agent .
   docker run -p 8000:8000 tender-researcher-agent
   ```

## API Usage

The service provides a REST API with the following endpoints:

### Research Endpoint

Perform comprehensive tender research:

```bash
curl -X POST "http://localhost:8000/research" \
     -H "Content-Type: application/json" \
     -d '{
       "keywords": ["BESS", "battery storage"],
       "max_results": 25,
       "include_documents": true,
       "extract_pdf_content": true
     }'
```

**Parameters**:
- `keywords`: Array of search keywords
- `max_results`: Maximum search results (default: 50)
- `include_documents`: Whether to include document analysis (default: true)
- `extract_pdf_content`: Whether to extract PDF content (default: true)
- `sources`: Optional array of specific sources to search
- `categories`: Optional array of tender categories to filter

### Analysis Endpoint

Analyze tender data:

```bash
curl -X POST "http://localhost:8000/analyze" \
     -H "Content-Type: application/json" \
     -d '{
       "tender_data": {...},
       "analysis_type": "validate"
     }'
```

**Analysis Types**:
- `validate`: Comprehensive data validation
- `score`: Opportunity scoring and ranking
- `categorize`: Automatic category classification
- `risk_assess`: Risk analysis and mitigation suggestions

### Get Tender Details

Retrieve detailed information for a specific tender:

```bash
curl "http://localhost:8000/details?url=https://example.com/tender/123"
```

### Batch Operations

Process multiple tenders or research queries:

```bash
# Batch research
curl -X POST "http://localhost:8000/batch-research" \
     -H "Content-Type: application/json" \
     -d '[
       {"keywords": ["BESS"], "max_results": 10},
       {"keywords": ["solar power"], "max_results": 15}
     ]'

# Batch validation
curl -X POST "http://localhost:8000/validate-batch" \
     -H "Content-Type: application/json" \
     -d '[tender1_data, tender2_data]'
```

### Health Check

```bash
curl http://localhost:8000/health
```

## Web Interface

The agent includes a modern web interface accessible at `http://localhost:8000/ui`:

- **Home Page**: Overview and system statistics
- **Search Interface**: Interactive tender search with real-time results
- **Results Display**: Comprehensive tender listings with filtering and analysis

## Python API Usage

```python
from src.tender_researcher_agent import TenderResearcherAgent
from src.analyzer_agent import TenderAnalyzerAgent
from src.models import TenderSearchQuery

# Initialize agents
researcher = TenderResearcherAgent()
analyzer = TenderAnalyzerAgent()

# Create search query
query = TenderSearchQuery(
    keywords=["BESS", "battery energy storage"],
    max_results=25,
    include_documents=True,
    extract_pdf_content=True
)

# Perform research
import asyncio

async def main():
    results = await researcher.research_tenders(query)
    print(f"Found {results.total_found} tenders")

    # Analyze first tender
    if results.detailed_tenders:
        analysis = await analyzer.analyze_tender({
            "tender_data": results.detailed_tenders[0],
            "analysis_type": "score"
        })
        print(f"Opportunity score: {analysis.result.get('overall_score', 'N/A')}")

asyncio.run(main())
```

## Configuration

### Tender Sources

Configure tender sources in `src/tender_sources.json`:

```json
{
  "sources": [
    {
      "name": "tntenders",
      "base_url": "https://tntenders.gov.in/nicgep/app",
      "scraper_config": {
        "search_form_selector": "form[action*='SearchTender']",
        "search_input_selector": "input[name='keyword']",
        "submit_button_selector": "input[type='submit']"
      },
      "enabled": true,
      "region": "tamil_nadu",
      "category": "state_government"
    }
  ]
}
```

## Data Processing

### PDF Processing

The agent automatically processes PDF documents to extract tender information:

```python
from src.pdf_processor import PDFProcessor

processor = PDFProcessor()

# Process a PDF document
processed_doc = await processor.process_pdf_document(tender_document)

# Extract tender-specific information
if processed_doc.content:
    tender_info = processor.extract_tender_info_from_text(processed_doc.content)
    print(f"Extracted tender ID: {tender_info.get('tender_id')}")
```

## Testing

Run the comprehensive test suite:

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run all tests
pytest tests/

# Run with coverage
pip install pytest-cov
pytest --cov=src --cov-report=html tests/
```

## Security Considerations

- **Safe PDF Processing**: Isolated PDF processing environment
- **Input Validation**: All inputs validated using Pydantic models
- **Rate Limiting**: Should be implemented at the API gateway level
- **Content Sanitization**: Automatic cleaning of scraped content

## Performance

- **Concurrent Processing**: Multiple research tasks run simultaneously
- **Smart Scraping**: Limits concurrent browser instances
- **Efficient PDF Processing**: On-demand PDF content extraction
- **Memory Management**: Streams large content appropriately

## Future Enhancements

- **Additional Sources**: Integration with more state and central government portals
- **LLM Integration**: Enhanced analysis using GPT/Claude for tender evaluation
- **Vector Storage**: Semantic search with embeddings for tender matching
- **Persistent Memory**: PostgreSQL/Redis integration for caching
- **Advanced NLP**: Real entity extraction and tender requirement analysis
- **Observability**: Add OpenTelemetry tracing and metrics

## Dependencies

- **fastapi**: Web framework
- **uvicorn**: ASGI server
- **playwright**: Browser automation for scraping
- **PyPDF2/pdfplumber**: PDF processing libraries
- **beautifulsoup4**: HTML parsing
- **pydantic**: Data validation
- **pytest**: Testing framework

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

This project is part of the AgentOrchestra framework. See the main project license for details.

## Support

For issues and questions:
1. Check the test suite for examples
2. Review the API documentation
3. Open an issue with detailed information

