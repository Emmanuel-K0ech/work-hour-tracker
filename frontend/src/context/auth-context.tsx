import {
  createContext,
  useContext,
  useState,
  useEffect,
  ReactNode,
} from "react";

import {
  getAccessKey,
  saveAccessKey,
  removeAccessKey,
  subscribeToSessionInvalidation,
} from "@/services/auth";

import { validateAccessKey } from "@/services/api";

type AuthContextType = {
  isAuthenticated: boolean;
  isLoading: boolean;
  signIn: (key: string) => Promise<boolean>;
  signOut: () => Promise<void>;
};

const AuthContext = createContext<AuthContextType | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const unsubscribe = subscribeToSessionInvalidation(() => {
      setIsAuthenticated(false);
    });

    const restoreSession = async () => {
      try {
        const key = await getAccessKey();

        if (key) {
          const valid = await validateAccessKey(key);

          if (valid) {
            setIsAuthenticated(true);
          } else {
            await removeAccessKey();
          }
        }
      } catch {
        setIsAuthenticated(false);
      } finally {
        setIsLoading(false);
      }
    };

    restoreSession();

    return unsubscribe;
  }, []);

  const signIn = async (key: string): Promise<boolean> => {
    const valid = await validateAccessKey(key);

    if (!valid) {
      return false;
    }

    await saveAccessKey(key);
    setIsAuthenticated(true);

    return true;
  };

  const signOut = async () => {
    await removeAccessKey();
    setIsAuthenticated(false);
  };

  return (
    <AuthContext.Provider
      value={{
        isAuthenticated,
        isLoading,
        signIn,
        signOut,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error("useAuth must be used within AuthProvider");
  }

  return context;
}
