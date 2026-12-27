from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from datetime import datetime

class GenerateReviewRequest(BaseModel):
    project_id: int
    focus_topic: Optional[str] = None
    custom_instructions: Optional[str] = None

class MatrixRow(BaseModel):
    reference: str
    paper_id: int
    domain_focus: str
    key_technologies: str
    methodologies: str
    findings: str
    limitations: str

class LiteratureReviewResponse(BaseModel):
    id: int
    project_id: int
    title: str
    summary: Optional[str]
    synthesis_markdown: str
    comparison_matrix: Optional[List[Dict[str, Any]]] = []
    common_themes: Optional[List[str]] = []
    created_at: datetime

    class Config:
        from_attributes = True
