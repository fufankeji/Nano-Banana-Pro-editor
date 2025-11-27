"""
图片生成服务层 - 封装 Gemini 图片生成器和编辑器
"""
import time
import asyncio
from typing import List, Optional
from pathlib import Path
import base64
import tempfile
import os

from .gemini_image_generator import GeminiImageGenerator
from .gemini_image_editor import GeminiImageEditor
from ..schemas.image_generation import (
    ImageGenerationRequest,
    AdvertisementRequest,
    ImageGenerationResponse,
    GeneratedImage,
    GenerationStatus
)
from ..core.config import settings


class ImageGenerationService:
    """图片生成服务"""

    def __init__(self):
        """初始化服务"""
        self.generator = GeminiImageGenerator(api_key=settings.OPENROUTER_API_KEY)
        self.editor = GeminiImageEditor(api_key=settings.OPENROUTER_API_KEY)
        # 修改输出目录为配置的目录
        self.generator.output_dir = settings.GENERATED_IMAGES_DIR
        self.editor.output_dir = settings.GENERATED_IMAGES_DIR

    def _process_image_source(self, image_source: str) -> str:
        """
        处理图片源，返回本地临时文件路径
        
        Args:
            image_source: base64 编码的图片或 URL
            
        Returns:
            本地临时文件路径
        """
        if image_source.startswith('data:image'):
            # 提取 base64 数据
            header, encoded = image_source.split(',', 1)
            image_data = base64.b64decode(encoded)
            
            # 创建临时文件
            with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as temp_file:
                temp_file.write(image_data)
                print(f"临时图片已保存到: {temp_file.name}")
                return temp_file.name
                
        elif image_source.startswith('http://') or image_source.startswith('https://'):
            # 检查是否是本地生成的图片URL
            if '/generated_images/' in image_source:
                # 从URL中提取文件路径，需要处理URL编码
                from urllib.parse import unquote
                url_path = unquote(image_source.split('/generated_images/')[-1])
                local_path = str(settings.GENERATED_IMAGES_DIR / url_path)
                print(f"使用本地图片: {local_path}")
                return local_path
            else:
                # 处理外部 URL 图片
                import requests
                print(f"正在下载图片: {image_source[:50]}...")
                response = requests.get(image_source, timeout=10)
                response.raise_for_status()
                
                # 创建临时文件
                with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as temp_file:
                    temp_file.write(response.content)
                    print(f"临时图片已保存到: {temp_file.name}")
                    return temp_file.name
        else:
            raise ValueError("不支持的图片格式，请上传 base64 编码的图片或提供图片 URL")

    async def generate_images(
        self,
        request: ImageGenerationRequest
    ) -> ImageGenerationResponse:
        """
        生成或编辑图片(异步)
        - 如果提供了多张图片 (uploaded_images)，则进行多图片混合
        - 如果提供了单张图片 (uploaded_image)，则进行图片编辑
        - 否则进行图片生成

        Args:
            request: 图片生成请求

        Returns:
            图片生成响应
        """
        start_time = time.time()
        generated_images: List[GeneratedImage] = []

        try:
            # 获取上传的图片列表（
            uploaded_images = request.uploaded_images or []
            if not uploaded_images and request.uploaded_image:
                uploaded_images = [request.uploaded_image]
            
            # 判断操作模式
            is_blending = len(uploaded_images) > 1  # 多图片混合
            is_editing = len(uploaded_images) == 1  # 单图片编辑
            
            if is_blending:
                print(f"\n检测到 {len(uploaded_images)} 张图片，进入多图片混合模式...")
                # 多图片混合模式
                temp_image_paths = []
                try:
                    # 处理所有图片
                    for i, img_source in enumerate(uploaded_images):
                        print(f"⏳ 处理第 {i + 1}/{len(uploaded_images)} 张图片...")
                        temp_path = self._process_image_source(img_source)
                        temp_image_paths.append(temp_path)
                    
                    # 调用多图片混合
                    for i in range(request.variations):
                        print(f"\n🎨 混合变体 {i + 1}/{request.variations}...")
                        
                        loop = asyncio.get_event_loop()
                        image_start = time.time()
                        
                        saved_path = await loop.run_in_executor(
                            None,
                            self.editor.blend_images,
                            temp_image_paths,
                            request.prompt,
                            f"blended_{i+1}" if request.variations > 1 else None,
                            request.resolution.value
                        )
                        
                        image_time = time.time() - image_start
                        
                        if saved_path:
                            relative_path = Path(saved_path).relative_to(settings.BASE_DIR)
                            image_url = f"/{relative_path.as_posix()}"
                            
                            generated_images.append(
                                GeneratedImage(
                                    image_url=image_url,
                                    filename=Path(saved_path).name,
                                    generation_time=round(image_time, 2)
                                )
                            )
                        else:
                            print(f"❌ 混合变体 {i + 1} 失败")
                
                finally:
                    # 清理临时文件
                    for temp_path in temp_image_paths:
                        if temp_path and os.path.exists(temp_path):
                            if str(settings.GENERATED_IMAGES_DIR) not in temp_path:
                                os.unlink(temp_path)
                                print(f"🧹 临时文件已清理: {temp_path}")

            elif is_editing:
                print(f"\n 检测到上传图片，进入图片编辑模式...")
                # 图片编辑模式
                temp_image_path = None
                try:
                    temp_image_path = self._process_image_source(uploaded_images[0])

                    # 对每个变体进行编辑
                    for i in range(request.variations):
                        print(f"\n✏️  编辑变体 {i + 1}/{request.variations}...")

                        loop = asyncio.get_event_loop()
                        image_start = time.time()

                        saved_path = await loop.run_in_executor(
                            None,
                            self.editor.edit_image,
                            temp_image_path,
                            request.prompt,
                            f"edited_{i+1}" if request.variations > 1 else None,
                            request.resolution.value,
                            request.aspect_ratio.value
                        )

                        image_time = time.time() - image_start

                        if saved_path:
                            relative_path = Path(saved_path).relative_to(settings.BASE_DIR)
                            image_url = f"/{relative_path.as_posix()}"

                            generated_images.append(
                                GeneratedImage(
                                    image_url=image_url,
                                    filename=Path(saved_path).name,
                                    generation_time=round(image_time, 2)
                                )
                            )
                        else:
                            print(f"❌ 编辑变体 {i + 1} 失败")

                finally:
                    # 清理临时文件（但不删除本地生成的图片）
                    if temp_image_path and os.path.exists(temp_image_path):
                        # 只删除临时文件，不删除 generated_images 目录下的文件
                        if str(settings.GENERATED_IMAGES_DIR) not in temp_image_path:
                            os.unlink(temp_image_path)
                            print(f"🧹 临时文件已清理: {temp_image_path}")

            else:
                # 图片生成模式
                for i in range(request.variations):
                    print(f"\n同时生成 {i + 1}/{request.variations}...")

                    loop = asyncio.get_event_loop()
                    image_start = time.time()

                    saved_path = await loop.run_in_executor(
                        None,
                        self.generator.generate_image,
                        request.prompt,
                        request.resolution.value,
                        request.aspect_ratio.value,
                        request.enable_search,
                        f"variation_{i+1}" if request.variations > 1 else None
                    )

                    image_time = time.time() - image_start

                    if saved_path:
                        relative_path = Path(saved_path).relative_to(settings.BASE_DIR)
                        image_url = f"/{relative_path.as_posix()}"

                        generated_images.append(
                            GeneratedImage(
                                image_url=image_url,
                                filename=Path(saved_path).name,
                                generation_time=round(image_time, 2)
                            )
                        )
                    else:
                        print(f"图像 {i + 1} 生成失败")

            total_time = time.time() - start_time

            if generated_images:
                action = "edited" if is_editing else "generated"
                return ImageGenerationResponse(
                    status=GenerationStatus.COMPLETED,
                    message=f"Successfully {action} {len(generated_images)} image(s)",
                    images=generated_images,
                    total_time=round(total_time, 2),
                    prompt=request.prompt
                )
            else:
                action = "edit" if is_editing else "generate"
                return ImageGenerationResponse(
                    status=GenerationStatus.FAILED,
                    message=f"Failed to {action} any images",
                    images=[],
                    total_time=round(total_time, 2),
                    prompt=request.prompt
                )

        except Exception as e:
            total_time = time.time() - start_time
            print(f"生成图片时发生错误: {e}")
            import traceback
            traceback.print_exc()

            return ImageGenerationResponse(
                status=GenerationStatus.FAILED,
                message=f"Error: {str(e)}",
                images=generated_images,
                total_time=round(total_time, 2),
                prompt=request.prompt
            )

    async def generate_advertisement(
        self,
        request: AdvertisementRequest
    ) -> ImageGenerationResponse:
        """
        生成广告图片(异步)

        Args:
            request: 广告生成请求

        Returns:
            图片生成响应
        """
        start_time = time.time()
        generated_images: List[GeneratedImage] = []

        try:
            # 构建广告提示词
            prompt = f"""Create a professional product advertisement image with the following details:

Product Name: {request.product_name}
Product Description: {request.product_description}
Style: {request.style}

Requirements:
- High-quality, eye-catching design
- Include the product name prominently with clear, legible text
- Professional composition suitable for marketing materials
- Vibrant colors that attract attention
- Clean and modern aesthetic
"""

            # 生成多个变体
            for i in range(request.variations):
                print(f"\n🎯 生成广告变体 {i + 1}/{request.variations}...")

                loop = asyncio.get_event_loop()
                image_start = time.time()

                saved_path = await loop.run_in_executor(
                    None,
                    self.generator.generate_image,
                    prompt,
                    request.resolution.value,
                    request.aspect_ratio.value,
                    False,  # 广告不使用搜索增强
                    f"ad_{request.product_name.replace(' ', '_').lower()}_{i+1}"
                )

                image_time = time.time() - image_start

                if saved_path:
                    relative_path = Path(saved_path).relative_to(settings.BASE_DIR)
                    image_url = f"/{relative_path.as_posix()}"

                    generated_images.append(
                        GeneratedImage(
                            image_url=image_url,
                            filename=Path(saved_path).name,
                            generation_time=round(image_time, 2)
                        )
                    )

            total_time = time.time() - start_time

            if generated_images:
                return ImageGenerationResponse(
                    status=GenerationStatus.COMPLETED,
                    message=f"Successfully generated {len(generated_images)} advertisement(s)",
                    images=generated_images,
                    total_time=round(total_time, 2),
                    prompt=prompt
                )
            else:
                return ImageGenerationResponse(
                    status=GenerationStatus.FAILED,
                    message="Failed to generate any advertisements",
                    images=[],
                    total_time=round(total_time, 2),
                    prompt=prompt
                )

        except Exception as e:
            total_time = time.time() - start_time
            print(f"❌ 生成广告时发生错误: {e}")
            import traceback
            traceback.print_exc()

            return ImageGenerationResponse(
                status=GenerationStatus.FAILED,
                message=f"Error: {str(e)}",
                images=generated_images,
                total_time=round(total_time, 2),
                prompt=f"Advertisement for {request.product_name}"
            )


# 创建全局服务实例
image_service = ImageGenerationService()
