import shutil
from typing import List, Optional
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.database import get_db
from app.config import settings
from app.models import Paper, PaperSection, PaperChunk, Project
from app.schemas.paper import PaperResponse, PaperCreate
from app.services.pdf_parser import extract_text_from_pdf, segment_sections, chunk_text

router = APIRouter(prefix="/papers", tags=["Papers"])

@router.get("", response_model=List[PaperResponse])
def list_papers(project_id: int, db: Session = Depends(get_db)):
    return db.query(Paper).filter(Paper.project_id == project_id).all()

@router.get("/{paper_id}", response_model=PaperResponse)
def get_paper(paper_id: int, db: Session = Depends(get_db)):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    return paper

@router.delete("/{paper_id}")
def delete_paper(paper_id: int, db: Session = Depends(get_db)):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    # Delete uploaded file if exists
    if paper.file_path and Path(paper.file_path).exists():
        try:
            Path(paper.file_path).unlink()
        except Exception:
            pass
    db.delete(paper)
    db.commit()
    return {"message": "Paper and indexed chunks deleted successfully"}

@router.post("/upload", response_model=PaperResponse)
async def upload_pdf(
    project_id: int = Form(...),
    title: Optional[str] = Form(None),
    authors: Optional[str] = Form(None),
    year: Optional[int] = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Uploads a research paper PDF, processes text, extracts sections (Abstract, Methodology,
    Limitations, Future Work, etc.), and generates semantic chunks.
    """
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Save PDF to upload directory
    file_path = settings.UPLOAD_DIR / f"{project_id}_{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    file_size_kb = round(file_path.stat().st_size / 1024, 2)

    try:
        full_text, sections, meta = extract_text_from_pdf(file_path)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse PDF document: {str(e)}")

    paper_title = title or meta.get("title") or file.filename.replace(".pdf", "").replace("_", " ").title()
    paper_authors = authors or meta.get("author") or "Unknown Researchers"
    abstract_text = sections.get("abstract", "")

    paper = Paper(
        project_id=project_id,
        title=paper_title,
        authors=paper_authors,
        publication_year=year or 2026,
        abstract=abstract_text[:2000] if abstract_text else full_text[:600],
        doi=f"doi:10.1145/{hash(paper_title)%10000000}",
        file_name=file.filename,
        file_path=str(file_path),
        file_size_kb=file_size_kb,
        full_text=full_text,
        status="processed"
    )
    db.add(paper)
    db.commit()
    db.refresh(paper)

    # Store structured sections
    for sec_type, sec_content in sections.items():
        if sec_content and sec_content.strip():
            sec = PaperSection(
                paper_id=paper.id,
                section_type=sec_type,
                title=sec_type.replace("_", " ").title(),
                content=sec_content
            )
            db.add(sec)

    # Chunk text for semantic vector retrieval
    chunks = chunk_text(full_text, chunk_size=settings.CHUNK_SIZE, overlap=settings.CHUNK_OVERLAP)
    for idx, c_text in enumerate(chunks):
        chunk = PaperChunk(
            paper_id=paper.id,
            chunk_index=idx,
            section_type="general",
            content=c_text
        )
        db.add(chunk)

    db.commit()
    db.refresh(paper)
    return paper

@router.post("/manual", response_model=PaperResponse)
def add_paper_manually(data: PaperCreate, db: Session = Depends(get_db)):
    """
    Manually add a research paper entry with text and abstract.
    """
    project = db.query(Project).filter(Project.id == data.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    sections = segment_sections(data.full_text or data.abstract or "")
    paper = Paper(
        project_id=data.project_id,
        title=data.title,
        authors=data.authors or "Unknown",
        publication_year=data.publication_year or 2026,
        abstract=data.abstract or "",
        doi=data.doi,
        full_text=data.full_text or data.abstract or "",
        status="processed"
    )
    db.add(paper)
    db.commit()
    db.refresh(paper)

    for sec_type, sec_content in sections.items():
        if sec_content and sec_content.strip():
            db.add(PaperSection(
                paper_id=paper.id,
                section_type=sec_type,
                title=sec_type.replace("_", " ").title(),
                content=sec_content
            ))

    chunks = chunk_text(paper.full_text, chunk_size=settings.CHUNK_SIZE, overlap=settings.CHUNK_OVERLAP)
    for idx, c_text in enumerate(chunks):
        db.add(PaperChunk(
            paper_id=paper.id,
            chunk_index=idx,
            section_type="general",
            content=c_text
        ))

    db.commit()
    db.refresh(paper)
    return paper
