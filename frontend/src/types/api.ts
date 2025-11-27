/**
 * API类型定义
 */

// 分辨率类型
export type ResolutionType = '1K' | '2K' | '4K';

// 宽高比类型
export type AspectRatioType = '1:1' | '16:9' | '9:16' | '4:3' | '3:4';

// AI模型类型
export type ModelType = 'Gemini 2.5 Flash' | 'Nano Banana Pro' | 'Flux Kontext';

// 生成状态
export type GenerationStatus = 'pending' | 'processing' | 'completed' | 'failed';

// 图片生成请求
export interface ImageGenerationRequest {
  prompt: string;
  resolution?: ResolutionType;
  aspect_ratio?: AspectRatioType;
  model?: ModelType;
  variations?: number;
  enable_search?: boolean;
  uploaded_image?: string | null;  // 已废弃，请使用 uploaded_images
  uploaded_images?: string[] | null;  // 多图片混合支持
}

// 广告生成请求
export interface AdvertisementRequest {
  product_name: string;
  product_description: string;
  style?: string;
  resolution?: ResolutionType;
  aspect_ratio?: AspectRatioType;
  model?: ModelType;
  variations?: number;
}

// 生成的图片信息
export interface GeneratedImage {
  image_url: string;
  filename: string;
  generation_time: number;
}

// 图片生成响应
export interface ImageGenerationResponse {
  status: GenerationStatus;
  message: string;
  images: GeneratedImage[];
  total_time: number;
  prompt: string;
}

// 错误响应
export interface ErrorResponse {
  status: string;
  message: string;
  detail?: string;
}

// 健康检查响应
export interface HealthCheckResponse {
  status: string;
  service: string;
  version: string;
}
