"""
Finance Intelligence Chat System - Perplexity-like interface for payment and finance data
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.database import create_tables
from app.api import chat, documents, search, auth, theme_detection

# Create database tables
create_tables()

# Create FastAPI app
app = FastAPI(
    title="Finance Intelligence Chat",
    version="1.0.0",
    description="A Perplexity-like chat system for payment and finance data with RAG capabilities"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(auth.router, prefix="/api/v1")
app.include_router(chat.router, prefix="/api/v1")
app.include_router(documents.router, prefix="/api/v1")
app.include_router(search.router, prefix="/api/v1")
app.include_router(theme_detection.router, prefix="/api/v1")

# Mount static files (commented out as static directory doesn't exist)
# app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Finance Intelligence Chat System",
        "version": "1.0.0",
        "features": [
            "Simple chat for finance questions",
            "Document-based RAG chat",
            "Web search integration",
            "Role-based responses",
            "Theme detection for payment integration"
        ],
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "database": "connected",
        "features": {
            "simple_chat": "enabled",
            "document_rag": "enabled", 
            "web_search": "enabled",
            "role_based": "enabled",
            "theme_detection": "enabled"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )