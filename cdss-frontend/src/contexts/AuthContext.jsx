import { createContext, useContext, useEffect, useMemo, useState } from "react";

import { authApi } from "../api/endpoints";
import { tokenStorage } from "../api/client";

const USER_KEY = "cliniq_user";
const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const stored = localStorage.getItem(USER_KEY);
    return stored ? JSON.parse(stored) : null;
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!tokenStorage.getAccess()) {
      setUser(null);
      localStorage.removeItem(USER_KEY);
    }
  }, []);

  async function login(email, password) {
    setLoading(true);
    setError(null);
    try {
      const response = await authApi.login(email, password);
      const { access, refresh, user: loggedInUser } = response.data;
      tokenStorage.set(access, refresh);
      localStorage.setItem(USER_KEY, JSON.stringify(loggedInUser));
      setUser(loggedInUser);
      return loggedInUser;
    } catch (err) {
      setError("Invalid email or password.");
      throw err;
    } finally {
      setLoading(false);
    }
  }

  async function register(data) {
    setLoading(true);
    setError(null);
    try {
      const response = await authApi.registerPatient(data);
      const { access, refresh, user: registeredUser } = response.data;
      tokenStorage.set(access, refresh);
      localStorage.setItem(USER_KEY, JSON.stringify(registeredUser));
      setUser(registeredUser);
      return registeredUser;
    } catch (err) {
      setError(err.response?.data?.email?.[0] || "Could not create account. Check the form fields.");
      throw err;
    } finally {
      setLoading(false);
    }
  }

  function logout() {
    tokenStorage.clear();
    localStorage.removeItem(USER_KEY);
    setUser(null);
  }

  const value = useMemo(
    () => ({
      user,
      role: user?.role ?? null,
      isAuthenticated: Boolean(user),
      loading,
      error,
      login,
      register,
      logout,
    }),
    [user, loading, error]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within an AuthProvider");
  return ctx;
}
