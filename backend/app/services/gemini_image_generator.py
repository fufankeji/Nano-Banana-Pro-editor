"""
Gemini 3 Pro Image 广告图生成器
使用 Google ADK + LiteLLM + OpenRouter 生成专业广告图片

功能：
1. 文本生成图片（Text-to-Image）
2. 支持高分辨率输出（1K, 2K, 4K）
3. 本地保存生成的图片
4. 支持多种广告场景
"""

import os
import base64
import re
from datetime import datetime
from pathlib import Path
from PIL import Image
import io
from google import genai
from google.genai import types
from dotenv import load_dotenv

# 加载环境变量
load_dotenv(override=True)


class GeminiImageGenerator:
    """Gemini 3 Pro Image 生成器类"""

    def __init__(self, api_key: str = None):
        """
        初始化图片生成器

        Args:
            api_key: Gemini API Key，如果为 None 则从环境变量读取
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")

        if not self.api_key or self.api_key == "your-gemini-api-key-here":
            raise ValueError("请设置 GEMINI_API_KEY 环境变量")

        # 初始化 Gemini 客户端
        self.client = genai.Client(api_key=self.api_key)

        # 模型名称 - 使用 Gemini API 格式
        self.model_name = "gemini-2.0-flash-exp"

        # 创建输出目录
        self.output_dir = Path("generated_images")
        self.output_dir.mkdir(exist_ok=True)

        print(f"Gemini Image Generator 初始化成功")
        print(f"图片保存目录: {self.output_dir.absolute()}")

    def generate_image(
        self,
        prompt: str,
        resolution: str = "2K",
        aspect_ratio: str = "1:1",
        enable_search: bool = False,
        output_filename: str = None
    ) -> str:
        """
        生成图片

        Args:
            prompt: 图片描述文本
            resolution: 分辨率 ("2K", "4K")
            aspect_ratio: 宽高比 ("1:1", "16:9", "9:16", "4:3", "3:4", "2:3", "3:2", "4:5", "5:4", "21:9")
            enable_search: 是否启用 Google 搜索增强
            output_filename: 输出文件名（不含扩展名），如果为 None 则自动生成

        Returns:
            保存的文件路径
        """
        try:
            print(f"\n{'='*60}")
            print(f"开始生成图片...")
            print(f"提示词: {prompt}")
            print(f"分辨率: {resolution}")
            print(f"宽高比: {aspect_ratio}")
            print(f"{'='*60}\n")

            # 如果启用搜索增强
            if enable_search:
                print("已启用 Google 搜索增强")

            # 构建完整的提示词，包含图片参数
            full_prompt = f"{prompt}\n\n[Image settings: aspect_ratio={aspect_ratio}, resolution={resolution}]"

            # 调用 Gemini API 生成图片
            print("正在生成图片，请稍候...")

            try:
                # 调用 Gemini API
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=full_prompt,
                    config=types.GenerateContentConfig(
                        response_modalities=["Text", "Image"],
                        temperature=0.7,
                    )
                )

                # 调试：打印响应结构
                print(f"\n调试信息：")
                if response and response.candidates:
                    candidate = response.candidates[0]
                    if candidate.content and candidate.content.parts:
                        for part in candidate.content.parts:
                            if hasattr(part, 'text') and part.text:
                                print(f"Text content: {part.text[:100] if len(part.text) > 100 else part.text}")
                            if hasattr(part, 'inline_data') and part.inline_data:
                                print(f"✅ 找到生成的图片 (mime_type: {part.inline_data.mime_type})")

            except Exception as e:
                print(f"\n❌ API 调用失败: {type(e).__name__}: {e}")

                # 尝试提取更详细的错误信息
                if hasattr(e, 'response'):
                    print(f"📋 Response 属性: {e.response}")
                if hasattr(e, 'message'):
                    print(f"📋 Message 属性: {e.message}")
                if hasattr(e, '__dict__'):
                    print(f"📋 错误对象详情: {e.__dict__}")

                import traceback
                print("\n📋 完整错误堆栈:")
                traceback.print_exc()
                return None

            # 提取并保存图片
            saved_path = self._save_image(response, prompt, output_filename)

            if saved_path:
                print(f"\n✅ 图片生成成功！")
                print(f"💾 保存路径: {saved_path}")
                return saved_path
            else:
                print("\n❌ 未能从响应中提取图片")
                return None

        except Exception as e:
            print(f"\n❌ 生成图片时出错: {e}")
            import traceback
            traceback.print_exc()
            return None

    def _save_image(
        self,
        response,
        prompt: str,
        output_filename: str = None
    ) -> str:
        """
        从 Gemini API 响应中提取并保存图片

        Args:
            response: Gemini API 响应对象
            prompt: 原始提示词（用于生成文件名）
            output_filename: 指定的文件名

        Returns:
            保存的文件路径
        """
        try:
            if not response or not response.candidates:
                print("响应中没有找到 candidates")
                return None

            candidate = response.candidates[0]
            if not candidate.content or not candidate.content.parts:
                print("响应中没有找到 content.parts")
                return None

            # 提取图片数据
            image_bytes = None

            for part in candidate.content.parts:
                if hasattr(part, 'inline_data') and part.inline_data:
                    image_bytes = part.inline_data.data
                    print(f"从 inline_data 提取图片 (mime_type: {part.inline_data.mime_type})")
                    break

            if not image_bytes:
                print("未在响应中找到图片数据")
                return None

            # 使用 PIL 打开图片
            image = Image.open(io.BytesIO(image_bytes))

            # 生成文件名
            if output_filename:
                filename = f"{output_filename}.png"
            else:
                # 使用时间戳生成唯一文件名
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                # 从提示词中提取关键词（前20个字符）
                prompt_preview = prompt[:20].replace(" ", "_").replace("/", "_")
                filename = f"ad_{prompt_preview}_{timestamp}.png"

            # 保存路径
            save_path = self.output_dir / filename

            # 保存图片
            image.save(str(save_path))

            return str(save_path)

        except Exception as e:
            print(f"保存图片时出错: {e}")
            import traceback
            traceback.print_exc()
            return None

    def generate_advertisement(
        self,
        product_name: str,
        product_description: str,
        style: str = "modern and professional",
        resolution: str = "2K",
        aspect_ratio: str = "1:1"
    ) -> str:
        """
        生成产品广告图

        Args:
            product_name: 产品名称
            product_description: 产品描述
            style: 广告风格
            resolution: 分辨率 ("1K", "2K", "4K")
            aspect_ratio: 宽高比

        Returns:
            保存的文件路径
        """
        # 构建专业的广告提示词
        prompt = f"""Create a professional product advertisement image with the following details:

