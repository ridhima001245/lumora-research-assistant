import os
import platform
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.database import get_db
from app.config import settings
from app.models import Project, Paper, PaperChunk, ResearchGap

router = APIRouter(prefix="/system", tags=["System & Diagnostics"])

@router.get("/status")
def system_status(db: Session = Depends(get_db)):
    """
    Returns diagnostic health check for database, vector store, and LLM providers.
    """
    db_connected = False
    try:
        db.execute(text("SELECT 1"))
        db_connected = True
    except Exception:
        db_connected = False

    total_projects = db.query(Project).count()
    total_papers = db.query(Paper).count()
    total_chunks = db.query(PaperChunk).count()
    total_gaps = db.query(ResearchGap).count()

    active_provider = "Local Smart Academic Inference"
    if settings.GROQ_API_KEY:
        active_provider = f"Groq Cloud ({settings.GROQ_MODEL})"
    elif settings.OPENAI_API_KEY:
        active_provider = f"OpenAI ({settings.OPENAI_MODEL})"

    return {
        "status": "healthy" if db_connected else "degraded",
        "system": {
            "os": platform.system(),
            "platform_release": platform.release(),
            "python_version": platform.python_version()
        },
        "database": {
            "connected": db_connected,
            "type": "PostgreSQL" if "postgresql" in settings.DATABASE_URL else "SQLite",
            "url": settings.DATABASE_URL.split("@")[-1] if "@" in settings.DATABASE_URL else settings.DATABASE_URL,
            "total_projects": total_projects,
            "total_papers": total_papers,
            "total_chunks_indexed": total_chunks,
            "total_gaps_identified": total_gaps
        },
        "vector_store": {
            "type": "SBERT / Dense Cosine Vector Index",
            "top_k": settings.TOP_K_RETRIEVAL,
            "chunk_size": settings.CHUNK_SIZE
        },
        "llm_engine": {
            "active_provider": active_provider,
            "groq_configured": bool(settings.GROQ_API_KEY),
            "openai_configured": bool(settings.OPENAI_API_KEY)
        }
    }
