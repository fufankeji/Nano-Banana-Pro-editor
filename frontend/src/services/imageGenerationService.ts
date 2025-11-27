/**
 * 图片生成服务
 * 封装与后端API的交互
 */

import { API_ENDPOINTS, API_CONFIG } from '../config/api';
import type {
  ImageGenerationRequest,
  ImageGenerationResponse,
  AdvertisementRequest,
  HealthCheckResponse,
  ErrorResponse,
} from '../types/api';

/**
 * API错误类
 */
export class APIError extends Error {
  constructor(
    message: string,
    public status: number,
    public detail?: string
  ) {
    super(message);
    this.name = 'APIError';
  }
}

/**
 * 图片生成服务类
 */
export class ImageGenerationService {
  /**
   * 通用fetch封装
   */
  private static async fetchAPI<T>(
    url: string,
    options: RequestInit = {}
  ): Promise<T> {
    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), API_CONFIG.TIMEOUT);

      const response = await fetch(url, {
        ...options,
        signal: controller.signal,
        headers: {
          'Content-Type': 'application/json',
          ...options.headers,
        },
      });

      clearTimeout(timeoutId);

      if (!response.ok) {
        const error: ErrorResponse = await response.json().catch(() => ({
          status: 'error',
          message: 'Unknown error occurred',
        }));

        throw new APIError(
          error.message || `HTTP ${response.status}: ${response.statusText}`,
          response.status,
          error.detail
        );
      }

      return response.json();
    } catch (error) {
      if (error instanceof APIError) {
        throw error;
      }

      if (error instanceof Error) {
        if (error.name === 'AbortError') {
          throw new APIError('Request timeout', 408, 'The request took too long to complete');
        }
        throw new APIError(error.message, 0, error.toString());
      }

      throw new APIError('Unknown error occurred', 0);
    }
  }

  /**
   * 健康检查
   */
  static async healthCheck(): Promise<HealthCheckResponse> {
    console.log('🏥 Checking API health...');
    return this.fetchAPI<HealthCheckResponse>(API_ENDPOINTS.apiHealth);
  }

  /**
   * 生成AI图片
   */
  static async generateImage(
    request: ImageGenerationRequest
  ): Promise<ImageGenerationResponse> {
    console.log('🎨 Generating images with request:', request);

    const requestBody: any = {
      prompt: request.prompt,
      resolution: request.resolution || '2K',
      aspect_ratio: request.aspect_ratio || '1:1',
      variations: request.variations || 1,
      enable_search: request.enable_search || false,
      // 优先使用 uploaded_images（多图片），兼容旧的 uploaded_image（单图片）
      uploaded_images: request.uploaded_images || (request.uploaded_image ? [request.uploaded_image] : null),
    };

    // 只在明确提供时才添加model参数,让后端使用默认模型
    if (request.model) {
      requestBody.model = request.model;
    }

    const response = await this.fetchAPI<ImageGenerationResponse>(
      API_ENDPOINTS.generateImage,
      {
        method: 'POST',
        body: JSON.stringify(requestBody),
      }
    );

    console.log('✅ Generation response:', response);
    return response;
  }

  /**
   * 生成广告图片
   */
  static async generateAdvertisement(
    request: AdvertisementRequest
  ): Promise<ImageGenerationResponse> {
    console.log('🎯 Generating advertisement with request:', request);

    const requestBody: any = {
      product_name: request.product_name,
      product_description: request.product_description,
      style: request.style || 'modern and professional',
      resolution: request.resolution || '2K',
      aspect_ratio: request.aspect_ratio || '1:1',
      variations: request.variations || 1,
    };

    // 只在明确提供时才添加model参数,让后端使用默认模型
    if (request.model) {
      requestBody.model = request.model;
    }

    const response = await this.fetchAPI<ImageGenerationResponse>(
      API_ENDPOINTS.generateAdvertisement,
      {
        method: 'POST',
        body: JSON.stringify(requestBody),
      }
    );

    console.log('✅ Advertisement response:', response);
    return response;
  }

  /**
   * 获取历史生成的图片
   */
  static async getHistoryImages(): Promise<string[]> {
    console.log('📚 Fetching history images...');
    return this.fetchAPI<string[]>(API_ENDPOINTS.getHistory);
  }

  /**
   * 构建完整图片URL
   */
  static getFullImageUrl(imageUrl: string): string {
    // 如果已经是完整URL,直接返回
    if (imageUrl.startsWith('http://') || imageUrl.startsWith('https://')) {
      return imageUrl;
    }
    // 否则拼接BASE_URL
    return `${API_CONFIG.BASE_URL}${imageUrl}`;
  }
}

// 导出实例方法(可选)
export default ImageGenerationService;
