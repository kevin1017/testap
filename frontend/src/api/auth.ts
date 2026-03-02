import client from './client';
import type { LoginRequest, LoginResponse, UserInfo } from '../types';

export const authApi = {
  login(data: LoginRequest): Promise<LoginResponse> {
    return client.post('/auth/login', data);
  },
  getProfile(): Promise<UserInfo> {
    return client.get('/auth/profile');
  },
};
