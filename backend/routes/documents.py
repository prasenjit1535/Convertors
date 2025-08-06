from fastapi import APIRouter, HTTPException, Query, UploadFile, File
from typing import List, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
import os

from models.legal_document import (
    LegalDocument, DocumentCreate, DocumentUpdate, 
    DocumentFilter, DocumentCategory, DocumentType, 
    DocumentSource, ScrapingTask, ScrapingTaskCreate
)
from services.document_service import DocumentService

router = APIRouter()


# Get database connection
def get_document_service():
    from server import db
    return DocumentService(db)


@router.post("/documents", response_model=LegalDocument)
async def create_document(document: DocumentCreate):
    """Create a new legal document"""
    service = get_document_service()
    return await service.create_document(document)


@router.get("/documents/stats")
async def get_document_stats():
    """Get document statistics"""
    service = get_document_service()
    return await service.get_document_stats()


@router.get("/documents/search")
async def search_documents(
    q: str = Query(..., description="Search query"),
    limit: int = Query(50, ge=1, le=100)
):
    """Search documents by text"""
    service = get_document_service()
    return await service.search_documents(q, limit)


@router.get("/documents", response_model=List[LegalDocument])
async def list_documents(
    category: Optional[DocumentCategory] = Query(None),
    document_type: Optional[DocumentType] = Query(None),
    source: Optional[DocumentSource] = Query(None),
    search: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000)
):
    """List documents with optional filters"""
    service = get_document_service()
    
    filters = DocumentFilter(
        category=category,
        document_type=document_type,
        source=source,
        search_text=search
    )
    
    return await service.list_documents(filters, skip, limit)


@router.get("/documents/{document_id}", response_model=LegalDocument)
async def get_document(document_id: str):
    """Get a specific document by ID"""
    service = get_document_service()
    document = await service.get_document(document_id)
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return document


@router.put("/documents/{document_id}", response_model=LegalDocument)
async def update_document(document_id: str, update_data: DocumentUpdate):
    """Update a document"""
    service = get_document_service()
    document = await service.update_document(document_id, update_data)
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return document


@router.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """Delete a document"""
    service = get_document_service()
    deleted = await service.delete_document(document_id)
    
    if not deleted:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {"message": "Document deleted successfully"}


@router.get("/documents/stats")
async def get_document_stats():
    """Get document statistics"""
    service = get_document_service()
    return await service.get_document_stats()


@router.get("/documents/search")
async def search_documents(
    q: str = Query(..., description="Search query"),
    limit: int = Query(50, ge=1, le=100)
):
    """Search documents by text"""
    service = get_document_service()
    return await service.search_documents(q, limit)


@router.post("/scraping/start", response_model=ScrapingTask)
async def start_scraping(task_data: ScrapingTaskCreate):
    """Start a scraping task"""
    service = get_document_service()
    return await service.start_scraping_task(task_data)


@router.get("/scraping/tasks", response_model=List[ScrapingTask])
async def get_scraping_tasks():
    """Get all scraping tasks"""
    service = get_document_service()
    return await service.get_scraping_tasks()


@router.post("/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    title: str = Query(...),
    category: DocumentCategory = Query(...),
    document_type: DocumentType = Query(...),
    description: Optional[str] = Query(None)
):
    """Upload a document file manually"""
    try:
        # Read file content
        content = await file.read()
        
        # Create document
        service = get_document_service()
        document_data = DocumentCreate(
            title=title,
            description=description or f"Uploaded file: {file.filename}",
            category=category,
            document_type=document_type,
            source=DocumentSource.MANUAL_UPLOAD
        )
        
        document = await service.create_document(document_data)
        
        # Save file to repository
        from pathlib import Path
        repo_base = Path("/app/legal_repository")
        category_dir = repo_base / category.value
        category_dir.mkdir(parents=True, exist_ok=True)
        
        file_path = category_dir / f"{document.id}_{file.filename}"
        
        with open(file_path, "wb") as f:
            f.write(content)
        
        # Update document with file path
        await service.update_document(document.id, DocumentUpdate(
            metadata={"file_path": str(file_path), "original_filename": file.filename}
        ))
        
        return {
            "message": "File uploaded successfully",
            "document_id": document.id,
            "file_path": str(file_path)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.get("/categories")
async def get_categories():
    """Get available document categories"""
    return [{"value": cat.value, "label": cat.value.title()} for cat in DocumentCategory]


@router.get("/document-types")
async def get_document_types():
    """Get available document types"""
    return [{"value": doc_type.value, "label": doc_type.value.replace('_', ' ').title()} for doc_type in DocumentType]


@router.get("/sources")
async def get_sources():
    """Get available document sources"""
    return [{"value": source.value, "label": source.value.replace('_', ' ').title()} for source in DocumentSource]