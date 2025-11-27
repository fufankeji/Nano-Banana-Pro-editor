import { Sparkles } from 'lucide-react';
import { CreativeCard } from './components/CreativeCard';
import { CreativeGenerationPage } from './components/CreativeGenerationPage';
import { useState } from 'react';

export default function App() {
  const [currentPage, setCurrentPage] = useState<'home' | 'creative-generation'>('home');

  const creativeOptions = [
    {
      id: 1,
      title: '生成模特摄影',
      description: '使用AI创建专业时尚摄影',
      image: 'https://images.unsplash.com/photo-1637067751055-4c75acba9936?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxmYXNoaW9uJTIwbW9kZWwlMjBwaG90b2dyYXBoeXxlbnwxfHx8fDE3NjM5NzI4MDh8MA&ixlib=rb-4.1.0&q=80&w=1080',
      disabled: true,
    },
    {
      id: 2,
      title: '生成广告创意',
      description: '使用AI图形引擎创建定制广告',
      image: 'https://images.unsplash.com/photo-1532617754634-819393ff5106?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxhZHZlcnRpc2luZyUyMGRlc2lnbiUyMGNyZWF0aXZlfGVufDF8fHx8MTc2Mzg5MDIzOHww&ixlib=rb-4.1.0&q=80&w=1080',
      disabled: false,
      onClick: () => setCurrentPage('creative-generation'),
    },
    {
      id: 3,
      title: '生成营销视频',
      description: '将图片转换为吸引人的视频内容',
      image: 'https://images.unsplash.com/photo-1654288891700-95f67982cbcc?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHx2aWRlbyUyMHByb2R1Y3Rpb24lMjBjYW1lcmF8ZW58MXx8fHwxNzYzOTY5NDMyfDA&ixlib=rb-4.1.0&q=80&w=1080',
      disabled: true,
    },
    {
      id: 4,
      title: '生成产品图片',
      description: '从文本提示生成产品图片',
      image: 'https://images.unsplash.com/photo-1726133731374-31f3ab7d29d9?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxwcm9kdWN0JTIwcGhvdG9ncmFwaHklMjBzaG9lc3xlbnwxfHx8fDE3NjM5NzI4MDh8MA&ixlib=rb-4.1.0&q=80&w=1080',
      disabled: true,
    },
    {
      id: 5,
      title: '从画布生成图片',
      description: '通过排列素材生成图片',
      image: 'https://images.unsplash.com/photo-1591784382742-20f1f7d94f9c?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxiZXZlcmFnZSUyMGNhbiUyMHByb2R1Y3R8ZW58MXx8fHwxNzYzOTcyODA4fDA&ixlib=rb-4.1.0&q=80&w=1080',
      disabled: true,
    },
    {
      id: 6,
      title: '训练定制模型',
      description: '训练专属AI模型以生成品牌化图像',
      image: 'https://images.unsplash.com/photo-1624154670578-42532d763bd3?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxsYXB0b3AlMjBhaSUyMHRyYWluaW5nfGVufDF8fHx8MTc2Mzk3MjgwOHww&ixlib=rb-4.1.0&q=80&w=1080',
      disabled: true,
    },
  ];

  // Show creative generation page
  if (currentPage === 'creative-generation') {
    return <CreativeGenerationPage onBack={() => setCurrentPage('home')} />;
  }

  // Show home page
  return (
    <div className="min-h-screen bg-[#0a0a0a] text-white">
      {/* Top Navigation Bar */}
      <nav className="border-b border-gray-800 px-6 py-3 bg-[#0f0f0f]">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="text-lg font-semibold bg-gradient-to-r from-orange-400 to-red-400 bg-clip-text text-transparent">
              Nano Banana 设计系统
            </span>
            <span className="text-gray-500">by</span>
            <span className="text-gray-300">木羽Cheney</span>
          </div>
          <a
            href="https://example.com/course"
            target="_blank"
            rel="noopener noreferrer"
            className="px-4 py-2 bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-600 hover:to-red-600 rounded-lg text-sm font-medium transition-all transform hover:scale-105"
          >
            点击获取课程优惠
          </a>
        </div>
      </nav>

      {/* Main Content */}
      <div className="flex items-center justify-center min-h-[calc(100vh-60px)] p-8">
        <main className="w-full max-w-7xl">
        {/* Welcome Section */}
        <div className="mb-10">
          <div className="flex items-center gap-2 mb-3">
            <Sparkles className="w-5 h-5 text-green-500 animate-pulse" />
          </div>
          <h1 className="mb-2">
            欢迎使用 AI 文生图应用
          </h1>
          <p className="text-gray-500 text-sm">
            今天想要创作什么内容？
          </p>
        </div>

        {/* Creative Options Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5 mb-8">
          {creativeOptions.map((option, index) => (
            <CreativeCard
              key={option.id}
              title={option.title}
              description={option.description}
              image={option.image}
              index={index}
              disabled={option.disabled}
              onClick={option.onClick}
            />
          ))}
        </div>

        {/* Navigation Link */}
        <div>
          <button className="text-gray-500 hover:text-white transition-colors text-sm">
            或者，返回首页
          </button>
        </div>
        </main>
      </div>
    </div>
  );
}