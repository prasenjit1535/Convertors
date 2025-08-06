from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import uuid


class DocumentCategory(str, Enum):
    COMMERCIAL = "commercial"
    RESIDENTIAL = "residential"
    AGRICULTURAL = "agricultural"


class DocumentType(str, Enum):
    STATUTE = "statute"
    RULE = "rule"
    NOTIFICATION = "notification"
    CIRCULAR = "circular"
    FORM = "form"
    JUDGMENT = "judgment"
    LAND_RECORD = "land_record"
    REGISTRATION_DOCUMENT = "registration_document"
    RERA_DOCUMENT = "rera_document"


class DocumentSource(str, Enum):
    MAHABHULEKH = "mahabhulekh"
    IGR_MAHARASHTRA = "igr_maharashtra"
    MAHARERA = "maharera"
    MAHARASHTRA_GAZETTE = "maharashtra_gazette"
    HIGH_COURT = "high_court"
    REVENUE_DEPARTMENT = "revenue_department"
    MANUAL_UPLOAD = "manual_upload"


class LegalDocument(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: Optional[str] = None
    category: DocumentCategory
    document_type: DocumentType
    source: DocumentSource
    source_url: Optional[str] = None
    file_path: Optional[str] = None
    file_size: Optional[int] = None
    content_text: Optional[str] = None
    keywords: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True
    scraped_at: Optional[datetime] = None
    last_verified: Optional[datetime] = None


class DocumentCreate(BaseModel):
    title: str
    description: Optional[str] = None
    category: DocumentCategory
    document_type: DocumentType
    source: DocumentSource
    source_url: Optional[str] = None
    keywords: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class DocumentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[DocumentCategory] = None
    document_type: Optional[DocumentType] = None
    keywords: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None


class DocumentFilter(BaseModel):
    category: Optional[DocumentCategory] = None
    document_type: Optional[DocumentType] = None
    source: Optional[DocumentSource] = None
    search_text: Optional[str] = None
    keywords: Optional[List[str]] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    is_active: Optional[bool] = True


class ScrapingTask(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    source: DocumentSource
    target_url: str
    status: str = "pending"  # pending, running, completed, failed
    documents_found: int = 0
    documents_processed: int = 0
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class ScrapingTaskCreate(BaseModel):
    source: DocumentSource
    target_url: str