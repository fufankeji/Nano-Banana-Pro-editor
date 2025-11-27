# Google ADK + LiteLLM + OpenRouter 对话示例设置指南

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

或者手动安装：

```bash
pip install google-genai==1.19.0 litellm requests
```

### 2. 设置 API Key

你需要从 OpenRouter 获取 API Key：
1. 访问 https://openrouter.ai/
2. 注册/登录账号
3. 在 Keys 页面创建 API Key

#### Windows (PowerShell):
```powershell
$env:OPENROUTER_API_KEY="your-api-key-here"
```

#### Windows (CMD):
```cmd
set OPENROUTER_API_KEY=your-api-key-here
```

#### Linux/Mac:
```bash
export OPENROUTER_API_KEY="your-api-key-here"
```

### 3. 运行示例

```bash
python gemini_chat_example.py
```

## 代码说明

### 核心配置

```python
# OpenRouter API 配置
base_url = "https://openrouter.ai/api/v1"
model_name = "google/gemini-3-pro-image-preview"

# LiteLLM 模型格式
litellm_model = f"openrouter/{model_name}"

# 初始化模型
model = GenerativeModel(
    model_name=litellm_model,
    generation_config=types.GenerateContentConfig(
        temperature=0.7,
        top_p=0.9,
        max_output_tokens=2048,
    ),
    client_config={
        "api_key": api_key,
        "base_url": base_url,
        "provider": "openrouter"
    }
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
**解决方案**: 检查 OPENROUTER_API_KEY 环境变量是否正确设置

### 问题 2: 模型不可用
```
❌ 发生错误: Model not found
```
**解决方案**: 确认模型名称正确，访问 OpenRouter 查看可用模型列表

### 问题 3: 网络连接问题
```
❌ 发生错误: Connection timeout
```
**解决方案**: 检查网络连接，可能需要配置代理

## 参考链接

- OpenRouter 模型页面: https://openrouter.ai/google/gemini-3-pro-image-preview
- Google ADK 文档: https://google.github.io/adk-docs/
- LiteLLM 文档: https://docs.litellm.ai/
- OpenRouter 文档: https://openrouter.ai/docs

## 扩展功能

如需添加更多功能，可以参考：
- 流式输出 (streaming)
- 多轮对话历史
- 系统提示词配置
- 错误重试机制
