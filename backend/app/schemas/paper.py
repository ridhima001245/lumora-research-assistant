from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from datetime import datetime

class PaperSectionResponse(BaseModel):
    id: int
    section_type: str
    title: Optional[str] = None
    content: str

    class Config:
        from_attributes = True

class PaperBase(BaseModel):
    title: str
    authors: Optional[str] = "Unknown"
    publication_year: Optional[int] = None
    abstract: Optional[str] = None
    doi: Optional[str] = None

class PaperCreate(PaperBase):
    project_id: int
    full_text: Optional[str] = None

class PaperResponse(PaperBase):
    id: int
    project_id: int
    file_name: Optional[str] = None
    file_size_kb: Optional[float] = 0.0
    status: str
    created_at: datetime
    sections: Optional[List[PaperSectionResponse]] = []

    class Config:
        from_attributes = True

class PaperExtractionResult(BaseModel):
    title: str
    authors: str
    year: Optional[int]
    abstract: str
    sections_found: List[str]
    chunk_count: int
