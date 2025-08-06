from typing import List, Optional, Dict, Any
from motor.motor_asyncio import AsyncIOMotorDatabase
import os
from datetime import datetime
import logging
from pathlib import Path

from models.legal_document import (
    LegalDocument, DocumentCreate, DocumentUpdate, 
    DocumentFilter, ScrapingTask, ScrapingTaskCreate
)
from services.scraper_service import ScraperService

logger = logging.getLogger(__name__)


class DocumentService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.collection = db.legal_documents
        self.scraping_collection = db.scraping_tasks
        self.scraper_service = ScraperService()
        
        # Create repository structure
        self.repo_base = Path("/app/legal_repository")
        self.repo_base.mkdir(exist_ok=True)
        
        for category in ["commercial", "residential", "agricultural"]:
            (self.repo_base / category).mkdir(exist_ok=True)
    
    async def create_document(self, document_data: DocumentCreate) -> LegalDocument:
        """Create a new legal document"""
        document = LegalDocument(**document_data.model_dump())
        
        await self.collection.insert_one(document.model_dump())
        return document
    
    async def get_document(self, document_id: str) -> Optional[LegalDocument]:
        """Get a document by ID"""
        doc_data = await self.collection.find_one({"id": document_id})
        if doc_data:
            return LegalDocument(**doc_data)
        return None
    
    async def list_documents(
        self, 
        filters: DocumentFilter = None, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[LegalDocument]:
        """List documents with optional filters"""
        query = {}
        
        if filters:
            if filters.category:
                query["category"] = filters.category
            if filters.document_type:
                query["document_type"] = filters.document_type
            if filters.source:
                query["source"] = filters.source
            if filters.is_active is not None:
                query["is_active"] = filters.is_active
            if filters.search_text:
                query["$or"] = [
                    {"title": {"$regex": filters.search_text, "$options": "i"}},
                    {"description": {"$regex": filters.search_text, "$options": "i"}},
                    {"content_text": {"$regex": filters.search_text, "$options": "i"}}
                ]
            if filters.keywords:
                query["keywords"] = {"$in": filters.keywords}
            if filters.date_from or filters.date_to:
                date_query = {}
                if filters.date_from:
                    date_query["$gte"] = filters.date_from
                if filters.date_to:
                    date_query["$lte"] = filters.date_to
                query["created_at"] = date_query
        
        cursor = self.collection.find(query).skip(skip).limit(limit).sort("created_at", -1)
        documents = await cursor.to_list(length=limit)
        
        return [LegalDocument(**doc) for doc in documents]
    
    async def update_document(self, document_id: str, update_data: DocumentUpdate) -> Optional[LegalDocument]:
        """Update a document"""
        update_dict = {k: v for k, v in update_data.model_dump().items() if v is not None}
        update_dict["updated_at"] = datetime.utcnow()
        
        result = await self.collection.update_one(
            {"id": document_id},
            {"$set": update_dict}
        )
        
        if result.modified_count > 0:
            return await self.get_document(document_id)
        return None
    
    async def delete_document(self, document_id: str) -> bool:
        """Delete a document"""
        result = await self.collection.delete_one({"id": document_id})
        return result.deleted_count > 0
    
    async def get_document_stats(self) -> Dict[str, Any]:
        """Get statistics about documents"""
        pipeline = [
            {
                "$group": {
                    "_id": None,
                    "total_documents": {"$sum": 1},
                    "commercial": {"$sum": {"$cond": [{"$eq": ["$category", "commercial"]}, 1, 0]}},
                    "residential": {"$sum": {"$cond": [{"$eq": ["$category", "residential"]}, 1, 0]}},
                    "agricultural": {"$sum": {"$cond": [{"$eq": ["$category", "agricultural"]}, 1, 0]}},
                    "by_type": {
                        "$push": {
                            "type": "$document_type",
                            "count": 1
                        }
                    },
                    "by_source": {
                        "$push": {
                            "source": "$source",
                            "count": 1
                        }
                    }
                }
            }
        ]
        
        result = await self.collection.aggregate(pipeline).to_list(1)
        if result:
            return result[0]
        
        return {
            "total_documents": 0,
            "commercial": 0,
            "residential": 0,
            "agricultural": 0,
            "by_type": [],
            "by_source": []
        }
    
    async def search_documents(self, query: str, limit: int = 50) -> List[LegalDocument]:
        """Full-text search in documents"""
        search_filter = DocumentFilter(search_text=query)
        return await self.list_documents(search_filter, limit=limit)
    
    async def start_scraping_task(self, task_data: ScrapingTaskCreate) -> ScrapingTask:
        """Start a new scraping task"""
        task = ScrapingTask(**task_data.model_dump())
        task.started_at = datetime.utcnow()
        task.status = "running"
        
        await self.scraping_collection.insert_one(task.model_dump())
        
        # Start scraping in background (simplified for this implementation)
        try:
            documents = await self.scraper_service.scrape_source(task.source)
            
            # Save scraped documents
            for doc in documents:
                await self.create_document(DocumentCreate(**doc.model_dump()))
                
                # Save file to repository if it has a source URL
                if doc.source_url and doc.content_text:
                    await self._save_to_repository(doc)
            
            # Update task status
            task.status = "completed"
            task.documents_found = len(documents)
            task.documents_processed = len(documents)
            task.completed_at = datetime.utcnow()
            
        except Exception as e:
            task.status = "failed"
            task.error_message = str(e)
            logger.error(f"Scraping task failed: {str(e)}")
        
        await self.scraping_collection.update_one(
            {"id": task.id},
            {"$set": task.model_dump()}
        )
        
        return task
    
    async def get_scraping_tasks(self) -> List[ScrapingTask]:
        """Get all scraping tasks"""
        tasks = await self.scraping_collection.find().sort("created_at", -1).to_list(100)
        return [ScrapingTask(**task) for task in tasks]
    
    async def _save_to_repository(self, document: LegalDocument):
        """Save document to file repository"""
        try:
            category_dir = self.repo_base / document.category.value
            
            # Create filename from document title
            safe_title = "".join(c for c in document.title if c.isalnum() or c in (' ', '-', '_')).rstrip()
            safe_title = safe_title.replace(' ', '_')[:50]  # Limit length
            
            filename = f"{safe_title}_{document.id[:8]}.txt"
            file_path = category_dir / filename
            
            # Save content to file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(f"Title: {document.title}\n")
                f.write(f"Description: {document.description or 'N/A'}\n")
                f.write(f"Source: {document.source}\n")
                f.write(f"Type: {document.document_type}\n")
                f.write(f"Category: {document.category}\n")
                f.write(f"Source URL: {document.source_url or 'N/A'}\n")
                f.write(f"Created: {document.created_at}\n")
                f.write("\n" + "="*50 + "\n\n")
                f.write(document.content_text or "")
            
            # Update document with file path
            await self.collection.update_one(
                {"id": document.id},
                {"$set": {"file_path": str(file_path), "file_size": file_path.stat().st_size}}
            )
            
            logger.info(f"Saved document to repository: {file_path}")
            
        except Exception as e:
            logger.error(f"Error saving document to repository: {str(e)}")