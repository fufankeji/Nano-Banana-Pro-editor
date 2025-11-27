"""
图片生成API端点
"""
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse
from pathlib import Path
from typing import List
from urllib.parse import quote

from ....schemas.image_generation import (
    ImageGenerationRequest,
    ImageGenerationResponse,
    AdvertisementRequest,
    ErrorResponse,
    GenerationStatus
)
from ....services.image_service import image_service
from ....core.config import settings

router = APIRouter()


@router.post(
    "/generate",
    response_model=ImageGenerationResponse,
    status_code=status.HTTP_200_OK,
    summary="生成图片",
    description="根据提示词生成AI图片,支持多种分辨率和宽高比",
    responses={
        200: {"description": "成功生成图片"},
        400: {"model": ErrorResponse, "description": "请求参数错误"},
        500: {"model": ErrorResponse, "description": "服务器内部错误"}
    }
)
async def generate_image(request: ImageGenerationRequest):
    """
    生成AI图片

    - **prompt**: 图片描述提示词
    - **resolution**: 分辨率 (1K, 2K, 4K)
    - **aspect_ratio**: 宽高比 (1:1, 16:9, 9:16等)
    - **model**: 使用的AI模型
    - **variations**: 生成变体数量 (1-4)
    - **enable_search**: 是否启用Google搜索增强
    """
    try:
        print(f"\n 收到图片生成请求:")
        print(f"  - 提示词: {request.prompt[:50]}...")
        print(f"  - 分辨率: {request.resolution}")
        print(f"  - 宽高比: {request.aspect_ratio}")
        print(f"  - 变体数量: {request.variations}")
        print(f"  - 模型: {request.model}")

        response = await image_service.generate_images(request)

        if response.status == GenerationStatus.FAILED:
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "status": "error",
                    "message": response.message,
                    "detail": "Failed to generate image"
                }
            )

        return response

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        print(f"API错误: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.post(
    "/generate-advertisement",
    response_model=ImageGenerationResponse,
    status_code=status.HTTP_200_OK,
    summary="生成广告图",
    description="根据产品信息生成专业广告图片",
    responses={
        200: {"description": "成功生成广告图"},
        400: {"model": ErrorResponse, "description": "请求参数错误"},
        500: {"model": ErrorResponse, "description": "服务器内部错误"}
    }
)
async def generate_advertisement(request: AdvertisementRequest):
    """
    生成产品广告图

    - **product_name**: 产品名称
    - **product_description**: 产品描述
    - **style**: 广告风格
    - **resolution**: 分辨率
    - **aspect_ratio**: 宽高比
    - **model**: 使用的AI模型
    - **variations**: 生成变体数量
    """
    try:
        print(f"\n📥 收到广告生成请求:")
        print(f"  - 产品: {request.product_name}")
        print(f"  - 描述: {request.product_description[:50]}...")
        print(f"  - 风格: {request.style}")
        print(f"  - 变体数量: {request.variations}")

        response = await image_service.generate_advertisement(request)

        if response.status == GenerationStatus.FAILED:
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "status": "error",
                    "message": response.message,
                    "detail": "Failed to generate advertisement"
                }
            )

        return response

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        print(f"❌ API错误: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.get(
    "/health",
    summary="健康检查",
    description="检查API服务状态"
)
async def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "service": "Image Generation API",
        "version": "1.0.0"
    }


@router.get(
    "/history",
    response_model=List[str],
    summary="获取历史生成图片",
    description="获取所有历史生成的图片URL列表"
)
async def get_history_images():
    """
    获取历史生成的图片列表

    返回所有已生成图片的URL列表，按时间倒序排列（最新的在前）
    """
    try:
        # 获取生成图片目录
        generated_dir = settings.GENERATED_IMAGES_DIR

        if not generated_dir.exists():
            return []

        # 获取所有图片文件
        image_files = []
        for ext in ['*.png', '*.jpg', '*.jpeg', '*.webp']:
            image_files.extend(generated_dir.glob(ext))

        # 按修改时间倒序排序（最新的在前）
        image_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)

        # 转换为URL - 使用配置的服务器地址，并正确编码文件名
        server_host = "192.168.110.131"  # 固定使用实际服务器IP
        server_port = 8000
        base_url = f"http://{server_host}:{server_port}"
        image_urls = [
            f"{base_url}/static/generated_images/{quote(img.name)}"
            for img in image_files
        ]

        print(f"📚 返回 {len(image_urls)} 张历史图片")
        return image_urls

    except Exception as e:
        print(f"❌ 获取历史图片失败: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get history images: {str(e)}"
        )
