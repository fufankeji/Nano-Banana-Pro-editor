/**
 * API配置
 */

// API基础URL配置
export const API_CONFIG = {
  BASE_URL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  API_V1: '/api/v1',
  TIMEOUT: 120000, // 120秒超时
} as const;

// API端点
export const API_ENDPOINTS = {
  // 健康检查
  health: `${API_CONFIG.BASE_URL}/health`,
  apiHealth: `${API_CONFIG.BASE_URL}${API_CONFIG.API_V1}/generation/health`,

  // 图片生成
  generateImage: `${API_CONFIG.BASE_URL}${API_CONFIG.API_V1}/generation/generate`,

  // 广告生成
  generateAdvertisement: `${API_CONFIG.BASE_URL}${API_CONFIG.API_V1}/generation/generate-advertisement`,

  // 历史图片
  getHistory: `${API_CONFIG.BASE_URL}${API_CONFIG.API_V1}/generation/history`,
} as const;

// 静态文件URL
export const STATIC_URL = `${API_CONFIG.BASE_URL}/static`;
export const GENERATED_IMAGES_URL = `${STATIC_URL}/generated_images`;
