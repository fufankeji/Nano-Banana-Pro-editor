"""
应用配置
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用配置类"""

    # API配置
    API_V1_PREFIX: str = "/api/v1"
    PROJECT_NAME: str = "AI Marketing Platform API"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "Backend API for AI-powered marketing image generation"
    SERVER_HOST: str = os.getenv("SERVER_HOST", "localhost")
    SERVER_PORT: int = int(os.getenv("SERVER_PORT", "8000"))

    # CORS配置 - 允许局域网访问
    BACKEND_CORS_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "http://192.168.110.131:3000",
        "http://192.168.110.131:5173",
        "http://192.168.110.190:3000",  # 你的客户端 IP
        "*",  # 允许所有来源（开发环境）
    ]

    # OpenRouter API配置
    OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "")
    GEMINI_MODEL: str = "openrouter/google/gemini-3-pro-image-preview"

    # 文件存储配置
    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent
    STATIC_DIR: Path = BASE_DIR / "static"
    GENERATED_IMAGES_DIR: Path = STATIC_DIR / "generated_images"
    UPLOADS_DIR: Path = STATIC_DIR / "uploads"

    # 生成配置
    MAX_IMAGE_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_IMAGE_TYPES: list = ["image/jpeg", "image/png", "image/webp"]
    DEFAULT_RESOLUTION: str = "2K"
    DEFAULT_ASPECT_RATIO: str = "1:1"
    MAX_VARIATIONS: int = 4

    # 超时配置
    GENERATION_TIMEOUT: int = 120  # 120秒

    class Config:
        env_file = ".env"
        case_sensitive = True

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # 创建必要的目录
        self.STATIC_DIR.mkdir(exist_ok=True)
        self.GENERATED_IMAGES_DIR.mkdir(exist_ok=True)
        self.UPLOADS_DIR.mkdir(exist_ok=True)


# 创建全局配置实例
settings = Settings()
