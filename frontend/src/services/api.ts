/**
 * API 服务封装
 */
import axios, { AxiosInstance } from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

class ApiService {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: `${API_URL}/api/v1`,
      timeout: 60000, // 60秒
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // 请求拦截器 - 添加 token
    this.client.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('access_token');
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    // 响应拦截器 - 处理错误
    this.client.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response?.status === 401) {
          // Token 过期，清除本地存储并跳转登录
          localStorage.removeItem('access_token');
          localStorage.removeItem('user');
          window.location.href = '/login';
        }
        return Promise.reject(error);
      }
    );
  }

  // ==================== 认证相关 ====================

  async register(email: string, password: string, fullName?: string) {
    const response = await this.client.post('/auth/register', {
      email,
      password,
      full_name: fullName,
    });
    return response.data;
  }

  async login(email: string, password: string) {
    const response = await this.client.post('/auth/login', {
      email,
      password,
    });
    return response.data;
  }

  async getCurrentUser() {
    const response = await this.client.get('/auth/me');
    return response.data;
  }

  // ==================== 上传相关 ====================

  async uploadImage(file: File, templateId: string, productType: string = 'clothing') {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('template_id', templateId);
    formData.append('product_type', productType);

    const response = await this.client.post('/upload/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  }

  // ==================== 任务相关 ====================

  async getTaskStatus(taskId: string) {
    const response = await this.client.get(`/tasks/${taskId}`);
    return response.data;
  }

  async getUserTasks(status?: string, page: number = 1, pageSize: number = 20) {
    const response = await this.client.get('/tasks/', {
      params: { status, page, page_size: pageSize },
    });
    return response.data;
  }

  async cancelTask(taskId: string) {
    const response = await this.client.delete(`/tasks/${taskId}`);
    return response.data;
  }

  // ==================== 视频相关 ====================

  async getVideo(videoId: string) {
    const response = await this.client.get(`/videos/${videoId}`);
    return response.data;
  }

  async getUserVideos(page: number = 1, pageSize: number = 20) {
    const response = await this.client.get('/videos/', {
      params: { page, page_size: pageSize },
    });
    return response.data;
  }

  async deleteVideo(videoId: string) {
    const response = await this.client.delete(`/videos/${videoId}`);
    return response.data;
  }

  async trackDownload(videoId: string) {
    const response = await this.client.post(`/videos/${videoId}/download`);
    return response.data;
  }

  // ==================== 模板相关 ====================

  async getTemplates() {
    const response = await this.client.get('/templates/');
    return response.data;
  }

  async getTemplate(templateId: string) {
    const response = await this.client.get(`/templates/${templateId}`);
    return response.data;
  }
}

export const api = new ApiService();

