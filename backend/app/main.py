import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.config import settings
from app.database import engine, Base
import app.models  # register all models
from app.routers import (
    projects_router,
    papers_router,
    companion_router,
    reviews_router,
    gaps_router,
    drafts_router,
    system_router,
)

# Auto-create all database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="LUMORA - LLM-Based Research Assistant",
    description="Automated Literature Review and Explainable Research Gap Identification Platform",
    version="1.0.0"
)

# Enable CORS for local development / frontend integrations
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers under /api
api_prefix = settings.API_V1_STR
app.include_router(projects_router, prefix=api_prefix)
app.include_router(papers_router, prefix=api_prefix)
app.include_router(companion_router, prefix=api_prefix)
app.include_router(reviews_router, prefix=api_prefix)
app.include_router(gaps_router, prefix=api_prefix)
app.include_router(drafts_router, prefix=api_prefix)
app.include_router(system_router, prefix=api_prefix)

# Mount static frontend
STATIC_DIR = Path(__file__).resolve().parent / "static"
STATIC_DIR.mkdir(parents=True, exist_ok=True)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

@app.get("/download-zip")
async def download_zip():
    zip_path = Path(__file__).resolve().parent.parent.parent / "lumora-research-assistant.zip"
    if not zip_path.exists():
        # Fallback to scratch or artifact dir
        zip_path = Path(r"C:\Users\jridh\.gemini\antigravity\scratch\lumora-research-assistant.zip")
    if zip_path.exists():
        return FileResponse(
            str(zip_path),
            media_type="application/zip",
            filename="lumora-research-assistant.zip"
        )
    return {"error": "Zip file not found"}

@app.get("/")
async def serve_index():
    index_file = STATIC_DIR / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return {
        "project": "LUMORA Research Assistant API",
        "docs_url": "/docs",
        "api_endpoints": f"{settings.API_V1_STR}/system/status"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