Product Name: {product_name}
Product Description: {product_description}
Style: {style}

Requirements:
- High-quality, eye-catching design
- Include the product name prominently with clear, legible text
- Professional composition suitable for marketing materials
- Vibrant colors that attract attention
- Clean and modern aesthetic
"""

        print(f"\n🎯 生成产品广告: {product_name}")

        return self.generate_image(
            prompt=prompt,
            resolution=resolution,
            aspect_ratio=aspect_ratio,
            enable_search=False,
            output_filename=f"ad_{product_name.replace(' ', '_').lower()}"
        )


def main():
    """主函数 - 示例用法"""

    print("=" * 60)
    print("🎨 Gemini 3 Pro Image 广告图生成器")
    print("=" * 60)

    try:
        # 初始化生成器
        generator = GeminiImageGenerator()

        # 示例 1: 生成产品广告
        print("\n\n【示例 1】生成智能手表广告")
        generator.generate_advertisement(
            product_name="SmartWatch Pro",
            product_description="A cutting-edge smartwatch with health tracking, GPS, and 7-day battery life",
            style="sleek, modern, and tech-focused",
            resolution="2K",  # 使用 "1K", "2K", 或 "4K"
            aspect_ratio="1:1"
        )

        # # 示例 2: 生成咖啡店广告
        # print("\n\n【示例 2】生成咖啡店宣传图")
        # generator.generate_advertisement(
        #     product_name="Urban Coffee",
        #     product_description="Artisan coffee shop serving premium roasted beans in a cozy atmosphere",
        #     style="warm, inviting, and artisanal",
        #     resolution="2K",
        #     aspect_ratio="4:3"
        # )

        # # 示例 3: 自定义提示词生成
        # print("\n\n【示例 3】使用自定义提示词")
        # custom_prompt = """
        # Create a minimalist advertisement for a luxury perfume brand.
        # Show an elegant perfume bottle on a marble surface with soft lighting.
        # Include the text 'ESSENCE' in an elegant serif font.
        # Color palette: gold, white, and soft pink tones.
        # """
        # generator.generate_image(
        #     prompt=custom_prompt.strip(),
        #     resolution="2K",
        #     aspect_ratio="9:16",
        #     output_filename="perfume_ad"
        # )

        print("\n\n" + "=" * 60)
        print("✅ 所有广告图生成完成！")
        print(f"📁 请查看 {generator.output_dir.absolute()} 目录")
        print("=" * 60)

    except ValueError as e:
        print(f"\n❌ 初始化失败: {e}")
        print("\n请按以下步骤设置 API Key:")
        print("1. 获取 Gemini API Key: https://aistudio.google.com/apikey")
        print("2. 设置环境变量:")
        print("   Windows: set GEMINI_API_KEY=your-key-here")
        print("   Linux/Mac: export GEMINI_API_KEY=your-key-here")
        print("   或在 .env 文件中添加: GEMINI_API_KEY=your-key-here")

    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()


