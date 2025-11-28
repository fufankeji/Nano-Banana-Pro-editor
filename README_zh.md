<div align="center">
  <h1>🚀 Nano Banana Pro 编辑器</h1>
  <p><em>基于 Nano Banana Pro 的图片编辑工具，支持图像到图像编辑、多图混合、风格转换等功能</em></p>
  <span>中文 | <a href="./README.md">English</a></span>
</div>

## ✨ 项目概述

Nano Banana Pro 编辑器是一款多功能图像编辑器


https://github.com/user-attachments/assets/c010deee-ab3f-4d44-8128-abdfa8c8a249


支持文生图、图生图、多图混合、风格转换等功能

用户可自定义分辨率、宽高比以及并发生成多张图片。

## 🎯 核心功能

- **图像编辑**：基于文本描述对图片进行多样化修改和风格转换
- **多图混合**：支持多张图像的组合编辑
- **生成图片多轮修改**：支持对生成图片进行多轮修改，优化编辑效果
- **提示词优化**：自动解析文本指令，优化提示词
- **环境配置友好**：支持通过环境变量配置API密钥及参数

## 🏗 系统架构

<img width="2816" height="1536" alt="202511271211132" src="https://github.com/user-attachments/assets/bc0a2b59-5016-4208-851c-d803356b905d" />


本项目的架构核心在于引入了中间层，解耦了业务逻辑与具体模型提供商：

1.  **OpenRouter（统一网关）**：作为模型聚合层，它聚合了 Google、OpenAI、Anthropic 等多家厂商的模型。我们只需一个 API Key 即可访问 Nano Banana Pro。
2.  **LiteLLM（统一接口）**：作为 Python 库，它抹平了不同模型 API 格式的差异（如 OpenAI 格式 vs Google 格式）。

## 🚀  快速开始
### 配置 API Key

创建 `.env` 文件并添加 OpenRouter API Key：

```bash
  # 创建 .env 文件
  echo "OPENROUTER_API_KEY=your-api-key-here" > .env
```
### 安装依赖
```bash
  cd backend
 # 创建虚拟环境
  python -m venv venv

  # 激活虚拟环境
  # Linux/Mac:
  source venv/bin/activate

  # Windows:
  venv\Scripts\activatee
  # 安装 Python 依赖
  pip install -r requirements.txt

```

### 启动后端服务

```bash
  python run.py
```

### 启动前端依赖
```bash
  cd frontend
  npm install
  npm run dev
```

## 🙈 贡献
欢迎通过GitHub提交 PR 或者issues来对项目进行贡献。我们非常欢迎任何形式的贡献，包括功能改进、bug修复或是文档优化。

## 😎 技术交流
探索我们的技术社区 👉 [大模型技术社区丨赋范空间](https://kq4b3vgg5b.feishu.cn/wiki/JuJSwfbwmiwvbqkiQ7LcN1N1nhd)

扫描添加小可爱，加入技术交流群，与其他小伙伴一起交流学习。
<div align="center">
<img src="assets\交流群.jpg" width="200" alt="技术交流群二维码">
<div>

