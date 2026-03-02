import axios from 'axios';
import { message } from 'antd';
import { useAuthStore } from '../stores/authStore';

const client = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
});

client.interceptors.request.use((config) => {
  const token = useAuthStore.getState().token;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

client.interceptors.response.use(
  (response) => {
    const data = response.data;
    if (data.code !== undefined && data.code !== 0) {
      message.error(data.message || '请求失败');
      return Promise.reject(new Error(data.message));
    }
    return data.data !== undefined ? data.data : data;
  },
  (error) => {
    if (error.response?.status === 401) {
      useAuthStore.getState().logout();
      window.location.href = '/login';
      message.error('登录已过期，请重新登录');
    } else if (error.response?.data?.message) {
      message.error(error.response.data.message);
    } else if (!axios.isCancel(error)) {
      message.error('网络错误，请稍后重试');
    }
    return Promise.reject(error);
  }
);

export default client;
