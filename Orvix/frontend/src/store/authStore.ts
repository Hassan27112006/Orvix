import { create } from "zustand";
import { persist } from "zustand/middleware";
import { authService } from "@/services/auth.service";

export interface UserProfile {
  id: number;
  email: string;
  full_name: string | null;
  role: string;
  is_active: boolean;
}

interface AuthState {
  user: UserProfile | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  
  // Actions
  setUser: (user: UserProfile | null) => void;
  checkAuth: () => Promise<void>;
  logout: () => Promise<void>;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      isAuthenticated: false,
      isLoading: false,

      setUser: (user) => set({ user, isAuthenticated: !!user, isLoading: false }),
      
      checkAuth: async () => {
        set({ isLoading: true });
        try {
          const user = await authService.me();
          set({ user, isAuthenticated: true, isLoading: false });
        } catch {
          // Clear everything on auth failure
          if (typeof window !== "undefined") {
            localStorage.removeItem("access_token");
          }
          set({ user: null, isAuthenticated: false, isLoading: false });
        }
      },
      
      logout: async () => {
        // Clear the JWT from localStorage FIRST so API calls stop sending it
        if (typeof window !== "undefined") {
          localStorage.removeItem("access_token");
        }
        try {
          await authService.logout();
        } catch (error) {
          console.error("Logout server call failed", error);
        } finally {
          set({ user: null, isAuthenticated: false, isLoading: false });
        }
      }
    }),
    {
      name: "auth-storage",
      // Only persist user data, not loading state
      partialize: (state) => ({ user: state.user, isAuthenticated: state.isAuthenticated }),
    }
  )
);
