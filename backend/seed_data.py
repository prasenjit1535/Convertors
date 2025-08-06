#!/usr/bin/env python3
"""
Script to populate the database with initial sample legal documents
"""
import asyncio
import os
from datetime import datetime
from pathlib import Path
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

# Load environment variables
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

from models.legal_document import LegalDocument, DocumentCategory, DocumentType, DocumentSource

# Sample legal documents for Maharashtra property law
SAMPLE_DOCUMENTS = [
    {
        "title": "Maharashtra Land Revenue Code, 1966",
        "description": "Comprehensive code governing land revenue matters, land records, and property transactions in Maharashtra",
        "category": DocumentCategory.AGRICULTURAL,
        "document_type": DocumentType.STATUTE,
        "source": DocumentSource.REVENUE_DEPARTMENT,
        "keywords": ["land revenue", "property", "agriculture", "survey", "settlement"],
        "content_text": """The Maharashtra Land Revenue Code, 1966 is a comprehensive legislation that governs land revenue administration in the state. It covers matters related to land records, survey and settlement operations, collection of land revenue, and various aspects of property rights in agricultural land.""",
        "metadata": {"act_number": "41 of 1966", "sections": 318}
    },
    {
        "title": "Maharashtra Apartment Ownership Act, 1970",
        "description": "Act providing for ownership of apartments in multi-storied buildings and related matters",
        "category": DocumentCategory.RESIDENTIAL,
        "document_type": DocumentType.STATUTE,
        "source": DocumentSource.REVENUE_DEPARTMENT,
        "keywords": ["apartment", "ownership", "society", "residential"],
        "content_text": """This Act provides for the ownership of individual apartments in multi-storied buildings and the ownership in common of the common areas and facilities by the owners of such apartments, and for matters connected therewith.""",
        "metadata": {"act_number": "29 of 1970", "sections": 35}
    },
    {
        "title": "Maharashtra Real Estate (Regulation and Development) Rules, 2017",
        "description": "Rules framed under the Real Estate (Regulation and Development) Act, 2016 for Maharashtra",
        "category": DocumentCategory.COMMERCIAL,
        "document_type": DocumentType.RULE,
        "source": DocumentSource.MAHARERA,
        "keywords": ["RERA", "real estate", "development", "regulation", "builder"],
        "content_text": """These rules provide detailed procedures for registration of real estate projects, registration of agents, functioning of the Real Estate Regulatory Authority, and appellate tribunal under the RERA Act.""",
        "metadata": {"notification_date": "2017-05-01", "rules_count": 45}
    },
    {
        "title": "Stamp Duty on Property Transactions - Circular 2025",
        "description": "Updated stamp duty rates and procedures for property registration in Maharashtra",
        "category": DocumentCategory.COMMERCIAL,
        "document_type": DocumentType.CIRCULAR,
        "source": DocumentSource.IGR_MAHARASHTRA,
        "keywords": ["stamp duty", "registration", "property", "rates"],
        "content_text": """This circular updates the stamp duty rates for various types of property transactions effective from January 2025, including residential, commercial, and agricultural property transfers.""",
        "metadata": {"circular_number": "SD/2025/01", "effective_date": "2025-01-01"}
    },
    {
        "title": "7/12 Extract Application Form",
        "description": "Standard form for applying for 7/12 extract (Satbara) from Mahabhulekh portal",
        "category": DocumentCategory.AGRICULTURAL,
        "document_type": DocumentType.FORM,
        "source": DocumentSource.MAHABHULEKH,
        "keywords": ["7/12", "satbara", "land records", "extract"],
        "content_text": """Form for online application of 7/12 extract containing details of land ownership, survey numbers, area, classification, and other relevant land record information.""",
        "metadata": {"form_number": "LR-01", "version": "2024.1"}
    },
    {
        "title": "Maharashtra Cooperative Societies (Regulation and Development) Rules, 2024",
        "description": "Rules for regulation and development of cooperative housing societies",
        "category": DocumentCategory.RESIDENTIAL,
        "document_type": DocumentType.RULE,
        "source": DocumentSource.REVENUE_DEPARTMENT,
        "keywords": ["cooperative society", "housing", "regulation", "bylaws"],
        "content_text": """Rules governing the formation, management, and development of cooperative housing societies in Maharashtra, including provisions for redevelopment and self-redevelopment.""",
        "metadata": {"notification_date": "2024-04-15", "rules_count": 38}
    },
    {
        "title": "Property Registration Procedure Manual",
        "description": "Comprehensive manual detailing property registration procedures in Maharashtra",
        "category": DocumentCategory.COMMERCIAL,
        "document_type": DocumentType.NOTIFICATION,
        "source": DocumentSource.IGR_MAHARASHTRA,
        "keywords": ["registration", "procedure", "documents", "fees"],
        "content_text": """Complete guide for property registration including required documents, fees structure, online procedures, and step-by-step process for different types of property transactions.""",
        "metadata": {"manual_version": "2024.2", "pages": 156}
    },
    {
        "title": "Agricultural Land Conversion Guidelines",
        "description": "Guidelines for conversion of agricultural land for non-agricultural purposes",
        "category": DocumentCategory.AGRICULTURAL,
        "document_type": DocumentType.NOTIFICATION,
        "source": DocumentSource.REVENUE_DEPARTMENT,
        "keywords": ["land conversion", "agriculture", "non-agricultural", "permission"],
        "content_text": """Guidelines detailing the process, requirements, and fees for converting agricultural land for residential, commercial, or industrial purposes in Maharashtra.""",
        "metadata": {"notification_number": "LC/2024/03", "effective_date": "2024-06-01"}
    },
    {
        "title": "Pune High Court Judgment - Property Dispute Case",
        "description": "Landmark judgment on property inheritance and succession rights",
        "category": DocumentCategory.RESIDENTIAL,
        "document_type": DocumentType.JUDGMENT,
        "source": DocumentSource.HIGH_COURT,
        "keywords": ["inheritance", "succession", "property rights", "judgment"],
        "content_text": """High Court judgment clarifying inheritance rights in joint family property and succession laws applicable to residential property in Maharashtra.""",
        "metadata": {"case_number": "WP/2024/1234", "date": "2024-08-15", "judge": "Hon'ble Justice XYZ"}
    },
    {
        "title": "RERA Project Registration Application Form",
        "description": "Standard form for real estate project registration under MahaRERA",
        "category": DocumentCategory.COMMERCIAL,
        "document_type": DocumentType.FORM,
        "source": DocumentSource.MAHARERA,
        "keywords": ["RERA registration", "project", "real estate", "application"],
        "content_text": """Application form for registration of real estate projects under Maharashtra RERA, including required documents and information to be provided by promoters.""",
        "metadata": {"form_number": "RERA-PR-01", "version": "3.1"}
    }
]

