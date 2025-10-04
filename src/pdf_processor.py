import asyncio
import logging
import re
from typing import Dict, Any, Optional, List
from datetime import datetime
import io

try:
    import fitz  # PyMuPDF
    HAS_FITZ = True
except ImportError:
    HAS_FITZ = False

try:
    import pdfplumber
    HAS_PDFPLUMBER = True
except ImportError:
    HAS_PDFPLUMBER = False

import requests
from urllib.parse import urlparse

from .models import TenderDocument

logger = logging.getLogger(__name__)


class PDFProcessor:
    """Processor for extracting information from PDF documents."""

    def __init__(self):
        self.supported_libraries = []
        if HAS_FITZ:
            self.supported_libraries.append('fitz')
        if HAS_PDFPLUMBER:
            self.supported_libraries.append('pdfplumber')

        if not self.supported_libraries:
            logger.warning("No PDF processing libraries available. Install PyMuPDF or pdfplumber.")

    async def process_pdf_document(self, document: TenderDocument) -> TenderDocument:
        """
        Process a PDF document and extract its content and metadata.

        Args:
            document: TenderDocument object with PDF URL

        Returns:
            Updated TenderDocument with extracted content
        """

        if document.file_type.lower() != 'pdf':
            return document

        try:
            # Download the PDF
            pdf_content = await self._download_pdf(document.url)
            if not pdf_content:
                logger.warning(f"Failed to download PDF: {document.url}")
                return document

            # Extract text and metadata
            extracted_data = await self._extract_pdf_content(pdf_content)

            # Update document with extracted data
            document.content = extracted_data.get('text', '')
            document.extracted_data = extracted_data

            return document

        except Exception as e:
            logger.error(f"Error processing PDF {document.url}: {str(e)}")
            document.extracted_data = {'error': str(e)}
            return document

    async def _download_pdf(self, url: str, timeout: int = 30) -> Optional[bytes]:
        """Download PDF content from URL."""

        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = requests.get(url, headers=headers, timeout=timeout)
            response.raise_for_status()

            # Check if it's actually a PDF
            content_type = response.headers.get('content-type', '').lower()
            if 'pdf' not in content_type and 'application/octet-stream' not in content_type:
                # Check file extension as fallback
                parsed_url = urlparse(url)
                if not parsed_url.path.lower().endswith('.pdf'):
                    logger.warning(f"URL does not appear to be a PDF: {url}")
                    return None

            return response.content

        except Exception as e:
            logger.error(f"Error downloading PDF from {url}: {str(e)}")
            return None

    async def _extract_pdf_content(self, pdf_bytes: bytes) -> Dict[str, Any]:
        """
        Extract content and metadata from PDF bytes using available libraries.

        Returns:
            Dictionary with extracted data
        """

        extracted_data = {
            'text': '',
            'metadata': {},
            'pages': [],
            'tables': [],
            'form_fields': []
        }

        if not self.supported_libraries:
            extracted_data['error'] = 'No PDF processing libraries available'
            return extracted_data

        # Try each available library
        for library in self.supported_libraries:
            try:
                if library == 'fitz':
                    result = self._extract_with_fitz(pdf_bytes)
                elif library == 'pdfplumber':
                    result = self._extract_with_pdfplumber(pdf_bytes)
                else:
                    continue

                if result:
                    extracted_data.update(result)
                    break

            except Exception as e:
                logger.warning(f"Error with {library}: {str(e)}")
                continue

        return extracted_data

    def _extract_with_fitz(self, pdf_bytes: bytes) -> Dict[str, Any]:
        """Extract content using PyMuPDF (fitz)."""

        result = {'text': '', 'metadata': {}, 'pages': []}

        try:
            pdf_document = fitz.open(stream=pdf_bytes, filetype="pdf")

            # Extract metadata
            metadata = pdf_document.metadata
            result['metadata'] = {
                'title': metadata.get('title', ''),
                'author': metadata.get('author', ''),
                'subject': metadata.get('subject', ''),
                'creator': metadata.get('creator', ''),
                'producer': metadata.get('producer', ''),
                'pages': pdf_document.page_count,
                'library': 'fitz'
            }

            # Extract text from all pages
            all_text = []
            for page_num in range(pdf_document.page_count):
                page = pdf_document.load_page(page_num)
                text = page.get_text()
                all_text.append(text)

                result['pages'].append({
                    'page_number': page_num + 1,
                    'text': text,
                    'char_count': len(text)
                })

            result['text'] = '\n\n'.join(all_text)

            pdf_document.close()

        except Exception as e:
            logger.error(f"Error extracting with fitz: {str(e)}")
            return None

        return result

    def _extract_with_pdfplumber(self, pdf_bytes: bytes) -> Dict[str, Any]:
        """Extract content using pdfplumber."""

        result = {'text': '', 'metadata': {}, 'pages': [], 'tables': []}

        try:
            pdf_file = io.BytesIO(pdf_bytes)

            with pdfplumber.open(pdf_file) as pdf:
                result['metadata'] = {
                    'pages': len(pdf.pages),
                    'library': 'pdfplumber'
                }

                all_text = []
                all_tables = []

                for page_num, page in enumerate(pdf.pages):
                    # Extract text
                    text = page.extract_text()
                    if text:
                        all_text.append(text)

                    result['pages'].append({
                        'page_number': page_num + 1,
                        'text': text or '',
                        'char_count': len(text or '')
                    })

                    # Extract tables
                    tables = page.extract_tables()
                    if tables:
                        for table_idx, table in enumerate(tables):
                            table_data = {
                                'page': page_num + 1,
                                'table_index': table_idx,
                                'data': table,
                                'rows': len(table),
                                'cols': len(table[0]) if table else 0
                            }
                            all_tables.append(table_data)

                result['text'] = '\n\n'.join(all_text)
                result['tables'] = all_tables

        except Exception as e:
            logger.error(f"Error extracting with pdfplumber: {str(e)}")
            return None

        return result

    def extract_tender_info_from_text(self, text: str) -> Dict[str, Any]:
        """
        Extract tender-specific information from PDF text using regex patterns.

        Args:
            text: Extracted text from PDF

        Returns:
            Dictionary with extracted tender information
        """

        info = {
            'tender_id': None,
            'estimated_value': None,
            'closing_date': None,
            'opening_date': None,
            'eligibility_criteria': None,
            'tender_fee': None,
            'earnest_money_deposit': None,
            'contact_info': {},
            'technical_specs': [],
            'requirements': []
        }

        # Convert to lowercase for case-insensitive matching
        text_lower = text.lower()

        # Extract tender ID
        tender_id_patterns = [
            r'tender\s*(?:no|number|id)\s*[:\-]?\s*([A-Z0-9\-/]+)',
            r'notice\s*(?:no|number|id)\s*[:\-]?\s*([A-Z0-9\-/]+)',
            r'eoi\s*(?:no|number|id)\s*[:\-]?\s*([A-Z0-9\-/]+)'
        ]

        for pattern in tender_id_patterns:
            match = re.search(pattern, text_lower, re.IGNORECASE)
            if match:
                info['tender_id'] = match.group(1).strip().upper()
                break

        # Extract monetary values
        value_patterns = [
            r'estimated\s*(?:cost|value|amount)\s*[:\-]?\s*[₹$€£]?\s*([0-9,]+\.?\d*\s*(?:lakh|crore|million|billion)?)',
            r'tender\s*(?:cost|value|amount)\s*[:\-]?\s*[₹$€£]?\s*([0-9,]+\.?\d*\s*(?:lakh|crore|million|billion)?)',
            r'value\s*[:\-]?\s*[₹$€£]?\s*([0-9,]+\.?\d*\s*(?:lakh|crore|million|billion)?)'
        ]

        for pattern in value_patterns:
            match = re.search(pattern, text_lower, re.IGNORECASE)
            if match:
                info['estimated_value'] = match.group(1).strip()
                break

        # Extract dates
        date_patterns = [
            r'closing\s*(?:date|time)\s*[:\-]?\s*([0-9]{1,2}[/-][0-9]{1,2}[/-][0-9]{2,4})',
            r'last\s*(?:date|time)\s*[:\-]?\s*([0-9]{1,2}[/-][0-9]{1,2}[/-][0-9]{2,4})',
            r'due\s*(?:date|time)\s*[:\-]?\s*([0-9]{1,2}[/-][0-9]{1,2}[/-][0-9]{2,4})',
            r'opening\s*(?:date|time)\s*[:\-]?\s*([0-9]{1,2}[/-][0-9]{1,2}[/-][0-9]{2,4})',
            r'technical\s*(?:opening|bid)\s*(?:date|time)\s*[:\-]?\s*([0-9]{1,2}[/-][0-9]{1,2}[/-][0-9]{2,4})'
        ]

        for pattern in date_patterns:
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            if matches:
                for match in matches:
                    if 'closing' in pattern or 'last' in pattern or 'due' in pattern:
                        info['closing_date'] = match
                    elif 'opening' in pattern:
                        info['opening_date'] = match

        # Extract fees
        fee_patterns = [
            r'tender\s*fee\s*[:\-]?\s*[₹$€£]?\s*([0-9,]+\.?\d*)',
            r'processing\s*fee\s*[:\-]?\s*[₹$€£]?\s*([0-9,]+\.?\d*)',
            r'application\s*fee\s*[:\-]?\s*[₹$€£]?\s*([0-9,]+\.?\d*)'
        ]

        for pattern in fee_patterns:
            match = re.search(pattern, text_lower, re.IGNORECASE)
            if match:
                info['tender_fee'] = match.group(1).strip()
                break

        # Extract EMD
        emd_patterns = [
            r'earnest\s*money\s*deposit.*?[₹$€£]?\s*([0-9,]+\.?\d*\s*(?:lakh|crore|million|billion)?)',
            r'emd.*?[₹$€£]?\s*([0-9,]+\.?\d*\s*(?:lakh|crore|million|billion)?)',
            r'bid\s*security.*?[₹$€£]?\s*([0-9,]+\.?\d*\s*(?:lakh|crore|million|billion)?)'
        ]

        for pattern in emd_patterns:
            match = re.search(pattern, text_lower, re.IGNORECASE)
            if match:
                info['earnest_money_deposit'] = match.group(1).strip()
                break

        # Extract contact information
        contact_patterns = {
            'email': r'[\w\.-]+@[\w\.-]+\.\w+',
            'phone': r'(?:\+91[-\s]?)?[6789]\d{9}',
            'fax': r'fax\s*[:\-]?\s*([0-9\-\s]+)',
            'website': r'www\.[^\s]+|\.gov\.in[^\s]*'
        }

        for contact_type, pattern in contact_patterns.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                info['contact_info'][contact_type] = list(set(matches))

        # Extract eligibility criteria
        eligibility_sections = re.findall(
            r'eligibility\s*(?:criteria|requirements).*?([^\n]*(?:\n(?!\n).*)*)',
            text,
            re.IGNORECASE | re.DOTALL
        )
        if eligibility_sections:
            info['eligibility_criteria'] = eligibility_sections[0].strip()

        # Extract technical specifications
        tech_specs = re.findall(
            r'(?:technical\s*specifications?|scope\s*of\s*work|specifications).*?([^\n]*(?:\n(?!\n).*)*)',
            text,
            re.IGNORECASE | re.DOTALL
        )
        info['technical_specs'] = [spec.strip() for spec in tech_specs[:5]]  # Limit to 5

        return info

    async def process_multiple_pdfs(self, documents: List[TenderDocument]) -> List[TenderDocument]:
        """
        Process multiple PDF documents concurrently.

        Args:
            documents: List of TenderDocument objects

        Returns:
            List of processed TenderDocument objects
        """

        # Filter to only PDF documents
        pdf_docs = [doc for doc in documents if doc.file_type.lower() == 'pdf']

        if not pdf_docs:
            return documents

        # Process PDFs concurrently with limited concurrency
        semaphore = asyncio.Semaphore(5)  # Limit to 5 concurrent downloads

        async def process_with_semaphore(doc):
            async with semaphore:
                return await self.process_pdf_document(doc)

        # Process all PDFs
        processed_pdfs = await asyncio.gather(
            *[process_with_semaphore(doc) for doc in pdf_docs],
            return_exceptions=True
        )

        # Handle exceptions and merge results
        processed_docs = []
        for i, result in enumerate(processed_pdfs):
            if isinstance(result, Exception):
                logger.error(f"Error processing PDF {i}: {str(result)}")
                # Return original document if processing failed
                processed_docs.append(pdf_docs[i])
            else:
                processed_docs.append(result)

        # Replace PDFs in original list with processed versions
        result_docs = []
        pdf_idx = 0

        for doc in documents:
            if doc.file_type.lower() == 'pdf':
                result_docs.append(processed_docs[pdf_idx])
                pdf_idx += 1
            else:
                result_docs.append(doc)

        return result_docs

