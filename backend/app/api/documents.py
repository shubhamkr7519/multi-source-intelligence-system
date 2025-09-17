"""
Document API endpoints for v0 RAG system
"""

import os
import shutil
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.document import Document
from app.services.simple_chatbot import SimpleChatbot
from app.core.config import settings

router = APIRouter(prefix="/documents", tags=["documents"])

# Singleton chatbot instance
_chatbot_instance = None

def get_chatbot_instance():
    """Get singleton chatbot instance"""
    global _chatbot_instance
    if _chatbot_instance is None:
        _chatbot_instance = SimpleChatbot()
    return _chatbot_instance


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload and process a document"""
    try:
        # Validate file size
        if file.size > settings.MAX_FILE_SIZE:
            raise HTTPException(status_code=413, detail="File too large")
        
        # Create upload directory if it doesn't exist
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        
        # Save file
        file_path = os.path.join(settings.UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Save to database first
        document = Document(
            filename=file.filename,
            file_path=file_path,
            file_type=file.content_type or "unknown",
            file_size=file.size,
            title=file.filename,
            content="",  # Will be filled after processing
            summary="",
            document_type="unknown",
            confidence=0.0,
            document_metadata={}
        )
        
        db.add(document)
        db.commit()
        db.refresh(document)
        
        # Process document with RAG service
        try:
            chatbot = get_chatbot_instance()
            result = await chatbot.process_document(file_path, document.id, file.filename)
            
            if result["success"]:
                # Update document with processed content
                document.content = "Document processed and stored in vector database"
                document.summary = f"Document processed into {result['chunks']} chunks"
                document.document_type = "processed"
                document.confidence = 1.0
                document.document_metadata = {
                    "chunks": result["chunks"],
                    "chunk_ids": result["chunk_ids"]
                }
                
                db.commit()
                
                return {
                    "message": "Document uploaded and processed successfully",
                    "document_id": document.id,
                    "filename": file.filename,
                    "chunks": result["chunks"],
                    "status": "processed"
                }
            else:
                # Clean up database entry if processing failed
                db.delete(document)
                db.commit()
                os.remove(file_path)
                raise HTTPException(status_code=400, detail=result["error"])
                
        except Exception as e:
            # Clean up on error
            db.delete(document)
            db.commit()
            if os.path.exists(file_path):
                os.remove(file_path)
            raise HTTPException(status_code=500, detail=f"Document processing failed: {str(e)}")
        
    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/")
async def list_documents(db: Session = Depends(get_db)):
    """List all documents"""
    documents = db.query(Document).all()
    return [
        {
            "id": doc.id,
            "filename": doc.filename,
            "document_type": doc.document_type,
            "confidence": doc.confidence,
            "created_at": doc.created_at,
            "summary": doc.summary
        }
        for doc in documents
    ]


@router.get("/{document_id}")
async def get_document(document_id: int, db: Session = Depends(get_db)):
    """Get document details"""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {
        "id": document.id,
        "filename": document.filename,
        "content": document.content,
        "summary": document.summary,
        "document_type": document.document_type,
        "confidence": document.confidence,
        "metadata": document.document_metadata,
        "created_at": document.created_at
    }


@router.delete("/{document_id}")
async def delete_document(document_id: int, db: Session = Depends(get_db)):
    """Delete a document"""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Delete from vector database using RAG service
    try:
        chatbot = get_chatbot_instance()
        await chatbot.delete_document(document_id)
    except Exception as e:
        print(f"Warning: Could not delete document from vector database: {e}")
    
    # Delete file
    if os.path.exists(document.file_path):
        os.remove(document.file_path)
    
    # Delete from database
    db.delete(document)
    db.commit()
    
    return {"message": "Document deleted successfully"}
