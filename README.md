
<div align="center">
  <h1>🚀 Nano Banana Pro Editor</h1>
  <p><em>An image editing tool based on Nano Banana Pro, supporting image-to-image editing, multi-image blending, style transfer, and more</em></p>
  <span><a href="./README_zh.md">中文</a> | English</span>
</div>

## ✨ Project Overview

Nano Banana Pro Editor is a multifunctional image editor.


https://github.com/user-attachments/assets/a49ba227-2c2e-4ce9-bf18-dedc6e03d35f


It supports text-to-image, image-to-image, multi-image blending, and style transfer.

Users can customize resolution, aspect ratio, and generate multiple images concurrently.

## 🎯 Core Features

- **Image Editing**: Modify and stylize images based on text prompts
- **Multi-image Blending**: Support for composite editing with multiple images
- **Multi-round Editing of Generated Images**: Iteratively refine generated images to optimize results
- **Prompt Optimization**: Automatically parse text instructions and optimize prompts
- **Environment-friendly Configuration**: Configure API keys and parameters via environment variables

## 🏗 System Architecture

<img width="2816" height="1536" alt="202511271211132" src="https://github.com/user-attachments/assets/6bb4fe58-2002-423b-88ad-6105d9946b1a" />

The core of this project’s architecture is the introduction of a middle layer to decouple business logic from specific model providers:

1. **OpenRouter (Unified Gateway)**: As the model aggregation layer, it aggregates models from multiple providers such as Google, OpenAI, and Anthropic. With a single API key, we can access Nano Banana Pro.
2. **LiteLLM (Unified Interface)**: As a Python library, it unifies differences between various model API formats (such as OpenAI vs Google formats).

## 🚀 Quick Start

### Configure API Key

Create a `.env` file and add your OpenRouter API Key:

```bash
  # Create .env file
  echo "OPENROUTER_API_KEY=your-api-key-here" > .env
````

### Install Dependencies

```bash
  cd backend
  # Create virtual environment
  python -m venv venv

  # Activate virtual environment
  # Linux/Mac:
  source venv/bin/activate

  # Windows:
  venv\Scripts\activatee
  # Install Python dependencies
  pip install -r requirements.txt

```

### Start Backend Service

```bash
  python run.py
```

### Start Frontend

```bash
  cd frontend
  npm install
  npm run dev
```

## 🙈 Contributing

You’re welcome to contribute via PRs or issues on GitHub. We warmly welcome all kinds of contributions, including feature improvements, bug fixes, or documentation enhancements.

## 😎 Tech Community

Explore our tech community 👉 [Large Model Tech Community | Funspace](https://kq4b3vgg5b.feishu.cn/wiki/JuJSwfbwmiwvbqkiQ7LcN1N1nhd)

Scan to add our community contact, join the technical group chat, and learn together with other members.

<div align="center">
<img src="assets\交流群.jpg" width="200" alt="Tech community QR code">
<div>

