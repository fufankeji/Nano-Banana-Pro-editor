"""
Gemini 3 Pro Image 图片编辑器
使用 Google Gemini 3 Pro Image (Nano Banana Pro) 进行图片编辑

主要功能：
1. 图片到图片编辑（Image-to-Image）
2. 基于文本指令修改图片
3. 支持局部编辑、风格转换、物体添加/删除等
4. 支持多图片混合
"""

import os
import base64
import re
from datetime import datetime
from pathlib import Path
from PIL import Image
import io
import litellm
from litellm import completion
from dotenv import load_dotenv

# 加载环境变量
load_dotenv(override=True)


class GeminiImageEditor:
    """Gemini 3 Pro Image 编辑器类"""

    def __init__(self, api_key: str = None):
        """
        初始化图片编辑器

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
        self.output_dir = Path("edited_images")
        self.output_dir.mkdir(exist_ok=True)

        print(f"✅ Gemini Image Editor 初始化成功")
        print(f"📁 编辑后的图片保存目录: {self.output_dir.absolute()}")

    def _encode_image_to_base64(self, image_path: str) -> str:
        """
        将本地图片编码为 base64 格式

        Args:
            image_path: 图片文件路径

        Returns:
            base64 编码的图片数据 (data URL 格式)
        """
        try:
            with open(image_path, "rb") as image_file:
                image_data = image_file.read()
                base64_encoded = base64.b64encode(image_data).decode('utf-8')

                # 检测图片格式
                image_path_lower = image_path.lower()
                if image_path_lower.endswith('.png'):
                    mime_type = 'image/png'
                elif image_path_lower.endswith('.jpg') or image_path_lower.endswith('.jpeg'):
                    mime_type = 'image/jpeg'
                elif image_path_lower.endswith('.webp'):
                    mime_type = 'image/webp'
                else:
                    mime_type = 'image/jpeg'  # 默认

                return f"data:{mime_type};base64,{base64_encoded}"

        except Exception as e:
            raise ValueError(f"无法读取图片文件 {image_path}: {e}")

    def edit_image(
        self,
        input_image_path: str,
        edit_instruction: str,
        output_filename: str = None,
        resolution: str = "2K",
        aspect_ratio: str = None
    ) -> str:
        """
        编辑图片

        Args:
            input_image_path: 输入图片路径
            edit_instruction: 编辑指令（文本描述如何修改图片）
            output_filename: 输出文件名（不含扩展名），如果为 None 则自动生成
            resolution: 输出分辨率 ("1K", "2K", "4K")
            aspect_ratio: 输出宽高比（如果为 None 则保持原图比例）

        Returns:
            保存的文件路径
        """
        try:
            print(f"\n{'='*60}")
            print(f"🖼️  开始编辑图片...")
            print(f"📁 输入图片: {input_image_path}")
            print(f"✏️  编辑指令: {edit_instruction}")
            print(f"📐 输出分辨率: {resolution}")
            if aspect_ratio:
                print(f"📏 输出宽高比: {aspect_ratio}")
            print(f"{'='*60}\n")

            # 确保环境变量已设置（在 run_in_executor 中可能丢失）
            os.environ["OPENROUTER_API_KEY"] = self.api_key

            # 检查输入图片是否存在
            if not os.path.exists(input_image_path):
                raise ValueError(f"输入图片不存在: {input_image_path}")

            # 编码图片为 base64
            print("⏳ 正在编码输入图片...")
            image_base64 = self._encode_image_to_base64(input_image_path)
            print(f"✅ 图片编码完成 (大小: {len(image_base64)} 字符)")

            # 构建完整的提示词
            full_prompt = f"{edit_instruction}"
            if resolution or aspect_ratio:
                full_prompt += "\n\n[Output settings:"
                if resolution:
                    full_prompt += f" resolution={resolution}"
                if aspect_ratio:
                    full_prompt += f" aspect_ratio={aspect_ratio}"
                full_prompt += "]"

            print("\n⏳ 正在编辑图片，请稍候...")
            print(f"🔑 API Key 状态: {'已设置' if self.api_key else '未设置'}")

            # 确保 litellm 全局配置正确
            os.environ["OPENROUTER_API_KEY"] = self.api_key
            litellm.openrouter_key = self.api_key
            litellm.api_key = self.api_key

            try:
                # 调用 API 进行图片编辑
                response = completion(
                    model=self.model_name,
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": image_base64
                                    }
                                },
                                {
                                    "type": "text",
                                    "text": full_prompt
                                }
                            ]
                        }
                    ],
                    modalities=["text", "image"],  # 关键：指定输出模式为图片
                    temperature=0.7,
                )

                # 调试信息
                print(f"\n调试信息：")
                if hasattr(response, 'choices') and response.choices:
                    choice = response.choices[0]
                    if hasattr(choice, 'message'):
                        message = choice.message
                        print(f"Message content: {message.content[:100] if message.content else 'None'}")

                        if hasattr(message, 'images') and message.images:
                            print(f"✅ 找到 {len(message.images)} 张编辑后的图片")

            except Exception as api_error:
                print(f"\n❌ API 调用失败: {type(api_error).__name__}: {api_error}")

                # 尝试提取更详细的错误信息
                if hasattr(api_error, 'response'):
                    print(f"📋 Response 属性: {api_error.response}")
                if hasattr(api_error, 'message'):
                    print(f"📋 Message 属性: {api_error.message}")
                if hasattr(api_error, '__dict__'):
                    print(f"📋 错误对象详情: {api_error.__dict__}")

                import traceback
                print("\n📋 完整错误堆栈:")
                traceback.print_exc()
                return None

            # 保存编辑后的图片
            saved_path = self._save_image(response, edit_instruction, output_filename)

            if saved_path:
                print(f"\n✅ 图片编辑成功！")
                print(f"💾 保存路径: {saved_path}")
                return saved_path
            else:
                print(f"\n❌ 图片编辑失败")
                return None

        except Exception as e:
            print(f"\n❌ 编辑图片时出错: {e}")
            import traceback
            traceback.print_exc()
            return None

    def blend_images(
        self,
        image_paths: list,
        blend_instruction: str,
        output_filename: str = None,
        resolution: str = "2K"
    ) -> str:
        """
        混合多张图片

        Args:
            image_paths: 输入图片路径列表（最多 14 张）
            blend_instruction: 混合指令（描述如何组合这些图片）
            output_filename: 输出文件名
            resolution: 输出分辨率

        Returns:
            保存的文件路径
        """
        try:
            if len(image_paths) > 14:
                raise ValueError("最多支持 14 张图片混合")

            print(f"\n{'='*60}")
            print(f"🎨 开始混合 {len(image_paths)} 张图片...")
            print(f"✏️  混合指令: {blend_instruction}")
            print(f"{'='*60}\n")

            # 确保环境变量已设置（在 run_in_executor 中可能丢失）
            os.environ["OPENROUTER_API_KEY"] = self.api_key

            # 编码所有图片
            content_parts = []

            for i, img_path in enumerate(image_paths, 1):
                print(f"⏳ 正在编码第 {i} 张图片: {img_path}")
                if not os.path.exists(img_path):
                    raise ValueError(f"图片不存在: {img_path}")

                image_base64 = self._encode_image_to_base64(img_path)
                content_parts.append({
                    "type": "image_url",
                    "image_url": {
                        "url": image_base64
                    }
                })

            # 添加文本指令
            full_prompt = f"{blend_instruction}\n\n[Output settings: resolution={resolution}]"
            content_parts.append({
                "type": "text",
                "text": full_prompt
            })

            print("\n⏳ 正在混合图片，请稍候...")
            print(f"🔑 API Key 状态: {'已设置' if self.api_key else '未设置'}")

            # 确保 litellm 全局配置正确
            os.environ["OPENROUTER_API_KEY"] = self.api_key
            litellm.openrouter_key = self.api_key
            litellm.api_key = self.api_key

            # 调用 API
            response = completion(
                model=self.model_name,
                messages=[
                    {
                        "role": "user",
                        "content": content_parts
                    }
                ],
                modalities=["text", "image"],
                temperature=0.7,
            )

            # 保存结果
            saved_path = self._save_image(response, blend_instruction, output_filename)

            if saved_path:
                print(f"\n✅ 图片混合成功！")
                print(f"💾 保存路径: {saved_path}")
                return saved_path
            else:
                print(f"\n❌ 图片混合失败")
                return None

        except Exception as e:
            print(f"\n❌ 混合图片时出错: {e}")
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
        从 API 响应中提取并保存图片

        Args:
            response: litellm 响应对象
            prompt: 原始提示词（用于生成文件名）
            output_filename: 指定的文件名

        Returns:
            保存的文件路径
        """
        try:
            if not response or not response.choices:
                print("响应中没有找到 choices")
                return None

            choice = response.choices[0]
            message = choice.message

            # 提取图片数据
            image_data = None

            if hasattr(message, 'images') and message.images:
                if isinstance(message.images, list) and len(message.images) > 0:
                    image_data = message.images[0]
                else:
                    image_data = message.images

            if not image_data:
                print("未在响应中找到图片数据")
                return None

            # 解码图片数据
            if isinstance(image_data, dict):
                if 'image_url' in image_data:
                    url = image_data['image_url'].get('url', '')
                    if url.startswith('data:image'):
                        image_data = url.split(',', 1)[1]
                        image_bytes = base64.b64decode(image_data)
                    else:
                        raise ValueError(f"不支持的 URL 格式: {url[:50]}")
                else:
                    raise ValueError("字典中没有 'image_url' 键")
            elif isinstance(image_data, str):
                if image_data.startswith('data:'):
                    image_data = image_data.split(',', 1)[1]
                image_bytes = base64.b64decode(image_data)
            else:
                image_bytes = image_data

            # 使用 PIL 打开图片
            image = Image.open(io.BytesIO(image_bytes))

            # 生成文件名
            if output_filename:
                filename = f"{output_filename}.png"
            else:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                prompt_preview = prompt[:20].replace(" ", "_").replace("/", "_")
                filename = f"edited_{prompt_preview}_{timestamp}.png"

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


