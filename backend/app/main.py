from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from .database import configure_database, session_scope
from .errors import ApiFailure
from .routers import datasets, schedules, versions


def create_app(database_url: str | None = None):
    configure_database(database_url)
    api = FastAPI(title="Explainable Timetabling API", version="0.1.0")
    api.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @api.exception_handler(ApiFailure)
    async def handle_api_failure(_: Request, exc: ApiFailure):
        return JSONResponse(status_code=exc.status_code, content={"error": {"code": exc.code, "message": exc.message, "details": exc.details}})

    @api.get("/api/health")
    def health():
        with session_scope() as session:
            session.execute(text("select 1"))
        return {"status": "ok", "database": "connected"}

    api.include_router(datasets.router)
    api.include_router(schedules.router)
    api.include_router(versions.router)
    return api


app = create_app()

