from fastapi import APIRouter
from .activities import router as activities_router
from .workflow import router as workflow_router
from .agents import router as agents_router

api_router = APIRouter()

api_router.include_router(activities_router)
api_router.include_router(workflow_router)
api_router.include_router(agents_router)
