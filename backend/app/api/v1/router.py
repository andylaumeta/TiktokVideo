"""
API v1 路由汇总
"""
from fastapi import APIRouter

from app.api.v1.endpoints import upload, tasks, videos, templates, auth

api_router = APIRouter()

# 注册各模块路由
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(upload.router, prefix="/upload", tags=["Upload"])
api_router.include_router(tasks.router, prefix="/tasks", tags=["Tasks"])
api_router.include_router(videos.router, prefix="/videos", tags=["Videos"])
api_router.include_router(templates.router, prefix="/templates", tags=["Templates"])

