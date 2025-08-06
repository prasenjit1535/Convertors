import asyncio
import aiohttp
from bs4 import BeautifulSoup
from typing import List, Dict, Any, Optional
import logging
from urllib.parse import urljoin, urlparse
import re
from datetime import datetime
import os
from pathlib import Path

from models.legal_document import DocumentSource, DocumentCategory, DocumentType, LegalDocument

logger = logging.getLogger(__name__)


class BaseScraper:
    def __init__(self, base_url: str, source: DocumentSource):
        self.base_url = base_url
        self.source = source
        self.session = None
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def fetch_page(self, url: str) -> Optional[str]:
        """Fetch webpage content"""
        try:
            async with self.session.get(url) as response:
                if response.status == 200:
                    return await response.text()
                else:
                    logger.warning(f"Failed to fetch {url}: Status {response.status}")
                    return None
        except Exception as e:
            logger.error(f"Error fetching {url}: {str(e)}")
            return None
    
    async def download_file(self, url: str, file_path: str) -> bool:
        """Download file from URL"""
        try:
            async with self.session.get(url) as response:
                if response.status == 200:
                    os.makedirs(os.path.dirname(file_path), exist_ok=True)
                    with open(file_path, 'wb') as f:
                        async for chunk in response.content.iter_chunked(8192):
                            f.write(chunk)
                    return True
                return False
        except Exception as e:
            logger.error(f"Error downloading {url}: {str(e)}")
            return False
    
    def extract_text_content(self, html: str) -> str:
        """Extract clean text from HTML"""
        soup = BeautifulSoup(html, 'html.parser')
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        return soup.get_text(separator=' ', strip=True)
    
    def categorize_document(self, title: str, content: str) -> DocumentCategory:
        """Categorize document based on content"""
        title_lower = title.lower()
        content_lower = content.lower()
        
        commercial_keywords = ['commercial', 'shop', 'office', 'business', 'trade', 'industrial']
        residential_keywords = ['residential', 'housing', 'apartment', 'flat', 'home', 'society']
        agricultural_keywords = ['agricultural', 'farm', 'crop', 'irrigation', 'cultivation', 'rural']
        
        if any(keyword in title_lower or keyword in content_lower for keyword in commercial_keywords):
            return DocumentCategory.COMMERCIAL
        elif any(keyword in title_lower or keyword in content_lower for keyword in residential_keywords):
            return DocumentCategory.RESIDENTIAL
        elif any(keyword in title_lower or keyword in content_lower for keyword in agricultural_keywords):
            return DocumentCategory.AGRICULTURAL
        
        return DocumentCategory.RESIDENTIAL  # Default
    
    def determine_document_type(self, title: str, url: str) -> DocumentType:
        """Determine document type based on title and URL"""
        title_lower = title.lower()
        url_lower = url.lower()
        
        if 'act' in title_lower or 'code' in title_lower:
            return DocumentType.STATUTE
        elif 'rule' in title_lower:
            return DocumentType.RULE
        elif 'notification' in title_lower or 'gazette' in url_lower:
            return DocumentType.NOTIFICATION
        elif 'circular' in title_lower:
            return DocumentType.CIRCULAR
        elif 'form' in title_lower:
            return DocumentType.FORM
        elif 'judgment' in title_lower or 'court' in url_lower:
            return DocumentType.JUDGMENT
        elif 'land' in title_lower or '7/12' in title_lower:
            return DocumentType.LAND_RECORD
        elif 'registration' in title_lower or 'igr' in url_lower:
            return DocumentType.REGISTRATION_DOCUMENT
        elif 'rera' in title_lower or 'rera' in url_lower:
            return DocumentType.RERA_DOCUMENT
        
        return DocumentType.NOTIFICATION  # Default
    
    async def scrape_documents(self) -> List[LegalDocument]:
        """Override in subclasses"""
        raise NotImplementedError


class MahabhulekhScraper(BaseScraper):
    def __init__(self):
        super().__init__("https://bhulekh.mahabhumi.gov.in", DocumentSource.MAHABHULEKH)
    
    async def scrape_documents(self) -> List[LegalDocument]:
        """Scrape land records and related documents"""
        documents = []
        
        # Sample implementation - would need actual portal structure
        pages_to_scrape = [
            "/en/about-us",
            "/en/services",
            "/en/land-records"
        ]
        
        for page in pages_to_scrape:
            url = urljoin(self.base_url, page)
            html = await self.fetch_page(url)
            if html:
                soup = BeautifulSoup(html, 'html.parser')
                
                # Extract document links (this would be customized based on actual site structure)
                for link in soup.find_all('a', href=True):
                    if link.get('href', '').endswith(('.pdf', '.doc', '.docx')):
                        doc_url = urljoin(url, link.get('href'))
                        title = link.text.strip() or "Untitled Document"
                        
                        content = self.extract_text_content(str(link.parent))
                        category = self.categorize_document(title, content)
                        doc_type = self.determine_document_type(title, doc_url)
                        
                        document = LegalDocument(
                            title=title,
                            description=f"Document from Mahabhulekh portal: {page}",
                            category=category,
                            document_type=doc_type,
                            source=self.source,
                            source_url=doc_url,
                            content_text=content,
                            scraped_at=datetime.utcnow(),
                            metadata={"page_source": page}
                        )
                        documents.append(document)
        
        return documents


