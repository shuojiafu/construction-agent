"""API v1 router."""

from fastapi import APIRouter

from app.api.v1.endpoints import auth, projects, rfis, sectors, data_ingestion

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(rfis.router, prefix="/projects", tags=["rfis"])
api_router.include_router(sectors.router, prefix="/sectors", tags=["sectors"])
api_router.include_router(data_ingestion.router, prefix="/data", tags=["data-ingestion"])
