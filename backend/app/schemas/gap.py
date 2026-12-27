from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from datetime import datetime

class AnalyzeGapsRequest(BaseModel):
    project_id: int
    focus_domain: Optional[str] = None

class GapEvidence(BaseModel):
    paper_id: int
    paper_title: str
    paper_authors: str
    year: Optional[int]
    quote_or_finding: str
    section: str

class ResearchGapResponse(BaseModel):
    id: int
    project_id: int
    title: str
    category: str
    description: str
    impact_justification: Optional[str]
    xai_reasoning: str
    evidence_papers: Optional[List[GapEvidence]] = []
    confidence_score: float
    suggested_direction: Optional[str]
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
