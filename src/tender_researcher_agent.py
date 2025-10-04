import asyncio
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path

from .models import (
    TenderSearchQuery, TenderResearchResult, TenderSearchResult,
    TenderDetails, TenderSource, TenderMetadata
)
from .tn_tenders_scraper import TNTendersScraper
from .pdf_processor import PDFProcessor

logger = logging.getLogger(__name__)


class TenderResearcherAgent:
    """Main Tender Researcher Agent for aggregating tender opportunities across sources."""

    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path or Path(__file__).parent / "tender_sources.json"
        self.sources = self._load_sources()
        self.scrapers = {
            "tntenders": TNTendersScraper()
        }
        self.pdf_processor = PDFProcessor()
        self.metadata = self._load_metadata()

        logger.info("Tender Researcher Agent initialized")

    def _load_sources(self) -> Dict[str, TenderSource]:
        """Load tender sources from configuration file."""

        sources = {}

        try:
            if self.config_path.exists():
                with open(self.config_path, 'r') as f:
                    data = json.load(f)

                for source_data in data.get('sources', []):
                    source = TenderSource(**source_data)
                    if source.enabled:
                        sources[source.name] = source

            else:
                # Default TN tenders source
                sources["tntenders"] = TenderSource(
                    name="tntenders",
                    base_url="https://tntenders.gov.in/nicgep/app",
                    search_url_pattern="https://tntenders.gov.in/nicgep/app",
                    enabled=True,
                    region="tamil_nadu",
                    category="state_government"
                )

        except Exception as e:
            logger.error(f"Error loading sources configuration: {str(e)}")

        return sources

    def _load_metadata(self) -> TenderMetadata:
        """Load metadata from configuration file."""

        try:
            if self.config_path.exists():
                with open(self.config_path, 'r') as f:
                    data = json.load(f)

                return TenderMetadata(**data)
            else:
                return TenderMetadata()

        except Exception as e:
            logger.error(f"Error loading metadata: {str(e)}")
            return TenderMetadata()

    async def research_tenders(self, query: TenderSearchQuery) -> TenderResearchResult:
        """
        Perform comprehensive tender research based on the query.

        Args:
            query: TenderSearchQuery with search parameters

        Returns:
            TenderResearchResult containing all findings
        """

        start_time = datetime.now()
        logger.info(f"Starting tender research for keywords: {query.keywords}")

        all_search_results = []
        all_detailed_tenders = []
        sources_searched = []

        # Search across all enabled sources
        for source_name, source in self.sources.items():
            if query.sources and source_name not in query.sources:
                continue  # Skip if not in requested sources

            try:
                logger.info(f"Searching tenders in {source_name}")
                sources_searched.append(source_name)

                # Perform search for each keyword
                for keyword in query.keywords:
                    source_results = await self._search_source(source_name, keyword, query.max_results)
                    all_search_results.extend(source_results)

                    # Limit total results
                    if len(all_search_results) >= query.max_results:
                        break

                if len(all_search_results) >= query.max_results:
                    break

            except Exception as e:
                logger.error(f"Error searching {source_name}: {str(e)}")
                continue

        # Remove duplicates based on tender_id
        unique_results = self._deduplicate_results(all_search_results)

        # Get detailed information for top results
        if query.include_documents and unique_results:
            max_details = min(len(unique_results), 20)  # Limit detailed extraction
            detailed_urls = [result.url for result in unique_results[:max_details]]

            for url in detailed_urls:
                try:
                    source_name = self._get_source_from_url(url)
                    if source_name in self.scrapers:
                        details = await self.scrapers[source_name].get_tender_details(url)
                        if details:
                            all_detailed_tenders.append(details)
                except Exception as e:
                    logger.error(f"Error getting details for {url}: {str(e)}")
                    continue

        # Process PDF documents if requested
        if query.extract_pdf_content and all_detailed_tenders:
            all_detailed_tenders = await self._process_pdf_documents(all_detailed_tenders)

        # Generate insights
        insights = self._generate_insights(query, unique_results, all_detailed_tenders)

        # Calculate execution time
        execution_time = (datetime.now() - start_time).total_seconds()

        result = TenderResearchResult(
            query=query,
            search_results=unique_results,
            detailed_tenders=all_detailed_tenders,
            total_found=len(unique_results),
            sources_searched=sources_searched,
            execution_time=execution_time,
            insights=insights,
            timestamp=datetime.now()
        )

        logger.info(f"Tender research completed. Found {len(unique_results)} tenders, "
                   f"{len(all_detailed_tenders)} with details")

        return result

    async def _search_source(self, source_name: str, keyword: str, max_results: int) -> List[TenderSearchResult]:
        """Search a specific source for tenders."""

        if source_name not in self.scrapers:
            logger.warning(f"No scraper available for {source_name}")
            return []

        scraper = self.scrapers[source_name]

        try:
            results = await scraper.search_tenders(keyword, max_results)

            # Add source information to results
            for result in results:
                result.source = source_name
                if keyword.lower() not in [k.lower() for k in result.keywords_matched]:
                    result.keywords_matched.append(keyword)

            return results

        except Exception as e:
            logger.error(f"Error searching {source_name} for '{keyword}': {str(e)}")
            return []

    async def _process_pdf_documents(self, tenders: List[TenderDetails]) -> List[TenderDetails]:
        """Process PDF documents in tender details."""

        for tender in tenders:
            if tender.documents:
                # Filter to PDF documents
                pdf_docs = [doc for doc in tender.documents if doc.file_type.lower() == 'pdf']

                if pdf_docs:
                    logger.info(f"Processing {len(pdf_docs)} PDFs for tender {tender.tender_id}")
                    processed_docs = await self.pdf_processor.process_multiple_pdfs(pdf_docs)

                    # Update tender documents with processed versions
                    non_pdf_docs = [doc for doc in tender.documents if doc.file_type.lower() != 'pdf']
                    tender.documents = non_pdf_docs + processed_docs

                    # Extract tender info from PDF content
                    for doc in processed_docs:
                        if doc.content:
                            pdf_info = self.pdf_processor.extract_tender_info_from_text(doc.content)
                            doc.extracted_data.update(pdf_info)

                            # Update tender with extracted info if missing
                            self._update_tender_from_pdf_info(tender, pdf_info)

        return tenders

    def _update_tender_from_pdf_info(self, tender: TenderDetails, pdf_info: Dict[str, Any]):
        """Update tender details with information extracted from PDFs."""

        # Update tender ID if not set
        if not tender.tender_id and pdf_info.get('tender_id'):
            tender.tender_id = pdf_info['tender_id']

        # Update financial information
        if not tender.estimated_value and pdf_info.get('estimated_value'):
            tender.estimated_value = pdf_info['estimated_value']

        if not tender.tender_fee and pdf_info.get('tender_fee'):
            tender.tender_fee = pdf_info['tender_fee']

        if not tender.earnest_money_deposit and pdf_info.get('earnest_money_deposit'):
            tender.earnest_money_deposit = pdf_info['earnest_money_deposit']

        # Update dates if not set
        if not tender.closing_date and pdf_info.get('closing_date'):
            # Try to parse the date
            try:
                from dateutil import parser
                tender.closing_date = parser.parse(pdf_info['closing_date'], fuzzy=True)
            except:
                pass

        if not tender.opening_date and pdf_info.get('opening_date'):
            try:
                from dateutil import parser
                tender.opening_date = parser.parse(pdf_info['opening_date'], fuzzy=True)
            except:
                pass

        # Update eligibility criteria
        if not tender.eligibility_criteria and pdf_info.get('eligibility_criteria'):
            tender.eligibility_criteria = pdf_info['eligibility_criteria']

        # Update contact info
        if pdf_info.get('contact_info'):
            tender.contact_info.update(pdf_info['contact_info'])

    def _deduplicate_results(self, results: List[TenderSearchResult]) -> List[TenderSearchResult]:
        """Remove duplicate tender results based on tender_id and URL."""

        seen = set()
        unique_results = []

        for result in results:
            # Create a unique key
            key = (result.tender_id, result.url)

            if key not in seen:
                seen.add(key)
                unique_results.append(result)

        return unique_results

    def _get_source_from_url(self, url: str) -> str:
        """Determine source name from URL."""

        for source_name, source in self.sources.items():
            if source.base_url in url:
                return source_name

        return "unknown"

    def _generate_insights(self, query: TenderSearchQuery,
                          search_results: List[TenderSearchResult],
                          detailed_tenders: List[TenderDetails]) -> List[str]:
        """Generate insights from the research results."""

        insights = []

        if not search_results:
            insights.append("No tenders found matching the search criteria.")
            return insights

        # Basic statistics
        total_tenders = len(search_results)
        insights.append(f"Found {total_tenders} tender opportunities across {len(set(r.source for r in search_results))} sources")

        # Status distribution
        status_counts = {}
        for result in search_results:
            status = result.status.value if hasattr(result.status, 'value') else str(result.status)
            status_counts[status] = status_counts.get(status, 0) + 1

        if status_counts:
            status_info = ", ".join([f"{count} {status}" for status, count in status_counts.items()])
            insights.append(f"Tender status distribution: {status_info}")

        # Value analysis for detailed tenders
        if detailed_tenders:
            values = []
            for tender in detailed_tenders:
                if tender.estimated_value:
                    # Try to extract numeric value
                    import re
                    match = re.search(r'[\d,]+(?:\.\d+)?', str(tender.estimated_value))
                    if match:
                        try:
                            value = float(match.group().replace(',', ''))
                            values.append(value)
                        except:
                            pass

            if values:
                avg_value = sum(values) / len(values)
                max_value = max(values)
                min_value = min(values)
                insights.append(".2f")
                insights.append(".2f")
                insights.append(".2f")

        # Organization analysis
        organizations = {}
        for result in search_results:
            org = result.organization or "Unknown"
            organizations[org] = organizations.get(org, 0) + 1

        top_orgs = sorted(organizations.items(), key=lambda x: x[1], reverse=True)[:5]
        if top_orgs:
            org_info = ", ".join([f"{org} ({count})" for org, count in top_orgs])
            insights.append(f"Top organizations: {org_info}")

        # Keyword effectiveness
        keyword_matches = {}
        for result in search_results:
            for keyword in result.keywords_matched:
                keyword_matches[keyword] = keyword_matches.get(keyword, 0) + 1

        if len(query.keywords) > 1:
            keyword_effectiveness = []
            for keyword in query.keywords:
                count = keyword_matches.get(keyword, 0)
                keyword_effectiveness.append(f"'{keyword}': {count}")

            insights.append(f"Keyword effectiveness: {', '.join(keyword_effectiveness)}")

        # Closing date analysis
        upcoming_deadlines = []
        for result in search_results:
            if result.closing_date:
                days_until = (result.closing_date - datetime.now()).days
                if 0 <= days_until <= 30:  # Next 30 days
                    upcoming_deadlines.append((result.title[:50], days_until))

        if upcoming_deadlines:
            upcoming_deadlines.sort(key=lambda x: x[1])
            deadline_info = ", ".join([f"'{title}...' ({days}d)" for title, days in upcoming_deadlines[:3]])
            insights.append(f"Urgent deadlines: {deadline_info}")

        return insights

    async def get_tender_details(self, tender_url: str) -> Optional[TenderDetails]:
        """
        Get detailed information for a specific tender URL.

        Args:
            tender_url: URL of the tender

        Returns:
            TenderDetails object or None
        """

        source_name = self._get_source_from_url(tender_url)

        if source_name not in self.scrapers:
            logger.warning(f"No scraper available for source: {source_name}")
            return None

        try:
            details = await self.scrapers[source_name].get_tender_details(tender_url)

            if details and details.documents:
                # Process PDF documents
                details.documents = await self.pdf_processor.process_multiple_pdfs(details.documents)

            return details

        except Exception as e:
            logger.error(f"Error getting tender details from {tender_url}: {str(e)}")
            return None

