# AI营销平台前端项目

## 项目概述
这是一个基于 React + Vite + TypeScript + Tailwind CSS 的现代化前端项目,用于AI营销平台的用户界面。

## 技术栈
- **React 18.3.1** - UI框架
- **TypeScript 5.7.2** - 类型安全
- **Vite 6.3.5** - 构建工具
- **Tailwind CSS 3.4.17** - 样式框架
- **Radix UI** - 无障碍UI组件库
- **Lucide React** - 图标库

## 项目结构
```
frontend/
├── src/
│   ├── components/
│   │   ├── ui/              # 可复用UI组件(基于Radix UI)
│   │   ├── figma/           # Figma相关组件
│   │   ├── CreativeCard.tsx # 创意卡片组件
│   │   └── CreativeGenerationPage.tsx # 创意生成页面
│   ├── styles/
│   │   └── globals.css      # 全局样式和CSS变量
│   ├── App.tsx              # 应用主组件
│   ├── main.tsx             # 应用入口
│   └── index.css            # 主样式文件
├── public/                  # 静态资源
├── index.html              # HTML模板
├── package.json            # 项目配置
├── tsconfig.json           # TypeScript配置
├── tailwind.config.js      # Tailwind配置
├── postcss.config.js       # PostCSS配置
└── vite.config.ts          # Vite配置
```

## 安装和运行

### 安装依赖
```bash
cd frontend
npm install
```

### 开发模式
```bash
npm run dev
```
访问 http://localhost:3000

### 构建生产版本
```bash
npm run build
```

### 预览生产构建
```bash
npm run preview
```

## 主要功能
1. **首页** - 展示6个创意选项卡片
   - 生成模特摄影
   - 生成广告创意 (已启用)
   - 生成营销视频
   - 生成产品图片
   - 从画布生成图片
   - 训练定制模型

2. **创意生成页面** - AI媒体助手
   - 图像/视频切换
   - 素材上传
   - AI模型选择 (Gemini 2.5 Flash等)
   - 变体生成选项
   - 实时生成预览
   - 图片放大查看

## UI组件库
项目使用基于 Radix UI 的自定义组件库,包括:
- Button, Card, Dialog
- Select, Input, Textarea
- Progress, Slider
- Tabs, Accordion
- 等50+个组件

## 样式系统
- 使用 Tailwind CSS utility-first 方法
- CSS 变量用于主题定制
- 支持深色模式
- 自定义动画 (fadeIn, shimmer, shine)

## 注意事项
- 所有UI元素和样式已完整保留
- 图片使用 Unsplash 的占位图
- 后端API接口需要单独配置
- 项目已配置路径别名 `@/` 指向 `src/`

## 后续集成
当准备接入 FastAPI 后端时:
1. 在 `vite.config.ts` 中配置代理
2. 创建 API 服务层
3. 替换模拟数据为真实API调用
4. 添加错误处理和加载状态

## 开发建议
- 使用 TypeScript 严格模式
- 遵循组件化开发原则
- 保持样式的可维护性
- 注意性能优化
