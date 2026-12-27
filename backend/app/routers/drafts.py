from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import PaperDraft
from app.schemas.draft import GenerateDraftRequest, PaperDraftResponse, UpdateDraftRequest
from app.services.paper_assistant import paper_assistant

router = APIRouter(prefix="/drafts", tags=["Research Paper Assistant"])

@router.post("/generate", response_model=PaperDraftResponse)
def generate_draft(data: GenerateDraftRequest, db: Session = Depends(get_db)):
    """
    Module 4: Generates a complete research paper draft (Abstract, Introduction,
    Related Work, Gaps, Methodology, Conclusion, BibTeX) grounded in project literature.
    """
    try:
        draft = paper_assistant.generate_draft(
            db=db,
            project_id=data.project_id,
            title=data.title,
            target_venue=data.target_venue or "IEEE / ACM Conference",
            include_sections=data.include_sections
        )
        return draft
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("", response_model=List[PaperDraftResponse])
def list_drafts(project_id: int, db: Session = Depends(get_db)):
    return db.query(PaperDraft).filter(PaperDraft.project_id == project_id).order_by(PaperDraft.id.desc()).all()

@router.get("/{draft_id}", response_model=PaperDraftResponse)
def get_draft(draft_id: int, db: Session = Depends(get_db)):
    draft = db.query(PaperDraft).filter(PaperDraft.id == draft_id).first()
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")
    return draft

@router.put("/{draft_id}", response_model=PaperDraftResponse)
def update_draft(draft_id: int, data: UpdateDraftRequest, db: Session = Depends(get_db)):
    draft = db.query(PaperDraft).filter(PaperDraft.id == draft_id).first()
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")
    
    for field, val in data.dict(exclude_unset=True).items():
        setattr(draft, field, val)
        
    db.commit()
    db.refresh(draft)
    return draft

@router.get("/{draft_id}/export/latex")
def export_latex(draft_id: int, db: Session = Depends(get_db)):
    draft = db.query(PaperDraft).filter(PaperDraft.id == draft_id).first()
    if not draft or not draft.full_latex_document:
        raise HTTPException(status_code=404, detail="LaTeX draft not found")
    
    filename = f"{draft.title.lower().replace(' ', '_')[:30]}.tex"
    return Response(
        content=draft.full_latex_document,
        media_type="application/x-tex",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/{draft_id}/export/bibtex")
def export_bibtex(draft_id: int, db: Session = Depends(get_db)):
    draft = db.query(PaperDraft).filter(PaperDraft.id == draft_id).first()
    if not draft or not draft.bibtex_references:
        raise HTTPException(status_code=404, detail="BibTeX references not found")
    
    filename = f"{draft.title.lower().replace(' ', '_')[:30]}.bib"
    return Response(
        content=draft.bibtex_references,
        media_type="text/plain",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.delete("/{draft_id}")
def delete_draft(draft_id: int, db: Session = Depends(get_db)):
    draft = db.query(PaperDraft).filter(PaperDraft.id == draft_id).first()
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")
    db.delete(draft)
    db.commit()
    return {"message": "Draft deleted"}
