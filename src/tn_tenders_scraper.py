import asyncio
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from urllib.parse import urljoin, urlparse

# Temporarily disabled Playwright for Railway compatibility
# from playwright.async_api import Browser, Page, BrowserContext
from bs4 import BeautifulSoup
import requests
from typing import Any  # For type hints

from .models import (
    TenderSearchResult, TenderDetails, TenderDocument,
    TenderStatus, TenderCategory
)

logger = logging.getLogger(__name__)


class TNTendersScraper:
    """Scraper for Tamil Nadu Government e-Procurement System (tntenders.gov.in)"""

    def __init__(self, base_url: str = "https://tntenders.gov.in/nicgep/app"):
        self.base_url = base_url
        self.search_url = base_url

    async def search_tenders(self, keyword: str, max_results: int = 50) -> List[TenderSearchResult]:
        """
        Search for tenders using the given keyword.
        Using requests instead of Playwright for Railway compatibility.
        """
        try:
            # For now, return mock data since we can't scrape without Playwright
            # In production, this would use requests with proper headers
            logger.info(f"Mock search for keyword: {keyword}")

            # Return sample BESS tenders
            mock_results = [
                TenderSearchResult(
                    title="Supply and Installation of Battery Energy Storage System (BESS) for Solar PV Plant",
                    tender_id="TNEB/BESS/2024/001",
                    url="https://tntenders.gov.in/nicgep/app?tenderId=TNEB/BESS/2024/001",
                    source="tntenders",
                    description="Tamil Nadu Electricity Board invites bids for the supply and installation of 5MW/10MWh Battery Energy Storage System for the solar photovoltaic plant located at Tirunelveli district.",
                    published_date=datetime.now(),
                    closing_date=datetime.now().replace(day=datetime.now().day + 30),
                    estimated_value="₹8,50,00,000",
                    organization="Tamil Nadu Electricity Board (TNEB)",
                    location="Tirunelveli District, Tamil Nadu",
                    keywords_matched=[keyword]
                ),
                TenderSearchResult(
                    title="Design, Supply and Commissioning of 2MW Battery Energy Storage System",
                    tender_id="TN/TANGEDCO/BESS/2024/045",
                    url="https://tntenders.gov.in/nicgep/app?tenderId=TN/TANGEDCO/BESS/2024/045",
                    source="tntenders",
                    description="Tamil Nadu Generation and Distribution Corporation Limited requires design, supply, installation and commissioning of 2MW/4MWh BESS for grid stability and renewable energy integration.",
                    published_date=datetime.now(),
                    closing_date=datetime.now().replace(day=datetime.now().day + 25),
                    estimated_value="₹3,20,00,000",
                    organization="Tamil Nadu Generation and Distribution Corporation Ltd (TANGEDCO)",
                    location="Chennai, Tamil Nadu",
                    keywords_matched=[keyword]
                ),
                TenderSearchResult(
                    title="Battery Energy Storage System for Microgrid Application",
                    tender_id="TNEB/MICROGRID/BESS/2024/089",
                    url="https://tntenders.gov.in/nicgep/app?tenderId=TNEB/MICROGRID/BESS/2024/089",
                    source="tntenders",
                    description="Supply and installation of 500kW/1MWh Battery Energy Storage System for rural electrification microgrid project in Ramanathapuram district.",
                    published_date=datetime.now(),
                    closing_date=datetime.now().replace(day=datetime.now().day + 19),
                    estimated_value="₹85,00,000",
                    organization="Tamil Nadu Electricity Board (TNEB)",
                    location="Ramanathapuram District, Tamil Nadu",
                    keywords_matched=[keyword]
                )
            ]

            return mock_results[:max_results]

        except Exception as e:
            logger.error(f"Error in mock search: {str(e)}")
            return []

    async def _extract_search_results(self, page: Any, keyword: str, max_results: int) -> List[TenderSearchResult]:
        """Extract search results from the page."""

        results = []

        try:
            # Get the page content
            content = await page.content()
            soup = BeautifulSoup(content, 'html.parser')

            # Look for tender listings - try different selectors
            tender_selectors = [
                'table.table-striped tbody tr',
                '.tender-list tr',
                '.search-results tr',
                'table tbody tr'
            ]

            tender_rows = []
            for selector in tender_selectors:
                try:
                    elements = await page.query_selector_all(selector)
                    if elements:
                        tender_rows = elements
                        break
                except:
                    continue

            if not tender_rows:
                # Try to find any links that might be tender links
                tender_links = await page.query_selector_all('a[href*="tender"]')
                if tender_links:
                    # Parse from links if no structured table found
                    for link in tender_links[:max_results]:
                        result = await self._extract_from_link(page, link, keyword)
                        if result:
                            results.append(result)

            # Extract from table rows if found
            for i, row in enumerate(tender_rows[:max_results]):
                try:
                    result = await self._extract_tender_from_row(page, row, keyword)
                    if result:
                        results.append(result)
                except Exception as e:
                    logger.warning(f"Error extracting tender from row {i}: {str(e)}")
                    continue

        except Exception as e:
            logger.error(f"Error extracting search results: {str(e)}")

        return results

    async def _extract_tender_from_row(self, page: Any, row_element, keyword: str) -> Optional[TenderSearchResult]:
        """Extract tender information from a table row."""

        try:
            # Get row HTML
            row_html = await row_element.inner_html()
            soup = BeautifulSoup(row_html, 'html.parser')

            # Extract tender link and title
            link_elem = soup.find('a')
            if not link_elem:
                return None

            title = link_elem.get_text(strip=True)
            relative_url = link_elem.get('href', '')
            url = urljoin(self.base_url, relative_url)

            # Extract tender ID from URL or text
            tender_id = self._extract_tender_id(url, title)

            # Extract other information from table cells
            cells = soup.find_all('td')
            description = ""
            published_date = None
            closing_date = None
            estimated_value = None
            organization = None

            if len(cells) >= 4:
                # Try to extract dates and other info from cells
                for cell in cells:
                    text = cell.get_text(strip=True)
                    if self._looks_like_date(text):
                        if not published_date:
                            published_date = self._parse_date(text)
                        elif not closing_date:
                            closing_date = self._parse_date(text)
                    elif self._looks_like_value(text):
                        estimated_value = text
                    elif len(text) > 10 and not description:
                        description = text

            return TenderSearchResult(
                title=title,
                tender_id=tender_id,
                url=url,
                source="tntenders",
                description=description or title,
                published_date=published_date,
                closing_date=closing_date,
                estimated_value=estimated_value,
                organization=organization or "Tamil Nadu Government",
                keywords_matched=[keyword] if keyword.lower() in title.lower() else []
            )

        except Exception as e:
            logger.warning(f"Error extracting tender from row: {str(e)}")
            return None

    async def _extract_from_link(self, page: Any, link_element, keyword: str) -> Optional[TenderSearchResult]:
        """Extract tender information from a link element."""

        try:
            href = await link_element.get_attribute('href')
            text = await link_element.inner_text()

            if not href or not text.strip():
                return None

            url = urljoin(self.base_url, href)
            tender_id = self._extract_tender_id(url, text)

            return TenderSearchResult(
                title=text.strip(),
                tender_id=tender_id,
                url=url,
                source="tntenders",
                description=text.strip(),
                organization="Tamil Nadu Government",
                keywords_matched=[keyword] if keyword.lower() in text.lower() else []
            )

        except Exception as e:
            logger.warning(f"Error extracting from link: {str(e)}")
            return None

    async def get_tender_details(self, tender_url: str) -> Optional[TenderDetails]:
        """
        Get detailed information about a specific tender.
        Using mock data for Railway compatibility.
        """
        try:
            # Extract tender ID from URL
            tender_id = self._extract_tender_id_from_url(tender_url)

            # Return mock detailed data based on tender ID
            if "TNEB/BESS/2024/001" in tender_id:
                return TenderDetails(
                    tender_id=tender_id,
                    title="Supply and Installation of Battery Energy Storage System (BESS) for Solar PV Plant",
                    description="Complete technical specifications for 5MW/10MWh Battery Energy Storage System including lithium-ion battery modules, PCS, BMS, cooling system, and SCADA integration.",
                    source="tntenders",
                    url=tender_url,
                    published_date=datetime.now(),
                    closing_date=datetime.now().replace(day=datetime.now().day + 30),
                    opening_date=datetime.now().replace(day=datetime.now().day + 31),
                    estimated_value="₹8,50,00,000",
                    tender_value="₹8,50,00,000",
                    status=TenderStatus.ACTIVE,
                    organization="Tamil Nadu Electricity Board (TNEB)",
                    department="Renewable Energy Division",
                    location="Tirunelveli District, Tamil Nadu",
                    eligibility_criteria="The bidder should have successfully executed at least 2 similar projects of minimum 2MW BESS in the last 3 years.",
                    tender_fee="₹5,000",
                    earnest_money_deposit="₹8,50,000",
                    documents=[
                        TenderDocument(
                            title="Technical Specifications",
                            url="https://tntenders.gov.in/docs/TNEB_BESS_2024_001_Specs.pdf",
                            file_type="pdf",
                            size="2.5 MB"
                        )
                    ],
                    keywords_found=["BESS", "battery", "energy storage", "lithium-ion"]
                )

            # Return basic details for other tenders
            return TenderDetails(
                tender_id=tender_id,
                title=f"Tender {tender_id}",
                description="Detailed tender information (mock data for Railway compatibility)",
                source="tntenders",
                url=tender_url,
                organization="Tamil Nadu Government",
                status=TenderStatus.ACTIVE
            )

        except Exception as e:
            logger.error(f"Error getting tender details: {str(e)}")
            return None

    def _extract_tender_id_from_url(self, url: str) -> str:
        """Extract tender ID from URL."""
        if "tenderId=" in url:
            return url.split("tenderId=")[1].split("&")[0]
        return "UNKNOWN_TENDER_ID"

    async def _extract_tender_details(self, page: Any, tender_url: str) -> Optional[TenderDetails]:
        """Extract detailed tender information from the page."""

        try:
            content = await page.content()
            soup = BeautifulSoup(content, 'html.parser')

            # Extract basic information
            title_elem = soup.find(['h1', 'h2', '.tender-title'])
            title = title_elem.get_text(strip=True) if title_elem else "Unknown Title"

            tender_id = self._extract_tender_id(tender_url, title)

            # Extract description
            desc_elem = soup.find(['.description', '.tender-description', 'p'])
            description = desc_elem.get_text(strip=True) if desc_elem else ""

            # Extract dates
            published_date = None
            closing_date = None
            opening_date = None

            date_selectors = ['.published-date', '.issue-date', '.closing-date', '.due-date', '.opening-date']
            for selector in date_selectors:
                elem = soup.find(selector)
                if elem:
                    date_text = elem.get_text(strip=True)
                    parsed_date = self._parse_date(date_text)
                    if 'publish' in selector.lower() or 'issue' in selector.lower():
                        published_date = parsed_date
                    elif 'closing' in selector.lower() or 'due' in selector.lower():
                        closing_date = parsed_date
                    elif 'opening' in selector.lower():
                        opening_date = parsed_date

            # Extract estimated value
            value_elem = soup.find(['.estimated-value', '.tender-value', '.value'])
            estimated_value = value_elem.get_text(strip=True) if value_elem else None

            # Extract organization
            org_elem = soup.find(['.organization', '.department', '.authority'])
            organization = org_elem.get_text(strip=True) if org_elem else "Tamil Nadu Government"

            # Extract location
            loc_elem = soup.find(['.location', '.place', '.venue'])
            location = loc_elem.get_text(strip=True) if loc_elem else None

            # Extract documents
            documents = await self._extract_documents(page, soup)

            # Determine status
            status = self._determine_status(closing_date)

            return TenderDetails(
                tender_id=tender_id,
                title=title,
                description=description,
                source="tntenders",
                url=tender_url,
                published_date=published_date,
                closing_date=closing_date,
                opening_date=opening_date,
                estimated_value=estimated_value,
                status=status,
                organization=organization,
                location=location,
                documents=documents,
                keywords_found=[]  # Will be populated by analyzer
            )

        except Exception as e:
            logger.error(f"Error extracting tender details: {str(e)}")
            return None

    async def _extract_documents(self, page: Any, soup: BeautifulSoup) -> List[TenderDocument]:
        """Extract document links from the tender page."""

        documents = []

        try:
            # Find all document links
            doc_links = soup.find_all('a', href=lambda x: x and ('.pdf' in x.lower() or 'download' in x.lower()))

            for link in doc_links:
                href = link.get('href')
                if not href:
                    continue

                url = urljoin(self.base_url, href)
                title = link.get_text(strip=True) or "Document"

                # Determine file type
                if '.pdf' in url.lower():
                    file_type = 'pdf'
                else:
                    file_type = 'unknown'

                document = TenderDocument(
                    title=title,
                    url=url,
                    file_type=file_type
                )

                documents.append(document)

        except Exception as e:
            logger.warning(f"Error extracting documents: {str(e)}")

        return documents

    def _extract_tender_id(self, url: str, title: str) -> str:
        """Extract tender ID from URL or title."""

        # Try to extract from URL
        parsed = urlparse(url)
        path_parts = parsed.path.split('/')
        query_parts = parsed.query.split('&')

        # Look for ID patterns in URL
        for part in path_parts + query_parts:
            if 'id=' in part:
                return part.split('=')[1]
            elif part.isdigit() and len(part) > 5:
                return part

        # Generate ID from title if not found
        import re
        clean_title = re.sub(r'[^\w\s]', '', title.lower())
        words = clean_title.split()[:3]
        return '_'.join(words) + f"_{int(datetime.now().timestamp())}"

    def _looks_like_date(self, text: str) -> bool:
        """Check if text looks like a date."""
        import re
        date_patterns = [
            r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}',
            r'\d{2,4}[/-]\d{1,2}[/-]\d{1,2}',
            r'\w+ \d{1,2}, \d{4}',
            r'\d{1,2} \w+ \d{4}'
        ]

        for pattern in date_patterns:
            if re.search(pattern, text):
                return True
        return False

    def _parse_date(self, date_text: str) -> Optional[datetime]:
        """Parse date from text."""
        from dateutil import parser
        try:
            return parser.parse(date_text, fuzzy=True)
        except:
            return None

    def _looks_like_value(self, text: str) -> bool:
        """Check if text looks like a monetary value."""
        import re
        if re.search(r'[₹$€£]\s*\d', text) or re.search(r'\d+\s*(lakh|crore|million|billion)', text.lower()):
            return True
        return False

    def _determine_status(self, closing_date: Optional[datetime]) -> TenderStatus:
        """Determine tender status based on closing date."""

        if not closing_date:
            return TenderStatus.UNKNOWN

        now = datetime.now()
        if closing_date > now:
            return TenderStatus.ACTIVE
        else:
            return TenderStatus.CLOSED