def main():
    """运行示例"""
    try:
        # 初始化编辑器
        editor = GeminiImageEditor()

        print("\n" + "=" * 60)
        print("Gemini 3 Pro Image 编辑器 - 示例")
        print("=" * 60)

        # 提示用户选择模式
        print("\n请选择操作模式：")
        print("1. 编辑单张图片")
        print("2. 混合多张图片")
        print("3. 运行预设示例（需要示例图片）")

        choice = input("\n请选择 (1/2/3): ").strip()

        if choice == "1":
            # 单图编辑模式
            image_path = input("请输入图片路径: ").strip()
            edit_instruction = input("请输入编辑指令（如何修改这张图片）: ").strip()

            output_filename = input("输出文件名（可选，直接回车跳过）: ").strip()
            if not output_filename:
                output_filename = None

            editor.edit_image(
                input_image_path=image_path,
                edit_instruction=edit_instruction,
                output_filename=output_filename,
                resolution="2K"
            )

        elif choice == "2":
            # 多图混合模式
            print("\n请输入图片路径（每行一个，输入空行结束）：")
            image_paths = []
            while True:
                path = input(f"图片 {len(image_paths) + 1} 路径: ").strip()
                if not path:
                    break
                image_paths.append(path)

            if not image_paths:
                print("❌ 至少需要一张图片")
                return

            blend_instruction = input("\n请输入混合指令（如何组合这些图片）: ").strip()

            output_filename = input("输出文件名（可选，直接回车跳过）: ").strip()
            if not output_filename:
                output_filename = None

            editor.blend_images(
                image_paths=image_paths,
                blend_instruction=blend_instruction,
                output_filename=output_filename,
                resolution="2K"
            )

        elif choice == "3":
            # 预设示例
            print("\n⚠️  预设示例需要示例图片")
            print("请确保已有图片文件，或先使用 gemini_image_generator.py 生成一些图片")

            # 检查是否有已生成的图片
            generated_dir = Path("generated_images")
            if generated_dir.exists():
                images = list(generated_dir.glob("*.png"))
                if images:
                    print(f"\n找到 {len(images)} 张已生成的图片：")
                    for i, img in enumerate(images[:5], 1):
                        print(f"{i}. {img.name}")

                    img_choice = input("\n选择要编辑的图片编号（1-5），或输入自定义路径: ").strip()

                    if img_choice.isdigit() and 1 <= int(img_choice) <= min(5, len(images)):
                        sample_image = str(images[int(img_choice) - 1])
                    else:
                        sample_image = img_choice
                else:
                    sample_image = input("请输入图片路径: ").strip()
            else:
                sample_image = input("请输入图片路径: ").strip()

            # 示例编辑任务
            print("\n选择编辑任务：")
            print("1. 改变风格（如：变成水彩画风格）")
            print("2. 改变背景")
            print("3. 添加元素")
            print("4. 改变光照")

            task_choice = input("选择任务 (1/2/3/4): ").strip()

            instructions = {
                "1": "Transform this image into watercolor painting style, with soft brush strokes and vibrant colors",
                "2": "Replace the background with a futuristic cityscape at sunset, keep the foreground elements intact",
                "3": "Add floating sparkles and light particles around the main subject, creating a magical atmosphere",
                "4": "Change the lighting to golden hour, with warm sunset tones and dramatic shadows"
            }

            instruction = instructions.get(task_choice, instructions["1"])

            editor.edit_image(
                input_image_path=sample_image,
                edit_instruction=instruction,
                resolution="2K"
            )

        print("\n" + "=" * 60)
        print("✅ 操作完成！")
        print(f"📁 请查看 {editor.output_dir.absolute()} 目录")
        print("=" * 60)

    except ValueError as e:
        print(f"\n❌ 初始化失败: {e}")
        print("\n💡 请确保已设置 OPENROUTER_API_KEY 环境变量")
    except Exception as e:
        print(f"\n❌ 运行出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
