/**
 * AppShell — Shared navigation shell for all role dashboards
 *
 * Features:
 * - Dark charcoal sidebar with CAT-yellow active state
 * - Role-aware navigation items
 * - Centralized Notification Drawer with live WebSocket stream
 * - Responsive drawer
 */
import React, { useState, useEffect } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import {
  Box, Drawer, AppBar, Toolbar, Typography, IconButton,
  List, ListItemButton, ListItemIcon, ListItemText,
  Avatar, Tooltip, Badge, Divider, useMediaQuery, useTheme,
  Chip, Paper, Stack,
} from '@mui/material'
import MenuIcon from '@mui/icons-material/Menu'
import DashboardIcon from '@mui/icons-material/Dashboard'
import QrCodeScannerIcon from '@mui/icons-material/QrCodeScanner'
import BarChartIcon from '@mui/icons-material/BarChart'
import HandymanIcon from '@mui/icons-material/Handyman'
import NotificationsIcon from '@mui/icons-material/Notifications'
import LogoutIcon from '@mui/icons-material/Logout'
import CloseIcon from '@mui/icons-material/Close'
import { useAuthStore, useCurrentUser, useCurrentRole } from '@/store/authStore'

const DRAWER_WIDTH = 240

interface NotificationItem {
  id: string
  title: string
  message: string
  category: string
  severity: string
  is_read: boolean
  created_at: string
}

// ── Nav item definitions per role ─────────────────────────
const NAV_ITEMS = [
  {
    label: 'Dashboard',
    icon: <DashboardIcon />,
    roles: ['business_manager', 'dealer', 'analyst'],
    path: (role: string) =>
      role === 'business_manager'
        ? '/dashboard/business-manager'
        : role === 'dealer'
        ? '/dashboard/dealer'
        : '/dashboard/analyst',
  },
  {
    label: 'QR Scanner',
    icon: <QrCodeScannerIcon />,
    roles: ['field_operator'],
    path: () => '/dashboard/field-operator',
  },
  {
    label: 'Fleet Analytics',
    icon: <BarChartIcon />,
    roles: ['analyst', 'business_manager'],
    path: () => '/dashboard/analyst',
  },
  {
    label: 'Maintenance',
    icon: <HandymanIcon />,
    roles: ['dealer', 'business_manager', 'analyst'],
    path: () => '#',
  },
]

export interface AppShellProps {
  title?: string
  children: React.ReactNode
  alertCount?: number
}

