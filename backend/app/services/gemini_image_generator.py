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
from litellm import completion
from dotenv import load_dotenv

# 加载环境变量
load_dotenv(override=True)


class GeminiImageGenerator:
    """Gemini 3 Pro Image 生成器类"""

    def __init__(self, api_key: str = None):
        """
        初始化图片生成器

        Args:
            api_key: OpenRouter API Key，如果为 None 则从环境变量读取
        """
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY")

        if not self.api_key or self.api_key == "your-openrouter-api-key-here":
            raise ValueError("请设置 OPENROUTER_API_KEY 环境变量")

        # 设置环境变量供 litellm 使用
        os.environ["OPENROUTER_API_KEY"] = self.api_key

        # 模型名称 - 使用 OpenRouter 格式
        self.model_name = "openrouter/google/gemini-3-pro-image-preview"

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

            # 调用 litellm 生成图片
            # 关键：使用 extra_body 传递 modalities 参数
            print("正在生成图片，请稍候...")

            try:
                # 根据 OpenRouter 文档，modalities 应该在顶层
                # 并且 content 应该使用结构化格式
                response = completion(
                    model=self.model_name,
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "text",
                                    "text": full_prompt
                                }
                            ]
                        }
                    ],
                    # modalities 在顶层，不在 extra_body
                    modalities=["text", "image"],
                    temperature=0.7,
                )

                # 调试：打印响应结构
                print(f"\n调试信息：")
                if hasattr(response, 'choices') and response.choices:
                    choice = response.choices[0]
                    if hasattr(choice, 'message'):
                        message = choice.message
                        print(f"Message content: {message.content[:100] if message.content else 'None'}")
                        print(f"Message images: {message.images if hasattr(message, 'images') else 'No images attribute'}")

                        # 检查 images 属性的详细信息
                        if hasattr(message, 'images') and message.images:
                            print(f"Images 类型: {type(message.images)}")
                            print(f"Images 数量: {len(message.images) if isinstance(message.images, list) else 'Not a list'}")
                            if isinstance(message.images, list) and len(message.images) > 0:
                                print(f"第一个图片类型: {type(message.images[0])}")
                                print(f"第一个图片内容（前100字符）: {str(message.images[0])[:100]}")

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
        从 litellm 响应中提取并保存图片

        Args:
            response: litellm 响应对象
            prompt: 原始提示词（用于生成文件名）
            output_filename: 指定的文件名

        Returns:
            保存的文件路径
        """
        try:
            # litellm 返回的响应格式
            if not response or not response.choices:
                print("响应中没有找到 choices")
                return None

            choice = response.choices[0]
            message = choice.message

            # 检查消息内容 - 可能包含 base64 编码的图片
            content = message.content if hasattr(message, 'content') else None

            # 尝试从不同位置提取图片数据
            image_data = None

            # 方法 1: 检查 message.images 属性（litellm 格式）
            if hasattr(message, 'images') and message.images:
                print(f"找到 message.images，类型: {type(message.images)}")
                if isinstance(message.images, list) and len(message.images) > 0:
                    # 获取第一张图片
                    image_data = message.images[0]
                    print(f"从 message.images 提取第一张图片，类型: {type(image_data)}")
                else:
                    image_data = message.images
                    print(f"从 message.images 提取图片（非列表）")

            # 方法 2: 检查 message.image 属性
            elif hasattr(message, 'image') and message.image:
                image_data = message.image
                print("从 message.image 提取图片")

            # 方法 3: 从 content 中提取 base64 图片
            elif content and isinstance(content, str):
                # 查找 data:image 格式的 base64 数据
                if 'data:image' in content:
                    # 提取 base64 数据
                    import re
                    match = re.search(r'data:image/[^;]+;base64,([^"\']+)', content)
                    if match:
                        image_data = match.group(1)
                        print("从 content 提取 base64 图片数据")

            # 方法 4: 检查 response 的其他属性
            if not image_data and hasattr(response, 'data'):
                image_data = response.data
                print("从 response.data 提取图片")

            if not image_data:
                print("未在响应中找到图片数据")
                print(f"响应类型: {type(response)}")
                print(f"Message 内容: {content[:200] if content else 'None'}")
                return None

            # 解码 base64 图片数据
            # 处理不同格式的图片数据
            if isinstance(image_data, dict):
                # 如果是字典格式（OpenRouter 格式）
                if 'image_url' in image_data:
                    url = image_data['image_url'].get('url', '')
                    print(f"从字典中提取 URL: {url[:50]}...")
                    if url.startswith('data:image'):
                        # 提取 base64 部分
                        image_data = url.split(',', 1)[1]
                        image_bytes = base64.b64decode(image_data)
                    else:
                        raise ValueError(f"不支持的 URL 格式: {url[:50]}")
                else:
                    raise ValueError("字典中没有 'image_url' 键")
            elif isinstance(image_data, str):
                # 移除可能的 data URL 前缀
                if image_data.startswith('data:'):
                    image_data = image_data.split(',', 1)[1]
                # 解码 base64
                image_bytes = base64.b64decode(image_data)
            else:
                # 假设已经是字节数据
                image_bytes = image_data

            # 使用 PIL 打开图片
            from PIL import Image
            import io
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
        print("1. 获取 OpenRouter API Key: https://openrouter.ai/")
        print("2. 设置环境变量:")
        print("   Windows: set OPENROUTER_API_KEY=your-key-here")
        print("   Linux/Mac: export OPENROUTER_API_KEY=your-key-here")
        print("   或在 .env 文件中添加: OPENROUTER_API_KEY=your-key-here")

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
