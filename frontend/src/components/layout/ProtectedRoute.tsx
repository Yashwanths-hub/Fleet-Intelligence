/**
 * ProtectedRoute — RBAC-aware route guard
 * Redirects to /login if not authenticated.
 * Redirects to the correct dashboard if authenticated but wrong role.
 */
import { Navigate, useLocation } from 'react-router-dom'
import type { UserRole } from '@/store/authStore'
import { useIsAuthenticated, useCurrentRole } from '@/store/authStore'

const ROLE_HOME_ROUTES: Record<UserRole, string> = {
  business_manager: '/dashboard/business-manager',
  dealer:           '/dashboard/dealer',
  field_operator:   '/dashboard/field-operator',
  analyst:          '/dashboard/analyst',
  customer:         '/dashboard/customer',
}

interface ProtectedRouteProps {
  children: React.ReactNode
  allowedRoles: UserRole[]
}

export function ProtectedRoute({ children, allowedRoles }: ProtectedRouteProps) {
  const isAuthenticated = useIsAuthenticated()
  const currentRole = useCurrentRole()
  const location = useLocation()

  if (!isAuthenticated || !currentRole) {
    return <Navigate to="/login" state={{ from: location }} replace />
  }

  if (!allowedRoles.includes(currentRole)) {
    // Redirect to this user's correct dashboard rather than showing a 403
    const correctRoute = ROLE_HOME_ROUTES[currentRole] ?? '/login'
    return <Navigate to={correctRoute} replace />
  }

  return <>{children}</>
}
