from app.routers.projects import router as projects_router
from app.routers.papers import router as papers_router
from app.routers.companion import router as companion_router
from app.routers.reviews import router as reviews_router
from app.routers.gaps import router as gaps_router
from app.routers.drafts import router as drafts_router
from app.routers.system import router as system_router

__all__ = [
    "projects_router",
    "papers_router",
    "companion_router",
    "reviews_router",
    "gaps_router",
    "drafts_router",
    "system_router",
]