async def seed_database():
    """Populate database with sample documents"""
    # Connect to MongoDB
    mongo_url = os.environ['MONGO_URL']
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ.get('DB_NAME', 'maharashtra_legal_db')]
    collection = db.legal_documents
    
    print("🚀 Starting database seeding...")
    
    # Clear existing documents
    await collection.delete_many({})
    print("🧹 Cleared existing documents")
    
    # Create repository directories
    repo_base = Path("/app/legal_repository")
    repo_base.mkdir(exist_ok=True)
    
    for category in ["commercial", "residential", "agricultural"]:
        (repo_base / category).mkdir(exist_ok=True)
    
    print("📁 Created repository directories")
    
    # Insert sample documents
    documents_inserted = 0
    
    for doc_data in SAMPLE_DOCUMENTS:
        # Create document
        document = LegalDocument(
            **doc_data,
            created_at=datetime.utcnow(),
            scraped_at=datetime.utcnow()
        )
        
        # Insert into database
        await collection.insert_one(document.model_dump())
        
        # Save to file repository
        category_dir = repo_base / document.category.value
        safe_title = "".join(c for c in document.title if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_title = safe_title.replace(' ', '_')[:50]
        filename = f"{safe_title}_{document.id[:8]}.txt"
        file_path = category_dir / filename
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(f"Title: {document.title}\n")
            f.write(f"Description: {document.description}\n")
            f.write(f"Source: {document.source}\n")
            f.write(f"Type: {document.document_type}\n")
            f.write(f"Category: {document.category}\n")
            f.write(f"Keywords: {', '.join(document.keywords)}\n")
            f.write(f"Created: {document.created_at}\n")
            f.write("\n" + "="*70 + "\n\n")
            f.write(document.content_text)
        
        # Update document with file path
        await collection.update_one(
            {"id": document.id},
            {"$set": {"file_path": str(file_path), "file_size": file_path.stat().st_size}}
        )
        
        documents_inserted += 1
        print(f"📄 Inserted: {document.title}")
    
    print(f"\n✅ Successfully seeded database with {documents_inserted} documents")
    
    # Create additional sample files to demonstrate scaling
    print("📚 Creating additional sample files for demonstration...")
    
    additional_files_count = 0
    base_documents = SAMPLE_DOCUMENTS[:5]  # Use first 5 as templates
    
    for i in range(1, 51):  # Create 50 additional variations
        for base_doc in base_documents:
            variation_doc = LegalDocument(
                title=f"{base_doc['title']} - Variation {i}",
                description=f"Sample variation {i} of {base_doc['description']}",
                category=base_doc['category'],
                document_type=base_doc['document_type'],
                source=base_doc['source'],
                keywords=base_doc['keywords'],
                content_text=f"This is sample variation {i} of {base_doc['content_text']}",
                created_at=datetime.utcnow(),
                scraped_at=datetime.utcnow(),
                metadata={"variation": i, "base_document": base_doc['title']}
            )
            
            await collection.insert_one(variation_doc.model_dump())
            
            # Save to repository
            category_dir = repo_base / variation_doc.category.value
            safe_title = "".join(c for c in variation_doc.title if c.isalnum() or c in (' ', '-', '_')).rstrip()
            safe_title = safe_title.replace(' ', '_')[:50]
            filename = f"{safe_title}_{variation_doc.id[:8]}.txt"
            file_path = category_dir / filename
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(f"Title: {variation_doc.title}\n")
                f.write(f"Description: {variation_doc.description}\n")
                f.write(f"Source: {variation_doc.source}\n")
                f.write(f"Type: {variation_doc.document_type}\n")
                f.write(f"Category: {variation_doc.category}\n")
                f.write(f"Keywords: {', '.join(variation_doc.keywords)}\n")
                f.write(f"Created: {variation_doc.created_at}\n")
                f.write("\n" + "="*70 + "\n\n")
                f.write(variation_doc.content_text)
            
            await collection.update_one(
                {"id": variation_doc.id},
                {"$set": {"file_path": str(file_path), "file_size": file_path.stat().st_size}}
            )
            
            additional_files_count += 1
    
    print(f"📚 Created {additional_files_count} additional sample documents")
    
    # Count total documents
    total_count = await collection.count_documents({})
    print(f"\n🎯 Total documents in database: {total_count}")
    
    # Show category distribution
    for category in DocumentCategory:
        count = await collection.count_documents({"category": category})
        print(f"   {category.value}: {count} documents")
    
    await client.close()
    print("\n🎉 Database seeding completed successfully!")

if __name__ == "__main__":
    asyncio.run(seed_database())