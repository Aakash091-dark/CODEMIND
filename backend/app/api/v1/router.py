from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.github import router as github_router
from app.api.v1.health import router as health_router
from app.api.v1.history import router as history_router
from app.api.v1.intelligence import router as intelligence_router
from app.api.v1.repositories import router as repositories_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(github_router)
api_router.include_router(health_router)
api_router.include_router(repositories_router)
api_router.include_router(intelligence_router)
api_router.include_router(history_router)
