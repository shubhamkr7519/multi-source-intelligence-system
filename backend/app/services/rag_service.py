"""
RAG Service for Document Processing and Retrieval
Handles document chunking, embedding, and retrieval using ChromaDB
"""

import os
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import PyPDF2
from docx import Document
import json
from datetime import datetime
import google.generativeai as genai
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


class RAGService:
    """RAG service for document processing and retrieval"""
    
    def __init__(self):
        # Initialize ChromaDB
        self.chroma_client = chromadb.PersistentClient(
            path="./data/chroma_db",
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Initialize Gemini embedding client
        try:
            # Configure the existing google-generativeai package
            genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
            self.gemini_client = genai
            self.embedding_model = "models/embedding-001"  # Use the correct model name
            print("✅ Gemini embedding client initialized")
        except Exception as e:
            print(f"Warning: Could not initialize Gemini embedding client: {e}")
            self.gemini_client = None
            self.embedding_model = None
        
        # Fallback to SentenceTransformer
        try:
            self.fallback_embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        except Exception as e:
            print(f"Warning: Could not load fallback embedding model: {e}")
            self.fallback_embedding_model = None
        
        # Get or create collection
        self.collection = self.chroma_client.get_or_create_collection(
            name="finance_documents",
            metadata={"hnsw:space": "cosine"}
        )
        
        print("✅ RAG Service initialized with ChromaDB and Gemini embeddings")
    
    async def process_document(self, file_path: str, document_id: int, filename: str) -> Dict[str, Any]:
        """Process uploaded document and store in vector database"""
        try:
            # Extract text from document
            text_content = self._extract_text(file_path)
            
            if not text_content.strip():
                return {
                    "success": False,
                    "error": "No text content found in document",
                    "chunks": 0
                }
            
            # Enhanced chunking with better strategies
            chunks = self._chunk_text_enhanced(text_content, chunk_size=1000, overlap=200)
            
            # Generate embeddings and store in ChromaDB
            chunk_ids = []
            for i, chunk in enumerate(chunks):
                chunk_id = f"doc_{document_id}_chunk_{i}"
                chunk_ids.append(chunk_id)
                
                # Generate embedding using Gemini
                embedding = await self._generate_embedding(chunk)
                
                # Enhanced metadata
                metadata = {
                    "document_id": document_id,
                    "filename": filename,
                    "chunk_index": i,
                    "chunk_length": len(chunk),
                    "created_at": datetime.now().isoformat(),
                    "file_type": self._get_file_type(filename),
                    "is_financial": self._is_financial_content(chunk)
                }
                
                # Store in ChromaDB
                self.collection.add(
                    ids=[chunk_id],
                    embeddings=[embedding],
                    documents=[chunk],
                    metadatas=[metadata]
                )
            
            return {
                "success": True,
                "document_id": document_id,
                "filename": filename,
                "chunks": len(chunks),
                "chunk_ids": chunk_ids
            }
            
        except Exception as e:
            print(f"❌ Error processing document: {e}")
            return {
                "success": False,
                "error": str(e),
                "chunks": 0
            }
    
    async def search_documents(self, query: str, document_ids: List[int] = None, top_k: int = 5) -> List[Dict[str, Any]]:
        """Search for relevant document chunks"""
        try:
            # Generate query embedding using Gemini
            query_embedding = await self._generate_embedding(query)
            
            # Prepare where clause for document filtering
            where_clause = {}
            if document_ids:
                where_clause["document_id"] = {"$in": document_ids}
            
            # Search in ChromaDB
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=where_clause if where_clause else None
            )
            
            # Format results
            sources = []
            if results['documents'] and results['documents'][0]:
                for i, (doc, metadata, distance) in enumerate(zip(
                    results['documents'][0],
                    results['metadatas'][0],
                    results['distances'][0]
                )):
                    sources.append({
                        "title": metadata.get('filename', 'Document'),
                        "content": doc,
                        "type": "document",
                        "relevance": 1 - distance,  # Convert distance to relevance score
                        "document_id": metadata.get('document_id'),
                        "chunk_index": metadata.get('chunk_index'),
                        "metadata": metadata
                    })
            
            return sources
            
        except Exception as e:
            print(f"❌ Error searching documents: {e}")
            return []
    
    def _extract_text(self, file_path: str) -> str:
        """Extract text from various document formats"""
        try:
            file_ext = os.path.splitext(file_path)[1].lower()
            
            if file_ext == '.pdf':
                return self._extract_pdf_text(file_path)
            elif file_ext in ['.docx', '.doc']:
                return self._extract_docx_text(file_path)
            elif file_ext == '.txt':
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()
            else:
                # Try to read as plain text
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()
                    
        except Exception as e:
            print(f"❌ Error extracting text from {file_path}: {e}")
            return ""
    
    def _extract_pdf_text(self, file_path: str) -> str:
        """Extract text from PDF file"""
        text = ""
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
        return text
    
    def _extract_docx_text(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        doc = Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    
    def _chunk_text_enhanced(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Enhanced text chunking with better semantic boundaries"""
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            # Try to break at semantic boundaries
            if end < len(text):
                # Look for better break points (paragraphs, sentences, etc.)
                best_break = self._find_best_break_point(text, start, end, chunk_size)
                if best_break > start:
                    end = best_break
            
            chunk = text[start:end].strip()
            if chunk:
                # Clean up the chunk
                chunk = self._clean_chunk(chunk)
                if chunk:  # Only add non-empty chunks
                    chunks.append(chunk)
            
            start = end - overlap
            if start >= len(text):
                break
        
        return chunks
    
    def _find_best_break_point(self, text: str, start: int, end: int, chunk_size: int) -> int:
        """Find the best break point for chunking"""
        # Look for paragraph breaks first (double newlines)
        search_start = max(start + chunk_size - 200, start)
        for i in range(end - 1, search_start - 1, -1):
            if text[i:i+2] == '\n\n':
                return i + 2
        
        # Look for sentence endings
        search_start = max(start + chunk_size - 100, start)
        for i in range(end - 1, search_start - 1, -1):
            if text[i] in '.!?':
                # Make sure it's not an abbreviation
                if i + 1 < len(text) and text[i + 1].isspace():
                    return i + 1
        
        # Look for other natural breaks
        search_start = max(start + chunk_size - 50, start)
        for i in range(end - 1, search_start - 1, -1):
            if text[i] in ';:':
                return i + 1
        
        # Fallback to original end
        return end
    
    def _clean_chunk(self, chunk: str) -> str:
        """Clean and normalize chunk text"""
        # Remove excessive whitespace
        chunk = ' '.join(chunk.split())
        
        # Remove very short chunks (less than 50 characters)
        if len(chunk) < 50:
            return ""
        
        return chunk
    
    def _chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Legacy chunking method for backward compatibility"""
        return self._chunk_text_enhanced(text, chunk_size, overlap)
    
    def _get_file_type(self, filename: str) -> str:
        """Get file type from filename"""
        ext = os.path.splitext(filename)[1].lower()
        type_mapping = {
            '.pdf': 'PDF',
            '.docx': 'Word Document',
            '.doc': 'Word Document',
            '.txt': 'Text File',
            '.md': 'Markdown',
            '.csv': 'CSV',
            '.xlsx': 'Excel',
            '.xls': 'Excel'
        }
        return type_mapping.get(ext, 'Unknown')
    
    def _is_financial_content(self, text: str) -> bool:
        """Check if content is financial-related"""
        financial_keywords = [
            'payment', 'bank', 'finance', 'transaction', 'upi', 'neft', 'rtgs',
            'compliance', 'regulatory', 'rbi', 'kyc', 'aml', 'pci', 'gst',
            'api', 'sdk', 'webhook', 'settlement', 'reconciliation'
        ]
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in financial_keywords)
    
    async def _generate_embedding(self, text: str) -> List[float]:
        """Generate embedding using Gemini or fallback to SentenceTransformer"""
        try:
            # Try Gemini embedding first
            if self.gemini_client and self.embedding_model:
                result = self.gemini_client.embed_content(
                    model=self.embedding_model,
                    content=text,
                    task_type="semantic_similarity"
                )
                
                if result and hasattr(result, 'embedding'):
                    embedding = result.embedding
                    print(f"✅ Generated Gemini embedding (dim: {len(embedding)})")
                    return embedding
                else:
                    raise Exception("No embeddings returned from Gemini")
            
            # Fallback to SentenceTransformer
            elif self.fallback_embedding_model:
                embedding = self.fallback_embedding_model.encode(text).tolist()
                print(f"✅ Generated SentenceTransformer embedding (dim: {len(embedding)})")
                return embedding
            
            else:
                # Final fallback to simple embedding (384 dimensions to match existing collection)
                embedding = [len(text) / 1000.0] * 384  # Match existing collection dimension
                print(f"⚠️ Using fallback embedding (dim: {len(embedding)})")
                return embedding
                
        except Exception as e:
            print(f"❌ Error generating embedding: {e}")
            # Fallback to simple embedding (384 dimensions to match existing collection)
            return [len(text) / 1000.0] * 384
    
    async def calculate_semantic_similarity(self, texts: List[str]) -> np.ndarray:
        """Calculate semantic similarity matrix using Gemini embeddings"""
        try:
            if not self.gemini_client or not self.embedding_model:
                raise Exception("Gemini client not available")
            
            # Generate embeddings for all texts
            embeddings = []
            for text in texts:
                result = self.gemini_client.embed_content(
                    model=self.embedding_model,
                    content=text,
                    task_type="semantic_similarity"
                )
                
                if result and hasattr(result, 'embedding'):
                    embeddings.append(result.embedding)
                else:
                    raise Exception(f"No embedding returned for text: {text[:50]}...")
            
            # Convert to numpy array
            embeddings_matrix = np.array(embeddings)
            
            # Calculate cosine similarity
            similarity_matrix = cosine_similarity(embeddings_matrix)
            
            print(f"✅ Calculated semantic similarity matrix ({len(texts)}x{len(texts)})")
            return similarity_matrix
            
        except Exception as e:
            print(f"❌ Error calculating semantic similarity: {e}")
            # Return identity matrix as fallback
            return np.eye(len(texts))
    
    async def delete_document(self, document_id: int) -> bool:
        """Delete all chunks for a document"""
        try:
            # Get all chunks for this document
            results = self.collection.get(
                where={"document_id": document_id}
            )
            
            if results['ids']:
                # Delete all chunks
                self.collection.delete(ids=results['ids'])
                return True
            
            return False
            
        except Exception as e:
            print(f"❌ Error deleting document {document_id}: {e}")
            return False
