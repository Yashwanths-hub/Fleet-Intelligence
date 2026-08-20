/**
 * LoginPage — CAT SRIP
 *
 * Design notes:
 * - Dark split layout: left panel = brand (charcoal + yellow), right = form
 * - Primary action (Sign In) visually dominant, one click to login
 * - Error state shows plain language, not raw error codes
 * - Keyboard-navigable, WCAG AA contrast throughout
 */
import { useState } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import {
  Box, Typography, TextField, Button, Alert,
  CircularProgress, InputAdornment, IconButton,
  Paper, Divider,
} from '@mui/material'
import VisibilityIcon from '@mui/icons-material/Visibility'
import VisibilityOffIcon from '@mui/icons-material/VisibilityOff'
import ConstructionIcon from '@mui/icons-material/Construction'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useAuthStore, type UserRole } from '@/store/authStore'

// ── Validation schema ──────────────────────────────────────
const loginSchema = z.object({
  email: z.string().email('Please enter a valid email address'),
  password: z.string().min(1, 'Password is required'),
})
type LoginFormData = z.infer<typeof loginSchema>

// ── Role → Dashboard route ─────────────────────────────────
const ROLE_ROUTES: Record<UserRole, string> = {
  business_manager: '/dashboard/business-manager',
  dealer:           '/dashboard/dealer',
  field_operator:   '/dashboard/field-operator',
  analyst:          '/dashboard/analyst',
  customer:         '/dashboard/customer',
}

