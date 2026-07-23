"""FastAPI routers exposed by the application."""

from .mapping import router as mapping_router
from .projects import router as projects_router
from .quality import router as quality_router
from .sender import router as sender_router
from .uploads import router as uploads_router

__all__ = [
    "mapping_router",
    "projects_router",
    "quality_router",
    "sender_router",
    "uploads_router",
]
