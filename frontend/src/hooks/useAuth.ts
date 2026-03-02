import { useAuthStore } from '../stores/authStore';

export function useAuth() {
  const { token, username, setAuth, logout, isAuthenticated } = useAuthStore();
  return { token, username, setAuth, logout, isAuthenticated: isAuthenticated() };
}
