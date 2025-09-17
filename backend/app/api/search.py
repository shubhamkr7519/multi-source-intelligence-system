"""
Search API for Finance Intelligence System
Handles web search and document search functionality with Google Custom Search API
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from app.core.database import get_db
from app.models.document import Document
from app.services.google_search_service import google_search_service
from app.services.rag_service import RAGService

router = APIRouter(prefix="/search", tags=["search"])


class SearchRequest(BaseModel):
    query: str
    search_type: str = "all"  # all, documents, web, news, regulatory
    user_role: str = "user"
    limit: int = 10
    include_content: bool = True
    financial_focus: bool = True


class SearchResponse(BaseModel):
    results: List[dict]
    total_found: int
    search_type: str
    query: str
    search_summary: Optional[dict] = None


@router.post("/", response_model=SearchResponse)
async def search(request: SearchRequest, db: Session = Depends(get_db)):
    """Enhanced search across documents and web with Google Custom Search API"""
    try:
        print(f"🔍 Enhanced search request - Type: {request.search_type}, Query: {request.query}")
        
        results = []
        search_summary = None
        
        if request.search_type in ["all", "documents"]:
            # Search documents using RAG service
            doc_results = await search_documents_rag(request.query, request.limit)
            results.extend(doc_results)
        
        if request.search_type in ["all", "web"]:
            # Search web using Google Custom Search API
            web_results = await search_web_enhanced(
                request.query, 
                request.limit, 
                request.include_content,
                request.financial_focus
            )
            results.extend(web_results)
            search_summary = google_search_service.get_search_summary(
                [r for r in web_results if hasattr(r, 'relevance_score')]
            )
        
        if request.search_type == "news":
            # Search for financial news
            news_results = await search_financial_news(request.query)
            results.extend(news_results)
        
        if request.search_type == "regulatory":
            # Search for regulatory information
            regulatory_results = await search_regulatory_info(request.query)
            results.extend(regulatory_results)
        
        return SearchResponse(
            results=results,
            total_found=len(results),
            search_type=request.search_type,
            query=request.query,
            search_summary=search_summary
        )
        
    except Exception as e:
        print(f"❌ Error in enhanced search: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documents")
async def search_documents_endpoint(query: str, limit: int = 10, db: Session = Depends(get_db)):
    """Search only documents"""
    try:
        results = await search_documents(query, db, limit)
        return {
            "results": results,
            "total_found": len(results),
            "search_type": "documents",
            "query": query
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/web")
async def search_web_endpoint(query: str, limit: int = 10, include_content: bool = True):
    """Enhanced web search using Google Custom Search API"""
    try:
        results = await search_web_enhanced(query, limit, include_content, financial_focus=True)
        search_summary = google_search_service.get_search_summary(
            [r for r in results if hasattr(r, 'relevance_score')]
        )
        return {
            "results": results,
            "total_found": len(results),
            "search_type": "web",
            "query": query,
            "search_summary": search_summary
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/news")
async def search_news_endpoint(query: str, limit: int = 5):
    """Search for financial news"""
    try:
        results = await search_financial_news(query)
        return {
            "results": results,
            "total_found": len(results),
            "search_type": "news",
            "query": query
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/regulatory")
async def search_regulatory_endpoint(query: str, limit: int = 5):
    """Search for regulatory information"""
    try:
        results = await search_regulatory_info(query)
        return {
            "results": results,
            "total_found": len(results),
            "search_type": "regulatory",
            "query": query
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


async def search_documents_rag(query: str, limit: int = 10) -> List[dict]:
    """Search documents using RAG service for better semantic search"""
    try:
        rag_service = RAGService()
        results = await rag_service.search_documents(query, top_k=limit)
        
        formatted_results = []
        for result in results:
            formatted_results.append({
                "id": result.get("document_id"),
                "title": result.get("title", "Document"),
                "content": result.get("content", ""),
                "url": f"/documents/{result.get('document_id')}",
                "type": "document",
                "relevance": result.get("relevance", 0.0),
                "chunk_index": result.get("chunk_index"),
                "metadata": result.get("metadata", {})
            })
        
        return formatted_results
        
    except Exception as e:
        print(f"❌ Error in RAG document search: {e}")
        return []


async def search_web_enhanced(query: str, limit: int = 10, 
                            include_content: bool = True, 
                            financial_focus: bool = True) -> List[dict]:
    """Enhanced web search using Google Custom Search API"""
    try:
        search_results = await google_search_service.search(
            query=query,
            num_results=limit,
            include_content=include_content,
            financial_focus=financial_focus
        )
        
        formatted_results = []
        for result in search_results:
            formatted_results.append({
                "title": result.title,
                "content": result.content or result.snippet,
                "url": result.url,
                "type": "web",
                "relevance": result.relevance_score,
                "financial_relevance": result.financial_relevance,
                "domain": result.domain,
                "word_count": result.word_count,
                "published_date": result.published_date,
                "snippet": result.snippet
            })
        
        return formatted_results
        
    except Exception as e:
        print(f"❌ Error in enhanced web search: {e}")
        return []


async def search_financial_news(query: str) -> List[dict]:
    """Search for recent financial news"""
    try:
        search_results = await google_search_service.search_financial_news(query)
        
        formatted_results = []
        for result in search_results:
            formatted_results.append({
                "title": result.title,
                "content": result.content or result.snippet,
                "url": result.url,
                "type": "news",
                "relevance": result.relevance_score,
                "financial_relevance": result.financial_relevance,
                "domain": result.domain,
                "published_date": result.published_date,
                "snippet": result.snippet
            })
        
        return formatted_results
        
    except Exception as e:
        print(f"❌ Error in financial news search: {e}")
        return []


async def search_regulatory_info(query: str) -> List[dict]:
    """Search for regulatory and compliance information"""
    try:
        search_results = await google_search_service.search_regulatory_info(query)
        
        formatted_results = []
        for result in search_results:
            formatted_results.append({
                "title": result.title,
                "content": result.content or result.snippet,
                "url": result.url,
                "type": "regulatory",
                "relevance": result.relevance_score,
                "financial_relevance": result.financial_relevance,
                "domain": result.domain,
                "published_date": result.published_date,
                "snippet": result.snippet
            })
        
        return formatted_results
        
    except Exception as e:
        print(f"❌ Error in regulatory search: {e}")
        return []


@router.get("/suggestions")
async def get_search_suggestions(query: str = ""):
    """Get search suggestions based on query"""
    suggestions = [
        "UPI integration",
        "Payment gateway setup",
        "KYC compliance",
        "RBI guidelines",
        "Bank API integration",
        "PCI-DSS compliance",
        "Payment security",
        "Settlement process",
        "Webhook handling",
        "Merchant onboarding"
    ]
    
    if query:
        # Filter suggestions based on query
        filtered = [s for s in suggestions if query.lower() in s.lower()]
        return {"suggestions": filtered[:5]}
    
    return {"suggestions": suggestions[:10]}