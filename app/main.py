from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.api.dependencies import get_ui_project
from app.api.routers import (
    mapping_router,
    projects_router,
    quality_router,
    sender_router,
    uploads_router,
)
from app.db.session import engine, init_models
from app.models.project import Project
from app.services.preview import get_sample_columns

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


def create_app(*, initialize_database: bool = True) -> FastAPI:
    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        if initialize_database:
            await init_models()
        try:
            yield
        finally:
            if initialize_database:
                await engine.dispose()

    app = FastAPI(title="Mapping Service", lifespan=lifespan)

    # 1. Подключаем все REST-роутеры
    app.include_router(uploads_router)
    app.include_router(mapping_router)
    app.include_router(quality_router)
    app.include_router(sender_router)
    app.include_router(projects_router)

    @app.get("/upload", response_class=HTMLResponse, tags=["ui"])
    async def upload_page(
        request: Request,
        project: Annotated[Project, Depends(get_ui_project)],
    ) -> HTMLResponse:
        return templates.TemplateResponse(
            request=request,
            name="upload.html",
            context={
                "project_id": project.id,
                "api_key": project.api_key,
            },
        )

    @app.get("/ui/mapping", response_class=HTMLResponse, tags=["ui"])
    async def mapping_page(
        request: Request,
        project: Annotated[Project, Depends(get_ui_project)],
    ) -> HTMLResponse:
        columns = get_sample_columns(project.id)

        return templates.TemplateResponse(
            request=request,
            name="mapping.html",
            context={
                "project_id": project.id,
                "api_key": project.api_key,
                "sample_columns": columns,
            },
        )

    @app.get("/ui/quality", response_class=HTMLResponse, tags=["ui"])
    async def quality_page(
        request: Request,
        project: Annotated[Project, Depends(get_ui_project)],
    ) -> HTMLResponse:
        return templates.TemplateResponse(
            request=request,
            name="quality.html",
            context={
                "project_id": project.id,
                "api_key": project.api_key,
            },
        )

    @app.get("/", include_in_schema=False)
    async def root() -> RedirectResponse:
        """
        Редирект на страницу загрузки.
        Пользователь должен добавить ?project_id=...&api_key=... вручную.
        """
        return RedirectResponse(url="/upload")

    @app.get("/ping", tags=["health"])
    async def ping() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
