import json
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import ChatSession, ChatMessage
from app.schemas.chat import ChatQueryRequest, ChatSessionResponse, ChatMessageResponse, SourceCitation
from app.services.companion_service import companion_service

router = APIRouter(prefix="/companion", tags=["Research AI Companion"])

@router.post("/query")
def query_companion(data: ChatQueryRequest, db: Session = Depends(get_db)):
    """
    RAG-driven interaction with the Research AI Companion.
    Searches paper vector embeddings, retrieves context chunks, queries LLM,
    and returns contextual response with cited sources.
    """
    try:
        result = companion_service.process_query(
            db=db,
            project_id=data.project_id,
            query=data.query,
            session_id=data.session_id
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sessions", response_model=List[ChatSessionResponse])
def list_sessions(project_id: int, db: Session = Depends(get_db)):
    sessions = db.query(ChatSession).filter(ChatSession.project_id == project_id).order_by(ChatSession.id.desc()).all()
    res = []
    for s in sessions:
        msgs = []
        for m in s.messages:
            sources = []
            if m.sources_json:
                try:
                    sources = json.loads(m.sources_json)
                except Exception:
                    pass
            msgs.append(ChatMessageResponse(
                id=m.id,
                role=m.role,
                content=m.content,
                sources=sources,
                created_at=m.created_at
            ))
        res.append(ChatSessionResponse(
            id=s.id,
            project_id=s.project_id,
            title=s.title,
            created_at=s.created_at,
            messages=msgs
        ))
    return res

@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
def get_session(session_id: int, db: Session = Depends(get_db)):
    s = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Session not found")
    msgs = []
    for m in s.messages:
        sources = []
        if m.sources_json:
            try:
                sources = json.loads(m.sources_json)
            except Exception:
                pass
        msgs.append(ChatMessageResponse(
            id=m.id,
            role=m.role,
            content=m.content,
            sources=sources,
            created_at=m.created_at
        ))
    return ChatSessionResponse(
        id=s.id,
        project_id=s.project_id,
        title=s.title,
        created_at=s.created_at,
        messages=msgs
    )

@router.delete("/sessions/{session_id}")
def delete_session(session_id: int, db: Session = Depends(get_db)):
    s = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Session not found")
    db.delete(s)
    db.commit()
    return {"message": "Chat session deleted"}
