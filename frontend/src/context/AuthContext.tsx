
"use client";

import {
  createContext,
  useContext,
  useEffect,
  useState,
  ReactNode,
} from "react";

import {
  login,
  googleLogin,
  logout,
  refreshAccessToken,
  getCurrentUser,
  User,
} from "@/lib/auth";

interface AuthContextType {
  user: User | null;
  accessToken: string | null;
  loading: boolean;
  loginWithEmail: (email: string, password: string) => Promise<void>;
  loginWithGoogle: (credential: string) => Promise<void>;
  logoutUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

let refreshPromise: ReturnType<typeof refreshAccessToken> | null = null;

function getSharedRefresh() {
  if (!refreshPromise) {
    refreshPromise = refreshAccessToken().finally(() => {
      refreshPromise = null;
    });
  }

  return refreshPromise;
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [accessToken, setAccessToken] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;

    async function restoreSession() {
      try {
        // Browser automatically sends the HttpOnly refresh cookie.
        const tokens = await getSharedRefresh();

        const currentUser = await getCurrentUser(
          tokens.access_token
        );

        if (active) {
          setAccessToken(tokens.access_token);
          setUser(currentUser);
        }
      } catch {
        if (active) {
          setAccessToken(null);
          setUser(null);
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    restoreSession();

    return () => {
      active = false;
    };
  }, []);

  async function loginWithEmail(email: string, password: string) {
    const tokens = await login(email, password);

    const currentUser = await getCurrentUser(tokens.access_token);

    setAccessToken(tokens.access_token);
    setUser(currentUser);
  }

  async function loginWithGoogle(credential: string) {
    const tokens = await googleLogin(credential);

    const currentUser = await getCurrentUser(tokens.access_token);

    setAccessToken(tokens.access_token);
    setUser(currentUser);
  }

  async function logoutUser() {
    try {
      await logout();
    } finally {
      setAccessToken(null);
      setUser(null);
    }
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        accessToken,
        loading,
        loginWithEmail,
        loginWithGoogle,
        logoutUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error("useAuth must be used inside AuthProvider");
  }

  return context;
}
