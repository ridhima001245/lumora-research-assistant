from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from datetime import datetime

class GenerateDraftRequest(BaseModel):
    project_id: int
    title: str
    target_venue: Optional[str] = "IEEE / ACM Conference"
    include_sections: Optional[List[str]] = [
        "abstract", "introduction", "related_work", "problem_formulation", 
        "proposed_methodology", "conclusion"
    ]

class PaperDraftResponse(BaseModel):
    id: int
    project_id: int
    title: str
    target_venue: str
    abstract: Optional[str]
    introduction: Optional[str]
    related_work: Optional[str]
    problem_formulation: Optional[str]
    proposed_methodology: Optional[str]
    conclusion_and_future_work: Optional[str]
    bibtex_references: Optional[str]
    full_latex_document: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class UpdateDraftRequest(BaseModel):
    title: Optional[str] = None
    target_venue: Optional[str] = None
    abstract: Optional[str] = None
    introduction: Optional[str] = None
    related_work: Optional[str] = None
    problem_formulation: Optional[str] = None
    proposed_methodology: Optional[str] = None
    conclusion_and_future_work: Optional[str]
    bibtex_references: Optional[str] = None