class IGRMaharashtraScraper(BaseScraper):
    def __init__(self):
        super().__init__("https://igrmaharashtra.gov.in", DocumentSource.IGR_MAHARASHTRA)
    
    async def scrape_documents(self) -> List[LegalDocument]:
        """Scrape registration and stamp duty documents"""
        documents = []
        
        pages_to_scrape = [
            "/en/documents",
            "/en/forms",
            "/en/circulars"
        ]
        
        for page in pages_to_scrape:
            url = urljoin(self.base_url, page)
            html = await self.fetch_page(url)
            if html:
                soup = BeautifulSoup(html, 'html.parser')
                
                for link in soup.find_all('a', href=True):
                    if link.get('href', '').endswith(('.pdf', '.doc', '.docx')):
                        doc_url = urljoin(url, link.get('href'))
                        title = link.text.strip() or "IGR Document"
                        
                        content = self.extract_text_content(str(link.parent))
                        category = self.categorize_document(title, content)
                        doc_type = self.determine_document_type(title, doc_url)
                        
                        document = LegalDocument(
                            title=title,
                            description=f"Document from IGR Maharashtra: {page}",
                            category=category,
                            document_type=doc_type,
                            source=self.source,
                            source_url=doc_url,
                            content_text=content,
                            scraped_at=datetime.utcnow(),
                            metadata={"page_source": page}
                        )
                        documents.append(document)
        
        return documents


class MahaRERAScraper(BaseScraper):
    def __init__(self):
        super().__init__("https://maharera.mahaonline.gov.in", DocumentSource.MAHARERA)
    
    async def scrape_documents(self) -> List[LegalDocument]:
        """Scrape RERA related documents"""
        documents = []
        
        pages_to_scrape = [
            "/en/acts-rules",
            "/en/notifications",
            "/en/orders"
        ]
        
        for page in pages_to_scrape:
            url = urljoin(self.base_url, page)
            html = await self.fetch_page(url)
            if html:
                soup = BeautifulSoup(html, 'html.parser')
                
                for link in soup.find_all('a', href=True):
                    if link.get('href', '').endswith(('.pdf', '.doc', '.docx')):
                        doc_url = urljoin(url, link.get('href'))
                        title = link.text.strip() or "RERA Document"
                        
                        content = self.extract_text_content(str(link.parent))
                        category = DocumentCategory.COMMERCIAL  # RERA is typically commercial
                        doc_type = self.determine_document_type(title, doc_url)
                        
                        document = LegalDocument(
                            title=title,
                            description=f"Document from MahaRERA: {page}",
                            category=category,
                            document_type=doc_type,
                            source=self.source,
                            source_url=doc_url,
                            content_text=content,
                            scraped_at=datetime.utcnow(),
                            metadata={"page_source": page}
                        )
                        documents.append(document)
        
        return documents


class ScraperService:
    def __init__(self):
        self.scrapers = {
            DocumentSource.MAHABHULEKH: MahabhulekhScraper,
            DocumentSource.IGR_MAHARASHTRA: IGRMaharashtraScraper,
            DocumentSource.MAHARERA: MahaRERAScraper,
        }
    
    async def scrape_source(self, source: DocumentSource) -> List[LegalDocument]:
        """Scrape documents from a specific source"""
        if source not in self.scrapers:
            raise ValueError(f"Scraper not implemented for source: {source}")
        
        scraper_class = self.scrapers[source]
        async with scraper_class() as scraper:
            return await scraper.scrape_documents()
    
    async def scrape_all_sources(self) -> Dict[DocumentSource, List[LegalDocument]]:
        """Scrape documents from all sources"""
        results = {}
        
        for source in self.scrapers.keys():
            try:
                documents = await self.scrape_source(source)
                results[source] = documents
                logger.info(f"Scraped {len(documents)} documents from {source}")
            except Exception as e:
                logger.error(f"Error scraping {source}: {str(e)}")
                results[source] = []
        
        return results