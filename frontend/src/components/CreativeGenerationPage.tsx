import { Sparkles, ImageIcon, Video, ChevronDown, X, ArrowRight, Upload, Wand2, AlertCircle, Search, Plus, Rocket, Target, Users, HelpCircle, Settings } from 'lucide-react';
import { useState, useEffect } from 'react';
import { ImageWithFallback } from './figma/ImageWithFallback';
import { ImageGenerationService, APIError } from '../services/imageGenerationService';
import type { ResolutionType, AspectRatioType, ModelType } from '../types/api';

interface CreativeGenerationPageProps {
  onBack: () => void;
}

export function CreativeGenerationPage({ onBack }: CreativeGenerationPageProps) {
  const [activeTab, setActiveTab] = useState<'image' | 'video'>('image');
  const [uploadedImages, setUploadedImages] = useState<string[]>([]);
  const [generatedImages, setGeneratedImages] = useState<string[]>([]); // 素材库（历史图片）
  const [newlyGeneratedImages, setNewlyGeneratedImages] = useState<string[]>([]); // 新生成的图片（显示在上方）
  const [isGenerating, setIsGenerating] = useState(false);
  const [isPanelExpanded, setIsPanelExpanded] = useState(false);
  const [promptText, setPromptText] = useState('');
  const [showFeatureCards, setShowFeatureCards] = useState(true);
  const [showModelDropdown, setShowModelDropdown] = useState(false);
  const [showVariationsDropdown, setShowVariationsDropdown] = useState(false);
  const [showResolutionDropdown, setShowResolutionDropdown] = useState(false);
  const [showAspectRatioDropdown, setShowAspectRatioDropdown] = useState(false);
  const [generatingCount, setGeneratingCount] = useState(0);
  const [loadingImages, setLoadingImages] = useState<boolean[]>([]);
  const [selectedVariationLabel, setSelectedVariationLabel] = useState('同时生成 1 张图像');
  const [enlargedImage, setEnlargedImage] = useState<string | null>(null);
  const [selectedModel, setSelectedModel] = useState({
    name: 'Nano Banana Pro',
    icon: '🔥',
    color: 'from-orange-400 to-red-400'
  });
  const [selectedVariations, setSelectedVariations] = useState(1);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [selectedResolution, setSelectedResolution] = useState<ResolutionType>('2K');
  const [selectedAspectRatio, setSelectedAspectRatio] = useState<AspectRatioType>('1:1');
  const [galleryExpanded, setGalleryExpanded] = useState(false);
  const [galleryPage, setGalleryPage] = useState(0);

  // 在组件加载时获取历史图片
  useEffect(() => {
    const loadHistoryImages = async () => {
      try {
        console.log('📚 加载历史图片...');
        const historyImages = await ImageGenerationService.getHistoryImages();
        console.log(`✅ 加载了 ${historyImages.length} 张历史图片`);
        setGeneratedImages(historyImages);
      } catch (error) {
        console.error('❌ 加载历史图片失败:', error);
        // 不显示错误,静默失败
      }
    };

    loadHistoryImages();
  }, []); // 空依赖数组表示只在组件挂载时执行一次

  const modelOptions = [
    {
      name: 'Nano Banana Pro',
      icon: '🔥',
      description: 'Advanced AI model with improved text rendering and enhanced creative controls',
      color: 'from-orange-400 to-red-400'
    },
    {
      name: 'Gemini 2.5 Flash',
      icon: '🔥',
      description: 'Generates consistent product shots in a studio style',
      color: 'from-blue-400 to-purple-400'
    },
    {
      name: 'Flux Kontext',
      icon: '⚡',
      description: 'Maintains context for complex product scenes',
      color: 'from-purple-400 to-pink-400'
    }
  ];

  const variationOptions = [
    { label: '同时生成 1 张图像', value: 1 },
    { label: '同时生成 2 张图像', value: 2 },
    { label: '同时生成 3 张图像', value: 3 },
    { label: '同时生成 4 张图像', value: 4 }
  ];

  const resolutionOptions: ResolutionType[] = ['2K', '4K'];
  const aspectRatioOptions: AspectRatioType[] = ['1:1', '16:9', '9:16', '4:3', '3:4'];

  const featureCards = [
    { 
      title: 'AI 图像', 
      images: [
        'https://images.unsplash.com/photo-1753928578920-c3e936415a21?w=400',
        'https://images.unsplash.com/photo-1552851701-926553c6ad9c?w=400'
      ]
    },
    { 
      title: '虚拟试穿', 
      images: [
        'https://images.unsplash.com/photo-1620777888789-0ee95b57a277?w=400',
        'https://images.unsplash.com/photo-1532617754634-819393ff5106?w=400'
      ]
    },
    { 
      title: 'AI 视频', 
      images: [
        'https://images.unsplash.com/photo-1588796460666-590f1d712a2e?w=400'
      ]
    },
    { 
      title: '移除和替换', 
      images: [
        'https://images.unsplash.com/photo-1552851701-926553c6ad9c?w=400',
        'https://images.unsplash.com/photo-1588796460666-590f1d712a2e?w=400'
      ]
    },
  ];

  const handleGenerate = async () => {
    // 验证提示词
    if (!promptText.trim()) {
      setErrorMessage('请输入提示词');
      return;
    }

    // 确定要生成的数量
    const count = selectedVariations === 0 ? 1 : selectedVariations;

    setIsGenerating(true);
    setGeneratingCount(count);
    setNewlyGeneratedImages([]); // 清空新生成的图片，而不是素材库
    setErrorMessage(null);
    setLoadingImages(new Array(count).fill(true));
    setShowFeatureCards(false); // 隐藏示例图片

    const newImages: string[] = [];

    try {
      console.log(`🎨 Starting generation of ${count} image(s)...`);

      // 循环生成每张图片
      for (let i = 0; i < count; i++) {
        console.log(`🎨 Generating image ${i + 1}/${count}...`);

        try {
          const response = await ImageGenerationService.generateImage({
            prompt: promptText,
            resolution: selectedResolution,
            aspect_ratio: selectedAspectRatio,
            // 使用后端默认模型,每次只生成1张
            variations: 1,
            enable_search: false,
            // 发送所有上传的图片用于多图片混合
            uploaded_images: uploadedImages.length > 0 ? uploadedImages : null,
          });

          if (response.status === 'completed' && response.images.length > 0) {
            // 获取生成的图片URL
            const imageUrl = ImageGenerationService.getFullImageUrl(response.images[0].image_url);
            newImages.push(imageUrl);

            console.log(`✅ Image ${i + 1}/${count} generated successfully`);
          } else {
            throw new Error(response.message || '生成失败');
          }
        } catch (error) {
          console.error(`❌ Error generating image ${i + 1}/${count}:`, error);

          // 单张图片失败不影响其他图片继续生成
          if (error instanceof APIError) {
            console.error(`图片 ${i + 1} 生成失败: ${error.message}`);
          }
        }
      }

      // 所有图片生成完成后,统一更新显示（新生成的图片）
      if (newImages.length > 0) {
        setNewlyGeneratedImages(newImages);
      } else {
        // 如果一张都没生成成功,显示错误
        setErrorMessage('所有图片生成失败，请重试');
      }

    } catch (error) {
      console.error('❌ Generation error:', error);

      if (error instanceof APIError) {
        setErrorMessage(`生成失败: ${error.message}${error.detail ? ` (${error.detail})` : ''}`);
      } else if (error instanceof Error) {
        setErrorMessage(`生成失败: ${error.message}`);
      } else {
        setErrorMessage('发生未知错误，请重试');
      }
    } finally {
      setIsGenerating(false);
      setLoadingImages(new Array(count).fill(false));
    }
  };

  const handleImageUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const files = event.target.files;
    if (!files || files.length === 0) return;

    // 检查是否超过10张图片限制
    if (uploadedImages.length + files.length > 10) {
      setErrorMessage(`最多只能上传10张图片，当前已有${uploadedImages.length}张`);
      return;
    }

    const allowedTypes = ['image/jpeg', 'image/png', 'image/webp'];
    const maxSize = 10 * 1024 * 1024; // 10MB

    const newImages: string[] = [];
    const totalFiles = files.length;
    let processedCount = 0;

    // 辅助函数：检查是否所有文件都已处理完成
    const checkAndUpdateState = () => {
      processedCount++;
      if (processedCount === totalFiles && newImages.length > 0) {
        setUploadedImages(prev => [...prev, ...newImages]);
        setShowFeatureCards(false);
        console.log(`✅ 成功上传 ${newImages.length} 张图片`);
      }
    };

    // 处理每个文件
    Array.from(files).forEach((file) => {
      // 验证文件类型
      if (!allowedTypes.includes(file.type)) {
        setErrorMessage(`文件 "${file.name}" 格式不支持，只支持 JPG, PNG, WEBP 格式`);
        checkAndUpdateState();
        return;
      }

      // 验证文件大小 (10MB)
      if (file.size > maxSize) {
        setErrorMessage(`文件 "${file.name}" 大小超过 10MB 限制`);
        checkAndUpdateState();
        return;
      }

      // 读取文件并转换为 base64
      const reader = new FileReader();
      reader.onload = (e) => {
        const base64String = e.target?.result as string;
        newImages.push(base64String);
        checkAndUpdateState();
      };
      reader.onerror = () => {
        setErrorMessage(`文件 "${file.name}" 读取失败，请重试`);
        checkAndUpdateState();
      };
      reader.readAsDataURL(file);
    });

    // 清空 input 值，允许重复选择相同文件
    event.target.value = '';
  };

  const handleCardClick = (cardIndex: number) => {
    // 选择功能卡片的第一张图片作为上传的素材
    const selectedImage = featureCards[cardIndex].images[0];
    if (uploadedImages.length >= 10) {
      setErrorMessage('最多只能选择10张图片');
      return;
    }
    setUploadedImages([...uploadedImages, selectedImage]);
    setShowFeatureCards(false);
  };

  return (
    <div className="min-h-screen bg-[#0a0a0a] text-white flex">
      {/* Left Sidebar */}
      <aside className="w-20 bg-[#0f0f0f] border-r border-gray-800 flex flex-col items-center py-6 gap-8">
        {/* Logo */}
        <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-orange-500 to-red-500 flex items-center justify-center text-xl font-bold">
          3B
        </div>

        {/* Navigation Items */}
        <nav className="flex flex-col gap-6">
          <button className="flex flex-col items-center gap-1 text-orange-500 hover:text-orange-400 transition-colors group">
            <Search className="w-6 h-6" />
            <span className="text-xs">发现</span>
          </button>

          <button className="flex flex-col items-center gap-1 text-gray-500 hover:text-white transition-colors group">
            <Plus className="w-6 h-6" />
            <span className="text-xs">创建</span>
          </button>

          <button className="flex flex-col items-center gap-1 text-gray-500 hover:text-white transition-colors group">
            <Rocket className="w-6 h-6" />
            <span className="text-xs">发布</span>
          </button>

          <button className="flex flex-col items-center gap-1 text-gray-500 hover:text-white transition-colors group">
            <Target className="w-6 h-6" />
            <span className="text-xs">优化</span>
          </button>
        </nav>

        {/* Bottom Icons */}
        <div className="mt-auto flex flex-col gap-6">
          <button className="text-gray-500 hover:text-white transition-colors">
            <HelpCircle className="w-6 h-6" />
          </button>
          <button className="text-gray-500 hover:text-white transition-colors">
            <Settings className="w-6 h-6" />
          </button>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col">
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
        <main className="flex-1 flex">
          {/* Center Content */}
          <div className="flex-1 flex flex-col px-6 py-8 overflow-y-auto">
            {/* History Gallery - 素材库（生成中或有新生成图片时隐藏） */}
            {generatedImages.length > 0 && !isGenerating && newlyGeneratedImages.length === 0 && (
              <div className="w-full max-w-6xl mx-auto mb-8">
                <div className="bg-[#1a1a1a] border border-gray-800 rounded-xl p-6">
                  <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center gap-2">
                      <ImageIcon className="w-5 h-5 text-orange-500" />
                      <h2 className="text-lg font-semibold text-white">素材库</h2>
                      <span className="text-sm text-gray-500">({generatedImages.length})</span>
                    </div>
                    <div className="flex items-center gap-2">
                      {!galleryExpanded && generatedImages.length > 10 && (
                        <button
                          onClick={() => setGalleryExpanded(true)}
                          className="text-sm text-orange-500 hover:text-orange-400 transition-colors"
                        >
                          展开全部
                        </button>
                      )}
                      {galleryExpanded && (
                        <button
                          onClick={() => setGalleryExpanded(false)}
                          className="text-sm text-orange-500 hover:text-orange-400 transition-colors"
                        >
                          收起
                        </button>
                      )}
                    </div>
                  </div>

                  {/* Gallery Grid */}
                  <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-3">
                    {(galleryExpanded ? generatedImages : generatedImages.slice(0, 10)).map((img, index) => {
                      const isSelected = uploadedImages.includes(img);
                      return (
                      <div
                        key={index}
                        className={`aspect-square rounded-lg overflow-hidden border-2 transition-all cursor-pointer group relative ${
                          isSelected
                            ? 'border-orange-500 shadow-lg shadow-orange-500/20'
                            : 'border-gray-700 hover:border-gray-600'
                        }`}
                        onClick={() => {
                          if (isSelected) {
                            // 如果已选中，则移除
                            setUploadedImages(uploadedImages.filter(i => i !== img));
                            if (uploadedImages.length === 1) {
                              setShowFeatureCards(true);
                            }
                          } else {
                            // 如果未选中，则添加（检查是否超过10张）
                            if (uploadedImages.length >= 10) {
                              setErrorMessage('最多只能选择10张图片');
                            } else {
                              setUploadedImages([...uploadedImages, img]);
                              setShowFeatureCards(false);
                              setSelectedVariations(1);
                              setSelectedVariationLabel('同时生成 1 张图像');
                            }
                          }
                        }}
                      >
                        <ImageWithFallback
                          src={img}
                          alt={`素材 ${index + 1}`}
                          className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-300"
                        />
                        {/* Selected Badge */}
                        {isSelected && (
                          <div className="absolute top-2 right-2 bg-orange-500 text-white text-xs px-2 py-1 rounded-full flex items-center gap-1">
                            <svg className="w-3 h-3" fill="currentColor" viewBox="0 0 20 20">
                              <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                            </svg>
                            已选
                          </div>
                        )}
                        {/* Hover Overlay */}
                        <div className="absolute inset-0 bg-black/0 group-hover:bg-black/40 transition-colors flex items-center justify-center">
                          <span className="text-white text-sm opacity-0 group-hover:opacity-100 transition-opacity">
                            {isSelected ? '点击取消' : '点击选择'}
                          </span>
                        </div>
                      </div>
                      );
                    })}
                  </div>
                </div>
              </div>
            )}

            <div className="flex-1"></div>

            <div className="w-full max-w-3xl mx-auto space-y-6">
          {!isPanelExpanded ? (
            /* Collapsed State - Simple Input */
            <button
              onClick={() => setIsPanelExpanded(true)}
              className="w-full bg-[#1a1a1a] border border-gray-700 rounded-full px-5 py-3.5 flex items-center gap-3 hover:border-gray-600 transition-colors text-left"
            >
              <Sparkles className="w-4 h-4 text-gray-400 flex-shrink-0" />
              <span className="flex-1 text-sm text-gray-400">你想生成什么？</span>
              <div className="w-8 h-8 bg-gray-700 hover:bg-gray-600 rounded-full flex items-center justify-center transition-colors flex-shrink-0">
                <svg className="w-4 h-4 text-white" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M10.293 3.293a1 1 0 011.414 0l6 6a1 1 0 010 1.414l-6 6a1 1 0 01-1.414-1.414L14.586 11H3a1 1 0 110-2h11.586l-4.293-4.293a1 1 0 010-1.414z" clipRule="evenodd" />
                </svg>
              </div>
            </button>
          ) : (
            <>
              {/* Generating Placeholders - 生成中的占位符 */}
              {isGenerating && generatingCount > 0 && (
                <div className="space-y-4 animate-fadeIn">
                  <div className={`grid gap-4 ${generatingCount === 1 ? 'grid-cols-1 max-w-2xl mx-auto' : generatingCount === 2 ? 'grid-cols-2' : 'grid-cols-3'}`}>
                    {Array.from({ length: generatingCount }).map((_, index) => (
                      <div
                        key={index}
                        className="aspect-square rounded-lg overflow-hidden border border-gray-700 bg-[#1a1a1a] relative"
                      >
                        <div className="absolute inset-0 bg-gradient-to-br from-gray-800 via-gray-700 to-gray-800 animate-pulse"></div>
                        <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/5 to-transparent animate-shimmer"></div>
                        <div className="absolute inset-0 flex items-center justify-center">
                          <div className="w-8 h-8 border-3 border-gray-600 border-t-orange-500 rounded-full animate-spin"></div>
                        </div>
                      </div>
                    ))}
                  </div>
                  <div className="flex items-center justify-center gap-2 text-sm text-gray-400">
                    <div className="flex gap-1">
                      <span className="w-2 h-2 bg-orange-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></span>
                      <span className="w-2 h-2 bg-orange-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></span>
                      <span className="w-2 h-2 bg-orange-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></span>
                    </div>
                    <span>生成中...</span>
                  </div>
                </div>
              )}

              {/* Newly Generated Images - 新生成的图片 */}
              {!isGenerating && newlyGeneratedImages.length > 0 && (
                <div className="space-y-4 animate-fadeIn">
                  <div className="flex items-center justify-between">
                    <h3 className="text-lg font-semibold text-white flex items-center gap-2">
                      <Sparkles className="w-5 h-5 text-orange-500" />
                      生成结果
                      <span className="text-sm text-gray-400 font-normal">（点击选择继续编辑）</span>
                    </h3>
                    <button
                      onClick={() => setNewlyGeneratedImages([])}
                      className="text-sm text-gray-400 hover:text-white transition-colors"
                    >
                      清除
                    </button>
                  </div>
                  <div className={`grid gap-4 ${newlyGeneratedImages.length === 1 ? 'grid-cols-1 max-w-2xl mx-auto' : newlyGeneratedImages.length === 2 ? 'grid-cols-2' : 'grid-cols-3'}`}>
                    {newlyGeneratedImages.map((img, index) => {
                      const isSelected = uploadedImages.includes(img);
                      return (
                        <div
                          key={index}
                          className={`aspect-square rounded-lg overflow-hidden border-2 bg-[#1a1a1a] relative cursor-pointer group shadow-lg ${
                            isSelected
                              ? 'border-blue-500 shadow-blue-500/20'
                              : 'border-orange-500 shadow-orange-500/20'
                          }`}
                          onClick={() => {
                            if (isSelected) {
                              // 如果已选中，则移除
                              setUploadedImages(uploadedImages.filter(i => i !== img));
                            } else {
                              // 如果未选中，则添加（检查是否超过10张）
                              if (uploadedImages.length >= 10) {
                                setErrorMessage('最多只能选择10张图片');
                              } else {
                                setUploadedImages([...uploadedImages, img]);
                                setShowFeatureCards(false);
                              }
                            }
                          }}
                        >
                          <ImageWithFallback
                            src={img}
                            alt={`生成的图片 ${index + 1}`}
                            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                          />
                          <div className="absolute inset-0 bg-black/0 group-hover:bg-black/40 transition-colors flex items-center justify-center">
                            <span className="text-white text-sm opacity-0 group-hover:opacity-100 transition-opacity">
                              {isSelected ? '点击取消选择' : '点击选择编辑'}
                            </span>
                          </div>
                          {/* 新生成标签 */}
                          <div className="absolute top-2 left-2 bg-orange-500 text-white text-xs px-2 py-1 rounded-full">
                            新生成
                          </div>
                          {/* 已选中标签 */}
                          {isSelected && (
                            <div className="absolute top-2 right-2 bg-blue-500 text-white text-xs px-2 py-1 rounded-full flex items-center gap-1">
                              <svg className="w-3 h-3" fill="currentColor" viewBox="0 0 20 20">
                                <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                              </svg>
                              已选
                            </div>
                          )}
                          {/* 放大按钮 */}
                          <button
                            className="absolute bottom-2 right-2 bg-black/60 hover:bg-black/80 text-white p-2 rounded-full opacity-0 group-hover:opacity-100 transition-opacity"
                            onClick={(e) => {
                              e.stopPropagation();
                              setEnlargedImage(img);
                            }}
                          >
                            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0zM10 7v3m0 0v3m0-3h3m-3 0H7" />
                            </svg>
                          </button>
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}

              {/* Error Message Display */}
              {errorMessage && (
                <div className="bg-red-500/10 border border-red-500/50 rounded-lg p-4 mb-4 animate-fadeIn">
                  <div className="flex items-start gap-3">
                    <AlertCircle className="w-5 h-5 text-red-500 flex-shrink-0 mt-0.5" />
                    <div className="flex-1">
                      <h3 className="text-red-500 font-medium mb-1">生成失败</h3>
                      <p className="text-red-400 text-sm">{errorMessage}</p>
                    </div>
                    <button
                      onClick={() => setErrorMessage(null)}
                      className="text-red-500 hover:text-red-400 transition-colors"
                    >
                      <X className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              )}

              {/* Feature Cards */}
              {showFeatureCards && (
                <div className="grid grid-cols-4 gap-4 animate-fadeIn">
                  {featureCards.map((card, index) => (
                    <button
                      key={index}
                      onClick={() => handleCardClick(index)}
                      className="group relative bg-[#1a1a1a] border border-gray-800 rounded-xl p-3 hover:border-gray-600 transition-all"
                    >
                      <div className="grid grid-cols-2 gap-1.5 mb-3 h-24">
                        {card.images.map((img, imgIndex) => (
                          <div 
                            key={imgIndex} 
                            className={`rounded-lg overflow-hidden bg-gray-900 ${card.images.length === 1 ? 'col-span-2' : ''}`}
                          >
                            <ImageWithFallback
                              src={img}
                              alt={card.title}
                              className="w-full h-full object-cover"
                            />
                          </div>
                        ))}
                      </div>
                      <p className="text-sm text-center">{card.title}</p>
                    </button>
                  ))}
                </div>
              )}

              {/* AI Media Assistant Panel */}
              <div className="bg-[#1a1a1a] border border-gray-700 rounded-2xl p-6 animate-fadeIn">
                {/* Tabs */}
                <div className="flex items-center gap-6 mb-6 border-b border-gray-800 relative">
                  <button
                    onClick={() => setActiveTab('image')}
                    className={`flex items-center gap-2 pb-3 relative transition-colors ${
                      activeTab === 'image' 
                        ? 'text-white' 
                        : 'text-gray-500'
                    }`}
                  >
                    <ImageIcon className="w-4 h-4" />
                    图像
                    {activeTab === 'image' && (
                      <div className="absolute bottom-0 left-0 right-0 h-0.5 bg-orange-500"></div>
                    )}
                  </button>
                  <button
                    onClick={() => setActiveTab('video')}
                    className={`flex items-center gap-2 pb-3 relative transition-colors ${
                      activeTab === 'video' 
                        ? 'text-white' 
                        : 'text-gray-500'
                    }`}
                  >
                    <Video className="w-4 h-4" />
                    视频
                    {activeTab === 'video' && (
                      <div className="absolute bottom-0 left-0 right-0 h-0.5 bg-orange-500"></div>
                    )}
                  </button>
                  
                  {/* Model Selector with Dropdown */}
                  <div className="ml-auto pb-3 relative">
                    <button 
                      className="flex items-center gap-2 bg-[#2a2a2a] px-3 py-1.5 rounded-lg hover:bg-[#333] transition-colors"
                      onClick={() => {
                        setShowModelDropdown(!showModelDropdown);
                        setShowVariationsDropdown(false);
                      }}
                    >
                      <div className={`w-4 h-4 bg-gradient-to-r ${selectedModel.color} rounded`}></div>
                      <span className="text-sm">{selectedModel.name.slice(0, 10)}...</span>
                      <ChevronDown className="w-4 h-4" />
                    </button>
                    
                    {showModelDropdown && (
                      <div className="absolute right-0 top-full mt-2 w-80 bg-[#1a1a1a] border border-gray-700 rounded-xl shadow-2xl overflow-hidden z-50">
                        <div className="bg-[#2a2a2a] px-4 py-2 border-b border-gray-700">
                          <span className="text-xs text-gray-400">AI 模型</span>
                        </div>
                        {modelOptions.map((model, index) => (
                          <button
                            key={index}
                            onClick={() => {
                              setSelectedModel(model);
                              setShowModelDropdown(false);
                            }}
                            className="flex items-start gap-3 px-4 py-3 w-full hover:bg-[#2a2a2a] transition-colors text-left border-b border-gray-800 last:border-b-0"
                          >
                            <div className="flex items-center gap-2 mt-0.5">
                              <div className={`w-8 h-8 bg-gradient-to-r ${model.color} rounded flex items-center justify-center`}>
                                <span className="text-sm">{model.icon}</span>
                              </div>
                            </div>
                            <div className="flex-1">
                              <div className="flex items-center gap-2 mb-1">
                                <span className="text-sm">{model.name}</span>
                                <span className="text-xs">{model.icon}</span>
                              </div>
                              <p className="text-xs text-gray-400 leading-relaxed">{model.description}</p>
                            </div>
                          </button>
                        ))}
                      </div>
                    )}
                  </div>

                  {/* Close Button */}
                  <button
                    onClick={() => setIsPanelExpanded(false)}
                    className="ml-3 pb-3 text-gray-500 hover:text-white transition-colors"
                  >
                    <X className="w-5 h-5" />
                  </button>
                </div>

                {/* Instructions */}
                <p className="text-sm text-gray-400 mb-6">
                  从画布中选择素材或上传最多 10 张图片（可选）。调整顺序以设置主图像，并描述你希望 AI 生成的内容。
                </p>

                {/* Assets Section */}
                <div className="mb-6">
                  <h3 className="text-sm mb-3">素材 ({uploadedImages.length}/10)</h3>
                  <div className="flex items-center gap-3 flex-wrap">
                    {uploadedImages.map((image, index) => (
                      <div key={index} className="relative w-20 h-20 rounded-lg overflow-hidden border-2 border-blue-500 bg-[#2a2a2a] p-1">
                        <ImageWithFallback
                          src={image}
                          alt={`已上传素材 ${index + 1}`}
                          className="w-full h-full object-cover rounded"
                        />
                        {/* 主图标识 */}
                        {index === 0 && (
                          <div className="absolute top-1 left-1 bg-orange-500 text-white text-xs px-1.5 py-0.5 rounded">
                            主图
                          </div>
                        )}
                        {/* 删除按钮 */}
                        <button 
                          onClick={() => {
                            const newImages = uploadedImages.filter((_, i) => i !== index);
                            setUploadedImages(newImages);
                            if (newImages.length === 0) {
                              setShowFeatureCards(true);
                            }
                          }}
                          className="absolute -top-1 -right-1 bg-red-500 rounded-full p-1 hover:bg-red-600 transition-colors"
                        >
                          <X className="w-3 h-3 text-white" />
                        </button>
                      </div>
                    ))}
                    {/* 只在未满10张时显示上传按钮 */}
                    {uploadedImages.length < 10 && (
                      <label className="w-20 h-20 border-2 border-dashed border-gray-700 rounded-lg hover:border-gray-600 transition-colors flex flex-col items-center justify-center gap-1 cursor-pointer">
                        <Upload className="w-5 h-5 text-gray-600" />
                        <span className="text-xs text-gray-600">上传</span>
                        <input
                          type="file"
                          accept="image/jpeg,image/png,image/webp"
                          onChange={handleImageUpload}
                          className="hidden"
                          multiple
                        />
                      </label>
                    )}
                  </div>
                </div>

                {/* Resolution and Aspect Ratio Selectors */}
                <div className="mb-6 grid grid-cols-2 gap-4">
                  {/* Resolution Selector */}
                  <div className="relative">
                    <label className="text-xs text-gray-400 mb-2 block">分辨率</label>
                    <button
                      className="flex items-center gap-2 bg-[#2a2a2a] px-4 py-2.5 rounded-lg hover:bg-[#333] transition-colors w-full justify-between"
                      onClick={() => {
                        setShowResolutionDropdown(!showResolutionDropdown);
                        setShowAspectRatioDropdown(false);
                        setShowVariationsDropdown(false);
                        setShowModelDropdown(false);
                      }}
                    >
                      <span className="text-sm">{selectedResolution}</span>
                      <ChevronDown className="w-4 h-4" />
                    </button>
                    {showResolutionDropdown && (
                      <div className="absolute left-0 top-full mt-2 w-full bg-[#1a1a1a] border border-gray-700 rounded-lg shadow-2xl z-50">
                        {resolutionOptions.map((resolution, index) => (
                          <button
                            key={index}
                            onClick={() => {
                              setSelectedResolution(resolution);
                              setShowResolutionDropdown(false);
                            }}
                            className={`flex items-center px-4 py-2.5 w-full hover:bg-[#2a2a2a] transition-colors text-left border-b border-gray-800 last:border-b-0 first:rounded-t-lg last:rounded-b-lg ${
                              selectedResolution === resolution ? 'bg-[#2a2a2a]' : ''
                            }`}
                          >
                            <span className="text-sm">{resolution}</span>
                          </button>
                        ))}
                      </div>
                    )}
                  </div>

                  {/* Aspect Ratio Selector */}
                  <div className="relative">
                    <label className="text-xs text-gray-400 mb-2 block">宽高比</label>
                    <button
                      className="flex items-center gap-2 bg-[#2a2a2a] px-4 py-2.5 rounded-lg hover:bg-[#333] transition-colors w-full justify-between"
                      onClick={() => {
                        setShowAspectRatioDropdown(!showAspectRatioDropdown);
                        setShowResolutionDropdown(false);
                        setShowVariationsDropdown(false);
                        setShowModelDropdown(false);
                      }}
                    >
                      <span className="text-sm">{selectedAspectRatio}</span>
                      <ChevronDown className="w-4 h-4" />
                    </button>
                    {showAspectRatioDropdown && (
                      <div className="absolute left-0 top-full mt-2 w-full bg-[#1a1a1a] border border-gray-700 rounded-lg shadow-2xl z-50">
                        {aspectRatioOptions.map((ratio, index) => (
                          <button
                            key={index}
                            onClick={() => {
                              setSelectedAspectRatio(ratio);
                              setShowAspectRatioDropdown(false);
                            }}
                            className={`flex items-center px-4 py-2.5 w-full hover:bg-[#2a2a2a] transition-colors text-left border-b border-gray-800 last:border-b-0 first:rounded-t-lg last:rounded-b-lg ${
                              selectedAspectRatio === ratio ? 'bg-[#2a2a2a]' : ''
                            }`}
                          >
                            <span className="text-sm">{ratio}</span>
                          </button>
                        ))}
                      </div>
                    )}
                  </div>
                </div>

                {/* Variations Selector */}
                <div className="mb-6 relative">
                  <button 
                    className="flex items-center gap-2 bg-[#2a2a2a] px-4 py-2.5 rounded-lg hover:bg-[#333] transition-colors w-full justify-between" 
                    onClick={() => {
                      setShowVariationsDropdown(!showVariationsDropdown);
                      setShowModelDropdown(false);
                      setShowResolutionDropdown(false);
                      setShowAspectRatioDropdown(false);
                    }}
                  >
                    <div className="flex items-center gap-2">
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 11l5-5m0 0l5 5m-5-5v12" />
                      </svg>
                      <span className="text-sm">{selectedVariationLabel}</span>
                    </div>
                    <ChevronDown className="w-4 h-4" />
                  </button>
                  {showVariationsDropdown && (
                    <div className="absolute left-0 bottom-full mb-2 w-48 bg-[#1a1a1a] border border-gray-700 rounded-lg shadow-2xl z-50">
                      {variationOptions.map((option, index) => (
                        <button
                          key={index}
                          onClick={() => {
                            setSelectedVariations(option.value);
                            setSelectedVariationLabel(option.label);
                            setShowVariationsDropdown(false);
                          }}
                          className={`flex items-center px-4 py-2.5 w-full hover:bg-[#2a2a2a] transition-colors text-left border-b border-gray-800 last:border-b-0 first:rounded-t-lg last:rounded-b-lg ${
                            selectedVariations === option.value ? 'bg-[#2a2a2a]' : ''
                          }`}
                        >
                          <span className="text-sm">{option.label}</span>
                        </button>
                      ))}
                    </div>
                  )}
                </div>

                {/* Generate Input with Send Button */}
                <div className="relative bg-[#2a2a2a] rounded-full pr-2 pl-5 py-2.5 flex items-center gap-3">
                  <Sparkles className="w-4 h-4 text-gray-400 flex-shrink-0" />
                  <input
                    type="text"
                    value={promptText}
                    onChange={(e) => setPromptText(e.target.value)}
                    placeholder="生成新图像或变体"
                    className="flex-1 bg-transparent border-none outline-none text-sm text-white placeholder-gray-500"
                    onKeyDown={(e) => {
                      if (e.key === 'Enter' && !isGenerating) {
                        handleGenerate();
                      }
                    }}
                  />
                  <button
                    onClick={() => {
                      // Enhance prompt logic
                      setPromptText(promptText + ' with professional studio lighting, high quality, detailed textures');
                    }}
                    className="group relative flex-shrink-0"
                    title="优化提示词"
                  >
                    <Wand2 className="w-4 h-4 text-gray-400 hover:text-white transition-colors" />
                    <div className="absolute -top-8 left-1/2 -translate-x-1/2 bg-gray-800 text-white text-xs px-2 py-1 rounded whitespace-nowrap opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none">
                      优化提示词
                    </div>
                  </button>
                  <button
                    onClick={handleGenerate}
                    disabled={isGenerating}
                    className="w-9 h-9 bg-[#4a4a4a] hover:bg-[#5a5a5a] disabled:bg-gray-700 disabled:cursor-not-allowed rounded-full flex items-center justify-center transition-colors flex-shrink-0"
                  >
                    <ArrowRight className="w-4 h-4 text-white" />
                  </button>
                </div>
              </div>
            </>
          )}
            </div>

            {/* Enlarged Image Modal */}
            {enlargedImage && (
              <div
                className="fixed inset-0 bg-black bg-opacity-90 flex items-center justify-center z-50"
                onClick={() => setEnlargedImage(null)}
              >
                <div className="absolute top-6 right-6">
                  <button className="bg-white text-black px-4 py-2 rounded-lg hover:bg-gray-200 transition-colors text-sm">
                    Publish
                  </button>
                </div>

                <div
                  className="relative"
                  onClick={(e) => e.stopPropagation()}
                >
                  {/* Toolbar */}
                  <div className="absolute -top-16 left-1/2 -translate-x-1/2 flex items-center gap-2 bg-[#2a2a2a] rounded-full p-2 shadow-xl">
                    <button className="w-10 h-10 bg-orange-500 hover:bg-orange-600 rounded-full flex items-center justify-center transition-colors">
                      <svg className="w-5 h-5 text-white" fill="currentColor" viewBox="0 0 20 20">
                        <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                      </svg>
                    </button>
                    <button className="w-10 h-10 bg-[#3a3a3a] hover:bg-[#4a4a4a] rounded-full flex items-center justify-center transition-colors">
                      <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15.232 5.232l3.536 3.536m-2.036-5.036a2.5 2.5 0 113.536 3.536L6.5 21.036H3v-3.572L16.732 3.732z" />
                      </svg>
                    </button>
                    <button className="w-10 h-10 bg-[#3a3a3a] hover:bg-[#4a4a4a] rounded-full flex items-center justify-center transition-colors">
                      <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                      </svg>
                    </button>
                    <button className="w-10 h-10 bg-[#3a3a3a] hover:bg-[#4a4a4a] rounded-full flex items-center justify-center transition-colors">
                      <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                      </svg>
                    </button>
                    <button className="w-10 h-10 bg-[#3a3a3a] hover:bg-[#4a4a4a] rounded-full flex items-center justify-center transition-colors">
                      <svg className="w-5 h-5 text-white" fill="currentColor" viewBox="0 0 20 20">
                        <path d="M10 6a2 2 0 110-4 2 2 0 010 4zM10 12a2 2 0 110-4 2 2 0 010 4zM10 18a2 2 0 110-4 2 2 0 010 4z" />
                      </svg>
                    </button>
                  </div>

                  {/* Image with border and control points */}
                  <div className="relative border-4 border-blue-400 rounded-lg shadow-2xl">
                    <ImageWithFallback
                      src={enlargedImage}
                      alt="Enlarged Image"
                      className="w-auto max-w-3xl max-h-[70vh] object-contain rounded"
                    />

                    {/* Corner control points */}
                    <div className="absolute -top-2 -left-2 w-4 h-4 bg-blue-400 border-2 border-white rounded-full cursor-move"></div>
                    <div className="absolute -top-2 -right-2 w-4 h-4 bg-blue-400 border-2 border-white rounded-full cursor-move"></div>
                    <div className="absolute -bottom-2 -left-2 w-4 h-4 bg-blue-400 border-2 border-white rounded-full cursor-move"></div>
                    <div className="absolute -bottom-2 -right-2 w-4 h-4 bg-blue-400 border-2 border-white rounded-full cursor-move"></div>

                    {/* Title bar at bottom */}
                    <div className="absolute -bottom-12 left-0 right-0 bg-blue-500 bg-opacity-80 backdrop-blur-sm px-4 py-2 rounded-b-lg">
                      <p className="text-white text-sm truncate">生成的图像 - {new Date().toLocaleDateString()}</p>
                    </div>
                  </div>

                  {/* Close button - positioned top right of image */}
                  <button
                    onClick={() => setEnlargedImage(null)}
                    className="absolute -top-16 -right-3 bg-[#2a2a2a] text-white rounded-full p-2 hover:bg-[#3a3a3a] transition-colors"
                  >
                    <X className="w-5 h-5" />
                  </button>
                </div>
              </div>
            )}

          </div>

          {/* Right Sidebar */}
          <aside className="w-96 bg-[#0f0f0f] border-l border-gray-800 flex flex-col">
            {/* Header */}
            <div className="p-6 border-b border-gray-800">
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-orange-500 to-red-500 flex items-center justify-center text-sm font-bold">
                    ZC
                  </div>
                  <div>
                    <div className="text-sm font-medium">zhipeng chen's 项目</div>
                  </div>
                </div>
                <ChevronDown className="w-5 h-5 text-gray-500" />
              </div>
            </div>

            {/* Discover Section */}
            <div className="flex-1 overflow-y-auto p-6">
              <h3 className="text-lg font-semibold mb-4">发现</h3>

              <div className="space-y-3">
                <button className="w-full flex items-center gap-3 p-3 rounded-lg hover:bg-[#1a1a1a] transition-colors text-left">
                  <Users className="w-5 h-5 text-gray-400" />
                  <span className="text-sm">竞争情报</span>
                </button>

                <button 
                  className="w-full flex items-center gap-3 p-3 rounded-lg bg-[#1a1a1a] transition-colors text-left hover:bg-[#2a2a2a]"
                  onClick={() => {
                    // 清除新生成的图片，显示素材库
                    setNewlyGeneratedImages([]);
                  }}
                >
                  <ImageIcon className="w-5 h-5 text-orange-500" />
                  <span className="text-sm">素材库</span>
                  {generatedImages.length > 0 && (
                    <span className="text-xs text-gray-500">({generatedImages.length})</span>
                  )}
                </button>
              </div>

              {/* What's Discover Card */}
              <div className="mt-auto pt-8">
                <button className="w-full flex items-center gap-3 p-3 rounded-lg hover:bg-[#1a1a1a] transition-colors text-left mb-4">
                  <Users className="w-5 h-5 text-gray-400" />
                  <span className="text-sm">邀请加入项目</span>
                </button>

                <div className="bg-gradient-to-br from-indigo-900/40 to-purple-900/40 rounded-2xl p-5 border border-indigo-500/30">
                  <h4 className="text-base font-semibold mb-2">什么是发现？</h4>
                  <p className="text-sm text-gray-300 mb-4">
                    将数据过载转化为清晰的创意策略。
                  </p>
                  <div className="bg-white rounded-lg p-3 aspect-video flex items-center justify-center">
                    <div className="grid grid-cols-3 gap-2">
                      {[
                        'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=100',
                        'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=100',
                        'https://images.unsplash.com/photo-1572635196237-14b3f281503f?w=100',
                        'https://images.unsplash.com/photo-1560343090-f0409e92791a?w=100',
                        'https://images.unsplash.com/photo-1490481651871-ab68de25d43d?w=100',
                        'https://images.unsplash.com/photo-1441986300917-64674bd600d8?w=100'
                      ].map((img, i) => (
                        <div key={i} className="w-16 h-16 bg-gray-200 rounded-lg overflow-hidden">
                          <img src={img} alt={`示例 ${i + 1}`} className="w-full h-full object-cover" />
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </aside>
        </main>
      </div>
    </div>
  );
}