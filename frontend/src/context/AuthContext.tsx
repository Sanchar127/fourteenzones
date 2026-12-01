"use client";

import { createContext, useContext, useState, useEffect, useCallback } from "react";
import { api } from "@/lib/api";
import Cookies from "js-cookie";
import type { User, UserLogin, UserCreate, Token, AuthContextType } from "@/types";

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [state, setState] = useState<AuthContextType>({
    user: null,
    token: null,
    isAuthenticated: false,
    isLoading: true,
    login: async () => { throw new Error("not initialized"); },
    register: async () => { throw new Error("not initialized"); },
    logout: () => {},
  });

  const login = useCallback(
    async (credentials: UserLogin) => {
      const res = await api.post<Token>("/auth/login", credentials);
      const token = res.data.access_token;
      Cookies.set("token", token);
      const profileRes = await api.get<User>("/auth/profile");
      setState((prev) => ({
        ...prev,
        user: profileRes.data,
        token,
        isAuthenticated: true,
        isLoading: false,
      }));
      return res.data;
    },
    []
  );

  const register = useCallback(
    async (userData: UserCreate) => {
      const res = await api.post<User>("/auth/register", userData);
      return res.data;
    },
    []
  );

  const logout = useCallback(() => {
    Cookies.remove("token");
    setState((prev) => ({
      ...prev,
      user: null,
      token: null,
      isAuthenticated: false,
      isLoading: false,
    }));
  }, []);

  // Load token from cookie on mount
  useEffect(() => {
    const token = Cookies.get("token");
    if (token) {
      setState((prev) => ({ ...prev, token, isAuthenticated: true }));
      api
        .get<User>("/auth/profile")
        .then((res) => {
          setState((prev) => ({ ...prev, user: res.data, isLoading: false }));
        })
        .catch(() => {
          Cookies.remove("token");
          setState((prev) => ({
            ...prev,
            user: null,
            token: null,
            isAuthenticated: false,
            isLoading: false,
          }));
        });
    } else {
      setState((prev) => ({ ...prev, isLoading: false }));
    }
  }, []);

  const value: AuthContextType = {
    ...state,
    login,
    register,
    logout,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
};
