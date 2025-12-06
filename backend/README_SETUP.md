# Google Gemini API 设置指南

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

或者手动安装：

```bash
pip install google-genai requests python-dotenv pillow
```

### 2. 设置 API Key

你需要从 Google AI Studio 获取 API Key：
1. 访问 https://aistudio.google.com/apikey
2. 登录 Google 账号
3. 创建 API Key

#### Windows (PowerShell):
```powershell
$env:GEMINI_API_KEY="your-api-key-here"
```

#### Windows (CMD):
```cmd
set GEMINI_API_KEY=your-api-key-here
```

#### Linux/Mac:
```bash
export GEMINI_API_KEY="your-api-key-here"
```

### 3. 运行示例

```bash
python gemini_chat_example.py
```

## 代码说明

### 核心配置

```python
from google import genai
from google.genai import types

# 初始化 Gemini 客户端
client = genai.Client(api_key="your-api-key")

# 模型名称
model_name = "gemini-2.0-flash-exp"

# 生成图片
response = client.models.generate_content(
    model=model_name,
    contents="Generate an image of...",
    config=types.GenerateContentConfig(
        response_modalities=["Text", "Image"],
        temperature=0.7,
    )
)
```

### 两种运行模式

1. **预设问题模式**: 自动运行几个预设问题
2. **交互式对话模式**: 可以手动输入问题与 AI 对话

## 配置参数说明

- `temperature`: 控制输出的随机性 (0.0-1.0)，值越高越随机
- `top_p`: 核采样参数 (0.0-1.0)
- `max_output_tokens`: 最大输出 token 数量

## 故障排除

### 问题 1: API Key 错误
```
❌ 发生错误: Authentication failed
```
**解决方案**: 检查 GEMINI_API_KEY 环境变量是否正确设置

### 问题 2: 模型不可用
```
❌ 发生错误: Model not found
```
**解决方案**: 确认模型名称正确，访问 Google AI Studio 查看可用模型列表

### 问题 3: 网络连接问题
```
❌ 发生错误: Connection timeout
```
**解决方案**: 检查网络连接，可能需要配置代理

## 参考链接

- Google AI Studio: https://aistudio.google.com/
- Gemini API 文档: https://ai.google.dev/gemini-api/docs
- Gemini 图像生成: https://ai.google.dev/gemini-api/docs/image-generation

## 扩展功能

如需添加更多功能，可以参考：
- 流式输出 (streaming)
- 多轮对话历史
- 系统提示词配置
- 错误重试机制
