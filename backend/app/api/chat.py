"""
Enhanced Chat API for Finance Intelligence System
Supports simple chat, document RAG, and web search modes with user authentication
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import json
from app.database import get_db
from app.models.user import User
from app.models.chat import Chat, Message
from app.api.auth import get_current_user
from app.services.simple_chatbot import SimpleChatbot

router = APIRouter(prefix="/chat", tags=["chat"])

# Singleton chatbot instance
_chatbot_instance = None

def get_chatbot_instance():
    """Get singleton chatbot instance"""
    global _chatbot_instance
    if _chatbot_instance is None:
        _chatbot_instance = SimpleChatbot()
    return _chatbot_instance


class ChatRequest(BaseModel):
    message: str
    chat_id: Optional[int] = None
    mode: str = "simple"  # simple, document, web_search
    document_ids: Optional[List[int]] = None


class ChatResponse(BaseModel):
    response: str
    sources_used: List[dict]
    chat_id: int
    user_role: str
    mode: str = "simple"
    total_sources_found: int
    web_search_enabled: bool = False


class DocumentChatRequest(BaseModel):
    message: str
    chat_id: Optional[int] = None
    document_ids: List[int]


class ChatListResponse(BaseModel):
    id: int
    title: str
    mode: str
    created_at: datetime
    updated_at: Optional[datetime]
    message_count: int

    class Config:
        from_attributes = True


@router.get("/", response_model=List[ChatListResponse])
async def get_user_chats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all chats for the current user"""
    chats = db.query(Chat).filter(Chat.user_id == current_user.id).order_by(Chat.updated_at.desc()).limit(10).all()
    
    result = []
    for chat in chats:
        message_count = db.query(Message).filter(Message.chat_id == chat.id).count()
        result.append(ChatListResponse(
            id=chat.id,
            title=chat.title,
            mode=chat.mode,
            created_at=chat.created_at,
            updated_at=chat.updated_at,
            message_count=message_count
        ))
    
    return result


@router.post("/", response_model=ChatResponse)
async def chat(
    request: ChatRequest, 
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Main chat endpoint supporting different modes"""
    try:
        print(f"🔍 Chat request - Mode: {request.mode}, User: {current_user.email}")
        
        # Get or create chat
        if request.chat_id:
            chat = db.query(Chat).filter(Chat.id == request.chat_id, Chat.user_id == current_user.id).first()
            if not chat:
                raise HTTPException(status_code=404, detail="Chat not found")
        else:
            # Create new chat
            chat = Chat(
                title=request.message[:50] + "..." if len(request.message) > 50 else request.message,
                user_id=current_user.id,
                mode=request.mode,
                web_search_enabled=(request.mode == "web_search")
            )
            db.add(chat)
            db.commit()
            db.refresh(chat)
        
        # Get singleton chatbot instance
        chatbot = get_chatbot_instance()
        
        # Get conversation history for context (last 20 messages)
        conversation_history = []
        if request.chat_id:
            # Get existing messages for this chat
            existing_messages = db.query(Message).filter(
                Message.chat_id == request.chat_id
            ).order_by(Message.created_at.asc()).limit(20).all()

            conversation_history = [
                {"role": msg.role, "content": msg.content}
                for msg in existing_messages
            ]

        # Route to appropriate chatbot method based on mode
        if request.mode == "simple" or request.mode == "agent":
            result = await chatbot.simple_chat(
                request.message,
                current_user.role,
                str(chat.id),
                conversation_history
            )
        elif request.mode == "document":
            if not request.document_ids:
                raise HTTPException(status_code=400, detail="Document IDs required for document mode")
            result = await chatbot.document_chat(
                request.message,
                current_user.role,
                str(chat.id),
                request.document_ids
            )
        elif request.mode == "web_search":
            result = await chatbot.web_search_chat(
                request.message,
                current_user.role,
                str(chat.id)
            )
        else:
            raise HTTPException(status_code=400, detail="Invalid mode. Use 'simple', 'document', or 'web_search'")
        
        # Save user message
        user_message = Message(
            chat_id=chat.id,
            role="user",
            content=request.message
        )
        db.add(user_message)
        
        # Save assistant response
        assistant_message = Message(
            chat_id=chat.id,
            role="assistant",
            content=result["response"],
            sources=json.dumps(result["sources_used"]) if result["sources_used"] else None
        )
        db.add(assistant_message)
        
        # Update chat timestamp
        chat.updated_at = datetime.utcnow()
        
        db.commit()
        
        print(f"✅ Chat response generated and saved successfully")
        return ChatResponse(
            response=result["response"],
            sources_used=result["sources_used"],
            chat_id=chat.id,
            user_role=current_user.role,
            mode=result["mode"],
            total_sources_found=result["total_sources_found"],
            web_search_enabled=result["web_search_enabled"]
        )
        
    except Exception as e:
        print(f"❌ Chat error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Chat processing failed: {str(e)}")


@router.get("/{chat_id}/messages")
async def get_chat_messages(
    chat_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get messages for a specific chat"""
    chat = db.query(Chat).filter(Chat.id == chat_id, Chat.user_id == current_user.id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    
    messages = db.query(Message).filter(Message.chat_id == chat_id).order_by(Message.created_at.asc()).all()
    
    result = []
    for msg in messages:
        message_data = {
            "id": msg.id,
            "role": msg.role,
            "content": msg.content,
            "created_at": msg.created_at,
            "sources": json.loads(msg.sources) if msg.sources else []
        }
        result.append(message_data)
    
    return result


@router.delete("/{chat_id}")
async def delete_chat(
    chat_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a chat and all its messages"""
    chat = db.query(Chat).filter(Chat.id == chat_id, Chat.user_id == current_user.id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    
    # Delete chat (messages will be deleted due to cascade)
    db.delete(chat)
    db.commit()
    
    return {"message": "Chat deleted successfully"}