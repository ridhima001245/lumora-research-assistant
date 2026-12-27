from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from datetime import datetime

class ChatQueryRequest(BaseModel):
    project_id: int
    session_id: Optional[int] = None
    query: str

class SourceCitation(BaseModel):
    paper_id: int
    paper_title: str
    section_type: Optional[str]
    similarity_score: float
    snippet: str

class ChatMessageResponse(BaseModel):
    id: int
    role: str
    content: str
    sources: Optional[List[SourceCitation]] = []
    created_at: datetime

    class Config:
        from_attributes = True

class ChatSessionResponse(BaseModel):
    id: int
    project_id: int
    title: str
    created_at: datetime
    messages: Optional[List[ChatMessageResponse]] = []

    class Config:
        from_attributes = True
