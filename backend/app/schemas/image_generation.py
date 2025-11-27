"""
图片生成相关的数据模型
"""
from typing import Optional, List
from pydantic import BaseModel, Field
from enum import Enum


class ResolutionType(str, Enum):
    """分辨率类型"""
    ONE_K = "1K"
    TWO_K = "2K"
    FOUR_K = "4K"


class AspectRatioType(str, Enum):
    """宽高比类型"""
    SQUARE = "1:1"
    WIDE = "16:9"
    TALL = "9:16"
    LANDSCAPE = "4:3"
    PORTRAIT = "3:4"


class ModelType(str, Enum):
    """AI模型类型"""
    GEMINI_3_FLASH = "Gemini 2.5 Flash"
    NANO_BANANA_PRO = "Nano Banana Pro"
    FLUX_KONTEXT = "Flux Kontext"


class GenerationStatus(str, Enum):
    """生成状态"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class ImageGenerationRequest(BaseModel):
    """图片生成请求"""
    prompt: str = Field(..., description="图片描述提示词或编辑指令", min_length=1, max_length=2000)
    resolution: ResolutionType = Field(default=ResolutionType.TWO_K, description="分辨率")
    aspect_ratio: AspectRatioType = Field(default=AspectRatioType.SQUARE, description="宽高比")
    model: ModelType = Field(default=ModelType.GEMINI_3_FLASH, description="使用的AI模型")
    variations: int = Field(default=1, ge=1, le=4, description="生成变体数量")
    enable_search: bool = Field(default=False, description="是否启用Google搜索增强")
    uploaded_image: Optional[str] = Field(default=None, description="上传的参考图片(base64或URL,用于图片编辑,已废弃请使用uploaded_images)")
    uploaded_images: Optional[List[str]] = Field(default=None, description="上传的参考图片列表(base64或URL,用于多图片混合,最多10张)")

    class Config:
        schema_extra = {
            "example": {
                "prompt": "Create a professional advertisement for a smartwatch",
                "resolution": "2K",
                "aspect_ratio": "1:1",
                "model": "Gemini 2.5 Flash",
                "variations": 4,
                "enable_search": False
            }
        }


class AdvertisementRequest(BaseModel):
    """广告生成请求"""
    product_name: str = Field(..., description="产品名称", min_length=1, max_length=100)
    product_description: str = Field(..., description="产品描述", min_length=1, max_length=500)
    style: str = Field(default="modern and professional", description="广告风格")
    resolution: ResolutionType = Field(default=ResolutionType.TWO_K, description="分辨率")
    aspect_ratio: AspectRatioType = Field(default=AspectRatioType.SQUARE, description="宽高比")
    model: ModelType = Field(default=ModelType.GEMINI_3_FLASH, description="使用的AI模型")
    variations: int = Field(default=1, ge=1, le=4, description="生成变体数量")

    class Config:
        schema_extra = {
            "example": {
                "product_name": "SmartWatch Pro",
                "product_description": "A cutting-edge smartwatch with health tracking",
                "style": "modern and professional",
                "resolution": "2K",
                "aspect_ratio": "1:1",
                "model": "Gemini 2.5 Flash",
                "variations": 4
            }
        }


class GeneratedImage(BaseModel):
    """单个生成的图片"""
    image_url: str = Field(..., description="图片URL或base64数据")
    filename: str = Field(..., description="文件名")
    generation_time: float = Field(..., description="生成耗时(秒)")


class ImageGenerationResponse(BaseModel):
    """图片生成响应"""
    status: GenerationStatus = Field(..., description="生成状态")
    message: str = Field(..., description="响应消息")
    images: List[GeneratedImage] = Field(default=[], description="生成的图片列表")
    total_time: float = Field(..., description="总耗时(秒)")
    prompt: str = Field(..., description="使用的提示词")

    class Config:
        schema_extra = {
            "example": {
                "status": "completed",
                "message": "Successfully generated 4 images",
                "images": [
                    {
                        "image_url": "/static/generated_images/ad_smartwatch_20231124_123456.png",
                        "filename": "ad_smartwatch_20231124_123456.png",
                        "generation_time": 3.5
                    }
                ],
                "total_time": 14.2,
                "prompt": "Create a professional advertisement..."
            }
        }


class ErrorResponse(BaseModel):
    """错误响应"""
    status: str = Field(default="error", description="状态")
    message: str = Field(..., description="错误消息")
    detail: Optional[str] = Field(default=None, description="错误详情")

    class Config:
        schema_extra = {
            "example": {
                "status": "error",
                "message": "Failed to generate image",
                "detail": "API key is invalid"
            }
        }
