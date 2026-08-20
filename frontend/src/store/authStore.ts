/**
 * CAT SRIP — Global Auth Store (Zustand)
 *
 * Persists: user profile + tokens in localStorage
 * Exposes: login(), logout(), setUser() actions
 * Consumed by: ProtectedRoute, AppShell, API axios interceptor
 */

import { create } from 'zustand'
import { persist, createJSONStorage } from 'zustand/middleware'

// ── Types ──────────────────────────────────────────────────

export type UserRole =
  | 'business_manager'
  | 'dealer'
  | 'field_operator'
  | 'analyst'
  | 'customer'

export interface AuthUser {
  id: string
  email: string
  firstName: string
  lastName: string
  role: UserRole
  isActive: boolean
}

interface AuthTokens {
  accessToken: string
  refreshToken: string
}

interface AuthState {
  user: AuthUser | null
  tokens: AuthTokens | null
  isAuthenticated: boolean

  // Actions
  login: (user: AuthUser, tokens: AuthTokens) => void
  logout: () => void
  setUser: (user: AuthUser) => void
  updateTokens: (tokens: AuthTokens) => void
}

// ── Store ──────────────────────────────────────────────────

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      tokens: null,
      isAuthenticated: false,

      login: (user, tokens) =>
        set({
          user,
          tokens,
          isAuthenticated: true,
        }),

      logout: () =>
        set({
          user: null,
          tokens: null,
          isAuthenticated: false,
        }),

      setUser: (user) =>
        set((state) => ({
          ...state,
          user,
        })),

      updateTokens: (tokens) =>
        set((state) => ({
          ...state,
          tokens,
        })),
    }),
    {
      name: 'cat-srip-auth',          // localStorage key
      storage: createJSONStorage(() => localStorage),
      // Only persist non-sensitive state; never log raw tokens in dev console
      partialize: (state) => ({
        user: state.user,
        tokens: state.tokens,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
)

// ── Selectors (use these in components, not raw store) ─────

export const useCurrentUser = () => useAuthStore((s) => s.user)
export const useCurrentRole = () => useAuthStore((s) => s.user?.role ?? null)
export const useIsAuthenticated = () => useAuthStore((s) => s.isAuthenticated)
export const useAccessToken = () => useAuthStore((s) => s.tokens?.accessToken ?? null)

// ── Role guards (convenience booleans) ────────────────────

export const useIsBusinessManager = () =>
  useAuthStore((s) => s.user?.role === 'business_manager')
export const useIsDealer = () =>
  useAuthStore((s) => s.user?.role === 'dealer')
export const useIsFieldOperator = () =>
  useAuthStore((s) => s.user?.role === 'field_operator')
export const useIsAnalyst = () =>
  useAuthStore((s) => s.user?.role === 'analyst')
