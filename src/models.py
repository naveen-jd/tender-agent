from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum


class TenderStatus(str, Enum):
    ACTIVE = "active"
    CLOSED = "closed"
    AWARDED = "awarded"
    CANCELLED = "cancelled"
    UNKNOWN = "unknown"


class TenderCategory(str, Enum):
    CONSTRUCTION = "construction"
    IT = "information_technology"
    ENERGY = "energy"
    TRANSPORT = "transport"
    HEALTHCARE = "healthcare"
    EDUCATION = "education"
    MANUFACTURING = "manufacturing"
    SERVICES = "services"
    OTHER = "other"


class TenderSource(BaseModel):
    name: str
    base_url: str
    search_url_pattern: str
    scraper_config: Dict[str, Any] = Field(default_factory=dict)
    enabled: bool = True
    region: str = "india"
    category: str = "government"


class TenderSearchResult(BaseModel):
    title: str
    tender_id: str
    url: str
    source: str
    description: str
    published_date: Optional[datetime] = None
    closing_date: Optional[datetime] = None
    estimated_value: Optional[str] = None
    status: TenderStatus = TenderStatus.UNKNOWN
    category: TenderCategory = TenderCategory.OTHER
    organization: Optional[str] = None
    location: Optional[str] = None
    keywords_matched: List[str] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=datetime.now)


class TenderDocument(BaseModel):
    title: str
    url: str
    file_type: str  # pdf, doc, docx, etc.
    size: Optional[str] = None
    content: Optional[str] = None
    extracted_data: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.now)


class TenderDetails(BaseModel):
    tender_id: str
    title: str
    description: str
    source: str
    url: str
    published_date: Optional[datetime] = None
    closing_date: Optional[datetime] = None
    opening_date: Optional[datetime] = None
    estimated_value: Optional[str] = None
    tender_value: Optional[str] = None
    status: TenderStatus = TenderStatus.UNKNOWN
    category: TenderCategory = TenderCategory.OTHER
    organization: str
    department: Optional[str] = None
    location: Optional[str] = None
    eligibility_criteria: Optional[str] = None
    tender_fee: Optional[str] = None
    earnest_money_deposit: Optional[str] = None
    documents: List[TenderDocument] = Field(default_factory=list)
    contact_info: Dict[str, Any] = Field(default_factory=dict)
    keywords_found: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.now)


class TenderSearchQuery(BaseModel):
    keywords: List[str]
    max_results: int = 50
    sources: Optional[List[str]] = None  # Specific sources to search
    categories: Optional[List[TenderCategory]] = None
    status_filter: Optional[List[TenderStatus]] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    locations: Optional[List[str]] = None
    include_documents: bool = True
    extract_pdf_content: bool = True


class TenderResearchResult(BaseModel):
    query: TenderSearchQuery
    search_results: List[TenderSearchResult]
    detailed_tenders: List[TenderDetails]
    total_found: int
    sources_searched: List[str]
    execution_time: float
    insights: List[str] = Field(default_factory=list)
    processed_data: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.now)


class TenderAnalysisRequest(BaseModel):
    tender_data: TenderDetails
    analysis_type: str = "validate"  # validate, score, categorize, etc.
    context: Optional[Dict[str, Any]] = None


class TenderAnalysisResult(BaseModel):
    tender_id: str
    analysis_type: str
    result: Dict[str, Any]
    confidence: Optional[float] = None
    recommendations: List[str] = Field(default_factory=list)
    validation_errors: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.now)


class TenderValidationResult(BaseModel):
    is_valid: bool
    validation_score: float  # 0-100
    issues_found: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    data_completeness: float  # 0-100
    quality_score: float  # 0-100


class TenderMetadata(BaseModel):
    sources: List[TenderSource] = Field(default_factory=list)
    keywords: List[str] = Field(default_factory=list)
    categories: Dict[str, str] = Field(default_factory=dict)
    last_updated: datetime = Field(default_factory=datetime.now)