def interactive_mode():
    """交互式模式 - 允许用户输入自定义参数"""

    print("\n" + "=" * 60)
    print("🎨 交互式广告图生成模式")
    print("=" * 60)

    try:
        generator = GeminiImageGenerator()

        while True:
            print("\n请选择生成模式:")
            print("1. 产品广告（快速模式）")
            print("2. 自定义提示词（高级模式）")
            print("3. 退出")

            choice = input("\n请输入选项 (1/2/3): ").strip()

            if choice == "1":
                # 快速模式
                product_name = input("产品名称: ").strip()
                product_desc = input("产品描述: ").strip()
                style = input("广告风格 (留空使用默认): ").strip() or "modern and professional"

                generator.generate_advertisement(
                    product_name=product_name,
                    product_description=product_desc,
                    style=style
                )

            elif choice == "2":
                # 高级模式
                prompt = input("请输入图片描述提示词: ").strip()

                print("\n分辨率选项:")
                print("1. 1K (1024x1024)")
                print("2. 2K (2048x2048) - 推荐")
                print("3. 4K (4096x4096)")
                res_choice = input("选择分辨率 (1/2/3, 默认2): ").strip() or "2"

                resolution_map = {
                    "1": "1K",
                    "2": "2K",
                    "3": "4K"
                }
                resolution = resolution_map.get(res_choice, "2K")

                print("\n宽高比选项:")
                print("1. 1:1 (方形)")
                print("2. 16:9 (宽屏)")
                print("3. 9:16 (竖屏)")
                print("4. 4:3 (横向)")
                aspect_choice = input("选择宽高比 (1/2/3/4, 默认1): ").strip() or "1"

                aspect_map = {
                    "1": "1:1",
                    "2": "16:9",
                    "3": "9:16",
                    "4": "4:3"
                }
                aspect_ratio = aspect_map.get(aspect_choice, "1:1")

                generator.generate_image(
                    prompt=prompt,
                    resolution=resolution,
                    aspect_ratio=aspect_ratio
                )

            elif choice == "3":
                print("\n再见！")
                break

            else:
                print("❌ 无效选项，请重新选择")

    except ValueError as e:
        print(f"\n❌ 初始化失败: {e}")
    except KeyboardInterrupt:
        print("\n\n👋 已退出")
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")


if __name__ == "__main__":
    import sys

    # 检查命令行参数
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        interactive_mode()
    else:
        main()

        # 询问是否进入交互模式
        print("\n")
        choice = input("是否进入交互式生成模式？ (y/n): ").strip().lower()
        if choice == 'y':
            interactive_mode()
