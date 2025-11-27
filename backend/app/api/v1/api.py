"""
API v1 路由器
"""
from fastapi import APIRouter

from .endpoints import generation

api_router = APIRouter()

# 包含所有端点路由
api_router.include_router(
    generation.router,
    prefix="/generation",
    tags=["Image Generation"]
)
