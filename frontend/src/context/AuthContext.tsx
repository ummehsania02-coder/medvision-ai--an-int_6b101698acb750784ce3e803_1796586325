import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import api from "../services/api";
import type { AuthResponse, User } from "../types";

interface AuthContextValue {
  user: User | null;
  isLoading: boolean;
  login: (response: AuthResponse) => void;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(() => {
    if (!localStorage.getItem("medvision_token")) return null;
    const saved = localStorage.getItem("medvision_user");
    try { return saved ? JSON.parse(saved) as User : null; } catch { return null; }
  });
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem("medvision_token");
    if (!token) { setIsLoading(false); return; }
    api.get<User>("/auth/me")
      .then(({ data }) => { setUser(data); localStorage.setItem("medvision_user", JSON.stringify(data)); })
      .catch(() => { localStorage.removeItem("medvision_token"); localStorage.removeItem("medvision_user"); setUser(null); })
      .finally(() => setIsLoading(false));
  }, []);

  const login = (response: AuthResponse) => {
    localStorage.setItem("medvision_token", response.access_token);
    localStorage.setItem("medvision_user", JSON.stringify(response.user));
    setUser(response.user);
  };

  const logout = async () => {
    try { await api.post("/auth/logout"); } catch { /* clear the local session even if the API is offline */ } finally {
      localStorage.removeItem("medvision_token");
      localStorage.removeItem("medvision_user");
      setUser(null);
    }
  };

  const value = useMemo(() => ({ user, isLoading, login, logout }), [user, isLoading]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used inside AuthProvider");
  return context;
}