export function AppShell({ title, children, alertCount = 0 }: AppShellProps) {
  const theme = useTheme()
  const isMobile = useMediaQuery(theme.breakpoints.down('md'))
  const navigate = useNavigate()
  const location = useLocation()
  const currentUser = useCurrentUser()
  const currentRole = useCurrentRole()
  const token = useAuthStore((s) => s.tokens?.accessToken)
  const logout = useAuthStore((s) => s.logout)

  const [drawerOpen, setDrawerOpen] = useState(false)
  const [notifDrawerOpen, setNotifDrawerOpen] = useState(false)
  const [notifications, setNotifications] = useState<NotificationItem[]>([])

  // Fetch notifications
  const fetchNotifications = async () => {
    if (!token) return
    try {
      const res = await fetch('/api/v1/notifications', {
        headers: { Authorization: `Bearer ${token}` },
      })
      if (res.ok) {
        const data = await res.json()
        setNotifications(data)
      }
    } catch (e) {
      // ignore
    }
  }

  useEffect(() => {
    fetchNotifications()
  }, [token])

  // Real-time WebSocket for live notifications
  useEffect(() => {
    if (!token) return
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const wsUrl = `${protocol}//${window.location.host}/ws/fleet`
    let ws: WebSocket | null = null

    try {
      ws = new WebSocket(wsUrl)
      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          if (data.event_type === 'NOTIFICATION') {
            setNotifications((prev) => [
              {
                id: data.id || String(Date.now()),
                title: data.title,
                message: data.message,
                category: data.category,
                severity: data.severity,
                is_read: false,
                created_at: data.timestamp || new Date().toISOString(),
              },
              ...prev,
            ])
          }
        } catch (e) {}
      }
    } catch (e) {}

    return () => {
      if (ws) ws.close()
    }
  }, [token])

  const unreadCount = notifications.filter((n) => !n.is_read).length + alertCount

  const handleMarkRead = async (id: string) => {
    try {
      await fetch(`/api/v1/notifications/${id}/read`, {
        method: 'PATCH',
        headers: { Authorization: `Bearer ${token}` },
      })
      setNotifications((prev) =>
        prev.map((n) => (n.id === id ? { ...n, is_read: true } : n))
      )
    } catch (e) {}
  }

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const drawerContent = (
    <Box
      sx={{
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        backgroundColor: '#1A1A1A',
        color: '#FFFFFF',
      }}
    >
      <Box sx={{ p: 2.5, display: 'flex', alignItems: 'center', gap: 1.5 }}>
        <Box
          sx={{
            width: 32,
            height: 32,
            borderRadius: 1,
            backgroundColor: '#FFCD11',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontWeight: 900,
            fontSize: '1rem',
            color: '#1A1A1A',
          }}
        >
          CAT
        </Box>
        <Typography
          variant="h6"
          sx={{
            fontFamily: '"Barlow Condensed", sans-serif',
            fontWeight: 800,
            fontSize: '1.2rem',
            color: '#FFFFFF',
            letterSpacing: '0.05em',
          }}
        >
          SRIP PLATFORM
        </Typography>
      </Box>

      <Divider sx={{ borderColor: 'rgba(255,255,255,0.08)' }} />

      <List sx={{ px: 1.5, py: 2, flex: 1 }}>
        {NAV_ITEMS
          .filter((item) => currentRole && item.roles.includes(currentRole))
          .map((item) => {
            const path = item.path(currentRole ?? '')
            const isActive = location.pathname === path
            return (
              <ListItemButton
                key={item.label}
                selected={isActive}
                onClick={() => {
                  navigate(path)
                  if (isMobile) setDrawerOpen(false)
                }}
                sx={{ mb: 0.5, borderRadius: 2 }}
              >
                <ListItemIcon sx={{ color: isActive ? '#FFCD11' : 'rgba(255,255,255,0.6)' }}>{item.icon}</ListItemIcon>
                <ListItemText
                  primary={item.label}
                  primaryTypographyProps={{ fontSize: '0.875rem', fontWeight: 500 }}
                />
              </ListItemButton>
            )
          })}
      </List>

      <Divider sx={{ borderColor: 'rgba(255,255,255,0.08)' }} />

      <Box sx={{ p: 1.5 }}>
        <Box
          sx={{
            display: 'flex',
            alignItems: 'center',
            gap: 1.5,
            px: 1,
            py: 1,
            borderRadius: 2,
            backgroundColor: 'rgba(255,255,255,0.05)',
            mt: 0.5,
          }}
        >
          <Avatar sx={{ width: 36, height: 36, backgroundColor: '#FFCD11', color: '#1A1A1A', fontWeight: 700 }}>
            {currentUser?.firstName?.[0] ?? 'U'}
          </Avatar>
          <Box sx={{ flex: 1, minWidth: 0 }}>
            <Typography variant="body2" noWrap sx={{ fontWeight: 600, color: '#FFFFFF' }}>
              {currentUser?.firstName} {currentUser?.lastName}
            </Typography>
            <Typography variant="caption" sx={{ color: '#FFCD11', display: 'block', textTransform: 'capitalize' }}>
              {currentRole?.replace('_', ' ')}
            </Typography>
          </Box>
          <IconButton size="small" onClick={handleLogout} sx={{ color: 'rgba(255,255,255,0.5)' }}>
            <LogoutIcon fontSize="small" />
          </IconButton>
        </Box>
      </Box>
    </Box>
  )

  return (
    <Box sx={{ display: 'flex', minHeight: '100vh' }}>
      <AppBar position="fixed" sx={{ display: { md: 'none' }, zIndex: theme.zIndex.drawer + 1 }}>
        <Toolbar>
          <IconButton color="inherit" onClick={() => setDrawerOpen(true)} edge="start" sx={{ mr: 1 }}>
            <MenuIcon />
          </IconButton>
          <Typography variant="h6" sx={{ fontFamily: '"Barlow Condensed", sans-serif', fontWeight: 800, color: '#FFCD11', flex: 1 }}>
            CAT SRIP
          </Typography>
          <IconButton color="inherit" onClick={() => setNotifDrawerOpen(true)}>
            <Badge badgeContent={unreadCount} color="error">
              <NotificationsIcon />
            </Badge>
          </IconButton>
        </Toolbar>
      </AppBar>

      <Drawer variant={isMobile ? 'temporary' : 'permanent'} open={isMobile ? drawerOpen : true} onClose={() => setDrawerOpen(false)} sx={{ width: DRAWER_WIDTH, flexShrink: 0, '& .MuiDrawer-paper': { width: DRAWER_WIDTH } }}>
        {drawerContent}
      </Drawer>

      <Box component="main" sx={{ flex: 1, ml: { md: `${DRAWER_WIDTH}px` }, mt: { xs: '56px', md: 0 }, minHeight: '100vh', backgroundColor: 'background.default' }}>
        {!isMobile && (
          <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', px: 3, py: 1.5, borderBottom: '1px solid', borderColor: 'divider', backgroundColor: 'background.paper' }}>
            <Typography variant="h5" component="h1" sx={{ fontWeight: 700 }}>
              {title ?? 'Dashboard'}
            </Typography>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.75 }}>
                <Box sx={{ width: 8, height: 8, borderRadius: '50%', backgroundColor: '#2E7D32' }} />
                <Typography variant="caption" color="text.secondary" fontWeight={700}>
                  LIVE WS
                </Typography>
              </Box>
              <Tooltip title="Notifications">
                <IconButton size="small" onClick={() => setNotifDrawerOpen(true)}>
                  <Badge badgeContent={unreadCount} color="error">
                    <NotificationsIcon fontSize="small" />
                  </Badge>
                </IconButton>
              </Tooltip>
            </Box>
          </Box>
        )}

        <Box sx={{ p: { xs: 2, md: 3 } }}>{children}</Box>
      </Box>

      {/* Notifications Drawer */}
      <Drawer anchor="right" open={notifDrawerOpen} onClose={() => setNotifDrawerOpen(false)}>
        <Box sx={{ width: { xs: 320, sm: 380 }, p: 2 }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
            <Typography variant="h6" sx={{ fontWeight: 700 }}>Notification Center</Typography>
            <IconButton size="small" onClick={() => setNotifDrawerOpen(false)}>
              <CloseIcon />
            </IconButton>
          </Box>
          <Divider sx={{ mb: 2 }} />

          {notifications.length === 0 ? (
            <Typography variant="body2" color="text.secondary" align="center" sx={{ py: 4 }}>
              No notifications.
            </Typography>
          ) : (
            <Stack spacing={1.5}>
              {notifications.map((n) => (
                <Paper
                  key={n.id}
                  variant="outlined"
                  onClick={() => handleMarkRead(n.id)}
                  sx={{
                    p: 1.5,
                    cursor: 'pointer',
                    backgroundColor: n.is_read ? '#FFFFFF' : '#FFFBEB',
                    borderLeft: `4px solid ${n.severity === 'CRITICAL' ? '#C62828' : n.severity === 'WARNING' ? '#F59E0B' : '#1976D2'}`,
                  }}
                >
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 0.5 }}>
                    <Typography variant="subtitle2" fontWeight={700}>{n.title}</Typography>
                    <Chip label={n.category} size="small" sx={{ fontSize: '0.6rem', height: 18 }} />
                  </Box>
                  <Typography variant="body2" color="text.secondary">{n.message}</Typography>
                  <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mt: 1, textAlign: 'right' }}>
                    {new Date(n.created_at).toLocaleTimeString()}
                  </Typography>
                </Paper>
              ))}
            </Stack>
          )}
        </Box>
      </Drawer>
    </Box>
  )
}
