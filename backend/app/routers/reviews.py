import json
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import LiteratureReview
from app.schemas.review import GenerateReviewRequest, LiteratureReviewResponse
from app.services.review_generator import review_generator

router = APIRouter(prefix="/reviews", tags=["Literature Review Generator"])

@router.post("/generate", response_model=LiteratureReviewResponse)
def generate_review(data: GenerateReviewRequest, db: Session = Depends(get_db)):
    """
    Module 2: Generates an automated structured literature review and comparative matrix
    across all papers uploaded to this project.
    """
    try:
        review = review_generator.generate_review(
            db=db,
            project_id=data.project_id,
            focus_topic=data.focus_topic,
            custom_instructions=data.custom_instructions
        )
        matrix = json.loads(review.comparison_matrix_json) if review.comparison_matrix_json else []
        themes = json.loads(review.common_themes_json) if review.common_themes_json else []
        return LiteratureReviewResponse(
            id=review.id,
            project_id=review.project_id,
            title=review.title,
            summary=review.summary,
            synthesis_markdown=review.synthesis_markdown,
            comparison_matrix=matrix,
            common_themes=themes,
            created_at=review.created_at
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("", response_model=List[LiteratureReviewResponse])
def list_reviews(project_id: int, db: Session = Depends(get_db)):
    reviews = db.query(LiteratureReview).filter(LiteratureReview.project_id == project_id).order_by(LiteratureReview.id.desc()).all()
    res = []
    for r in reviews:
        matrix = json.loads(r.comparison_matrix_json) if r.comparison_matrix_json else []
        themes = json.loads(r.common_themes_json) if r.common_themes_json else []
        res.append(LiteratureReviewResponse(
            id=r.id,
            project_id=r.project_id,
            title=r.title,
            summary=r.summary,
            synthesis_markdown=r.synthesis_markdown,
            comparison_matrix=matrix,
            common_themes=themes,
            created_at=r.created_at
        ))
    return res

@router.get("/{review_id}", response_model=LiteratureReviewResponse)
def get_review(review_id: int, db: Session = Depends(get_db)):
    r = db.query(LiteratureReview).filter(LiteratureReview.id == review_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Review not found")
    matrix = json.loads(r.comparison_matrix_json) if r.comparison_matrix_json else []
    themes = json.loads(r.common_themes_json) if r.common_themes_json else []
    return LiteratureReviewResponse(
        id=r.id,
        project_id=r.project_id,
        title=r.title,
        summary=r.summary,
        synthesis_markdown=r.synthesis_markdown,
        comparison_matrix=matrix,
        common_themes=themes,
        created_at=r.created_at
    )

@router.delete("/{review_id}")
def delete_review(review_id: int, db: Session = Depends(get_db)):
    r = db.query(LiteratureReview).filter(LiteratureReview.id == review_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Review not found")
    db.delete(r)
    db.commit()
    return {"message": "Literature review deleted"}
