import json
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import ResearchGap
from app.schemas.gap import AnalyzeGapsRequest, ResearchGapResponse, GapEvidence
from app.services.gap_finder import gap_finder

router = APIRouter(prefix="/gaps", tags=["Explainable Research Gap Finder"])

class StatusUpdateRequest(BaseModel):
    status: str

@router.post("/analyze", response_model=List[ResearchGapResponse])
def analyze_gaps(data: AnalyzeGapsRequest, db: Session = Depends(get_db)):
    """
    Module 3: Analyzes cross-document limitations, contradictory findings,
    and missing methodologies to infer research gaps with transparent XAI evidence trails.
    """
    try:
        gaps = gap_finder.analyze_gaps(
            db=db,
            project_id=data.project_id,
            focus_domain=data.focus_domain
        )
        res = []
        for g in gaps:
            evidence = json.loads(g.evidence_papers_json) if g.evidence_papers_json else []
            res.append(ResearchGapResponse(
                id=g.id,
                project_id=g.project_id,
                title=g.title,
                category=g.category,
                description=g.description,
                impact_justification=g.impact_justification,
                xai_reasoning=g.xai_reasoning,
                evidence_papers=evidence,
                confidence_score=g.confidence_score,
                suggested_direction=g.suggested_direction,
                status=g.status,
                created_at=g.created_at
            ))
        return res
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("", response_model=List[ResearchGapResponse])
def list_gaps(project_id: int, db: Session = Depends(get_db)):
    gaps = db.query(ResearchGap).filter(ResearchGap.project_id == project_id).all()
    res = []
    for g in gaps:
        evidence = json.loads(g.evidence_papers_json) if g.evidence_papers_json else []
        res.append(ResearchGapResponse(
            id=g.id,
            project_id=g.project_id,
            title=g.title,
            category=g.category,
            description=g.description,
            impact_justification=g.impact_justification,
            xai_reasoning=g.xai_reasoning,
            evidence_papers=evidence,
            confidence_score=g.confidence_score,
            suggested_direction=g.suggested_direction,
            status=g.status,
            created_at=g.created_at
        ))
    return res

@router.patch("/{gap_id}/status", response_model=ResearchGapResponse)
def update_gap_status(gap_id: int, data: StatusUpdateRequest, db: Session = Depends(get_db)):
    gap = db.query(ResearchGap).filter(ResearchGap.id == gap_id).first()
    if not gap:
        raise HTTPException(status_code=404, detail="Research gap not found")
    gap.status = data.status
    db.commit()
    db.refresh(gap)
    evidence = json.loads(gap.evidence_papers_json) if gap.evidence_papers_json else []
    return ResearchGapResponse(
        id=gap.id,
        project_id=gap.project_id,
        title=gap.title,
        category=gap.category,
        description=gap.description,
        impact_justification=gap.impact_justification,
        xai_reasoning=gap.xai_reasoning,
        evidence_papers=evidence,
        confidence_score=gap.confidence_score,
        suggested_direction=gap.suggested_direction,
        status=gap.status,
        created_at=gap.created_at
    )

@router.delete("/{gap_id}")
def delete_gap(gap_id: int, db: Session = Depends(get_db)):
    gap = db.query(ResearchGap).filter(ResearchGap.id == gap_id).first()
    if not gap:
        raise HTTPException(status_code=404, detail="Research gap not found")
    db.delete(gap)
    db.commit()
    return {"message": "Research gap deleted"}