export function LoginPage() {
  const navigate = useNavigate()
  const location = useLocation()
  const loginStore = useAuthStore((s) => s.login)

  const [showPassword, setShowPassword] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const [serverError, setServerError] = useState<string | null>(null)

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<LoginFormData>({
    resolver: zodResolver(loginSchema),
  })

  const apiFetch = async (path: string, init?: RequestInit): Promise<Response> => {
    // Always use relative URLs so the Vite dev proxy forwards to the backend.
    // Direct cross-origin requests to port 8000 would be blocked by CORS.
    let res: Response
    try {
      res = await fetch(path, init)
    } catch {
      throw new Error(
        'Cannot reach the backend server. Please make sure it is running on port 8000.'
      )
    }
    return res
  }

  const onSubmit = async (data: LoginFormData) => {
    setIsLoading(true)
    setServerError(null)
    try {
      const res = await apiFetch('/api/v1/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: data.email, password: data.password }),
      })

      const contentType = res.headers.get('content-type') || ''
      if (!contentType.includes('application/json')) {
        throw new Error(
          'Backend server is not reachable. Please start the backend on port 8000.'
        )
      }

      if (!res.ok) {
        const err = await res.json().catch(() => ({}))
        throw new Error(err?.detail ?? 'Login failed. Please try again.')
      }

      const tokenData = await res.json()

      // Fetch user profile
      const profileRes = await apiFetch('/api/v1/auth/me', {
        headers: { Authorization: `Bearer ${tokenData.access_token}` },
      })
      if (!profileRes.ok) {
        throw new Error('Failed to retrieve user profile.')
      }
      const profile = await profileRes.json()

      loginStore(
        {
          id: profile.id,
          email: profile.email,
          firstName: profile.first_name,
          lastName: profile.last_name,
          role: profile.role as UserRole,
          isActive: profile.is_active,
        },
        {
          accessToken: tokenData.access_token,
          refreshToken: tokenData.refresh_token,
        }
      )

      // Navigate to previous location or role-appropriate dashboard
      const from = (location.state as { from?: { pathname: string } })?.from?.pathname
      navigate(from ?? ROLE_ROUTES[profile.role as UserRole] ?? '/login', { replace: true })
    } catch (err: unknown) {
      setServerError(
        err instanceof Error
          ? err.message
          : 'An unexpected error occurred. Please try again.'
      )
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <Box
      sx={{
        display: 'flex',
        minHeight: '100vh',
        backgroundColor: '#1A1A1A',
      }}
    >
      {/* ── Left brand panel ───────────────────────────────── */}
      <Box
        sx={{
          display: { xs: 'none', md: 'flex' },
          flexDirection: 'column',
          justifyContent: 'center',
          alignItems: 'flex-start',
          flex: '0 0 45%',
          p: 8,
          background: 'linear-gradient(145deg, #1A1A1A 0%, #2D2D2D 100%)',
          position: 'relative',
          overflow: 'hidden',
          '&::after': {
            content: '""',
            position: 'absolute',
            top: -80,
            right: -80,
            width: 320,
            height: 320,
            borderRadius: '50%',
            background: 'radial-gradient(circle, rgba(255,205,17,0.08) 0%, transparent 70%)',
          },
        }}
      >
        {/* CAT Yellow accent bar */}
        <Box
          sx={{
            position: 'absolute',
            top: 0,
            left: 0,
            width: 4,
            height: '100%',
            backgroundColor: '#FFCD11',
          }}
        />

        <Box sx={{ position: 'relative', zIndex: 1, pl: 1 }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5, mb: 4 }}>
            <Box
              sx={{
                width: 48,
                height: 48,
                backgroundColor: '#FFCD11',
                borderRadius: 2,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <ConstructionIcon sx={{ color: '#1A1A1A', fontSize: 28 }} />
            </Box>
            <Typography
              variant="h4"
              sx={{
                color: '#FFCD11',
                fontFamily: '"Barlow Condensed", sans-serif',
                fontWeight: 800,
                letterSpacing: '0.08em',
                textTransform: 'uppercase',
              }}
            >
              CAT SRIP
            </Typography>
          </Box>

          <Typography
            variant="h2"
            sx={{ color: '#FFFFFF', mb: 1.5, maxWidth: 320 }}
          >
            Smart Rental Intelligence Platform
          </Typography>

          <Typography
            variant="body1"
            sx={{ color: 'rgba(255,255,255,0.55)', lineHeight: 1.7, maxWidth: 340 }}
          >
            Real-time fleet tracking, predictive maintenance, and demand
            forecasting — everything your team needs to maximise equipment
            uptime and reduce idle hours.
          </Typography>

          <Divider sx={{ borderColor: 'rgba(255,205,17,0.2)', my: 4, width: 60, borderWidth: 2 }} />

          {/* Stat teasers */}
          <Box sx={{ display: 'flex', gap: 5 }}>
            {[
              { value: '≥20%', label: 'Idle Hour Reduction' },
              { value: '≥75%', label: 'Forecast Accuracy' },
              { value: '<5s',  label: 'Telemetry Latency' },
            ].map((stat) => (
              <Box key={stat.label}>
                <Typography
                  sx={{
                    fontFamily: '"Barlow Condensed", sans-serif',
                    fontWeight: 800,
                    fontSize: '1.8rem',
                    color: '#FFCD11',
                    lineHeight: 1,
                  }}
                >
                  {stat.value}
                </Typography>
                <Typography variant="caption" sx={{ color: 'rgba(255,255,255,0.4)' }}>
                  {stat.label}
                </Typography>
              </Box>
            ))}
          </Box>
        </Box>
      </Box>

      {/* ── Right login form panel ─────────────────────────── */}
      <Box
        sx={{
          flex: 1,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          backgroundColor: '#F4F5F7',
          p: { xs: 3, md: 6 },
        }}
      >
        <Paper
          elevation={0}
          sx={{
            width: '100%',
            maxWidth: 420,
            p: { xs: 3, md: 4.5 },
            borderRadius: 3,
            border: '1px solid #E0E0E0',
          }}
        >
          {/* Mobile brand */}
          <Box sx={{ display: { xs: 'block', md: 'none' }, mb: 3 }}>
            <Typography
              variant="h4"
              sx={{
                color: '#1A1A1A',
                fontFamily: '"Barlow Condensed", sans-serif',
                fontWeight: 800,
                letterSpacing: '0.06em',
              }}
            >
              CAT SRIP
            </Typography>
          </Box>

          <Typography variant="h4" component="h1" sx={{ mb: 0.5 }}>
            Sign in
          </Typography>
          <Typography variant="body2" sx={{ mb: 3.5 }}>
            Enter your credentials to access the platform
          </Typography>

          {serverError && (
            <Alert severity="error" sx={{ mb: 2.5 }}>
              {serverError}
            </Alert>
          )}

          <Box component="form" onSubmit={handleSubmit(onSubmit)} noValidate>
            <TextField
              {...register('email')}
              id="login-email"
              label="Email address"
              type="email"
              fullWidth
              autoComplete="email"
              autoFocus
              error={!!errors.email}
              helperText={errors.email?.message}
              sx={{ mb: 2 }}
              inputProps={{ 'aria-label': 'Email address' }}
            />

            <TextField
              {...register('password')}
              id="login-password"
              label="Password"
              type={showPassword ? 'text' : 'password'}
              fullWidth
              autoComplete="current-password"
              error={!!errors.password}
              helperText={errors.password?.message}
              sx={{ mb: 3 }}
              InputProps={{
                endAdornment: (
                  <InputAdornment position="end">
                    <IconButton
                      aria-label={showPassword ? 'Hide password' : 'Show password'}
                      onClick={() => setShowPassword((p) => !p)}
                      edge="end"
                    >
                      {showPassword ? <VisibilityOffIcon /> : <VisibilityIcon />}
                    </IconButton>
                  </InputAdornment>
                ),
              }}
            />

            <Button
              id="login-submit"
              type="submit"
              variant="contained"
              fullWidth
              size="large"
              disabled={isLoading}
              sx={{ py: 1.75 }}
            >
              {isLoading ? (
                <CircularProgress size={22} thickness={4} sx={{ color: '#1A1A1A' }} />
              ) : (
                'Sign In'
              )}
            </Button>
          </Box>

          <Typography
            variant="caption"
            sx={{ display: 'block', textAlign: 'center', mt: 3, color: 'text.secondary' }}
          >
            CAT SRIP v0.1 — Internal Tool Only
          </Typography>
        </Paper>
      </Box>
    </Box>
  )
}
