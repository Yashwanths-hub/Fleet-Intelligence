/**
 * CAT SRIP — Material UI Theme
 *
 * CAT Brand Language (color tokens only — no copyrighted assets):
 *   Primary:    #FFCD11  (CAT Safety Yellow) — actions, accents, active states
 *   Dark:       #1A1A1A  (Near-black charcoal) — nav, headers, primary text
 *   Canvas:     #F5F5F5  (Off-white) — dashboard background
 *   Surface:    #FFFFFF  (White) — cards, panels
 *
 * Typography:
 *   Headings:   Barlow Condensed 700 (industrial sans, loaded in index.html)
 *   Body/Data:  Inter (clean neutral sans)
 *
 * Status palette (layered on neutral base):
 *   Available / Healthy: #2E7D32 (green)
 *   Idle / Needs Attention: #FFCD11 (brand yellow, paired with icon)
 *   Critical / Overdue: #C62828 (deep red)
 *   Maintenance / Inactive: #455A64 (blue-gray)
 */

import { createTheme, alpha } from '@mui/material/styles'

// ── Brand Color Tokens ─────────────────────────────────────
const CAT_YELLOW = '#FFCD11'
const CAT_YELLOW_DARK = '#E6B800'
const CAT_YELLOW_LIGHT = '#FFE566'
const CAT_CHARCOAL = '#1A1A1A'
const CAT_CHARCOAL_LIGHT = '#2D2D2D'

const CANVAS_BG = '#F4F5F7'
const SURFACE_WHITE = '#FFFFFF'
const BORDER_COLOR = '#E0E0E0'
const TEXT_SECONDARY = '#6B7280'

// Status palette
const STATUS_AVAILABLE = '#2E7D32'
const STATUS_AVAILABLE_BG = '#E8F5E9'
const STATUS_CRITICAL = '#C62828'
const STATUS_CRITICAL_BG = '#FFEBEE'
const STATUS_MAINTENANCE = '#455A64'
const STATUS_MAINTENANCE_BG = '#ECEFF1'
const STATUS_IDLE = '#F59E0B'
const STATUS_IDLE_BG = '#FFFBEB'

// ── Theme ──────────────────────────────────────────────────
export const catTheme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: CAT_YELLOW,
      dark: CAT_YELLOW_DARK,
      light: CAT_YELLOW_LIGHT,
      contrastText: CAT_CHARCOAL, // Black text on yellow for WCAG AA
    },
    secondary: {
      main: CAT_CHARCOAL,
      dark: '#000000',
      light: CAT_CHARCOAL_LIGHT,
      contrastText: '#FFFFFF',
    },
    background: {
      default: CANVAS_BG,
      paper: SURFACE_WHITE,
    },
    text: {
      primary: CAT_CHARCOAL,
      secondary: TEXT_SECONDARY,
    },
    divider: BORDER_COLOR,
    // Status semantic colors
    success: {
      main: STATUS_AVAILABLE,
      light: STATUS_AVAILABLE_BG,
      contrastText: '#FFFFFF',
    },
    error: {
      main: STATUS_CRITICAL,
      light: STATUS_CRITICAL_BG,
      contrastText: '#FFFFFF',
    },
    warning: {
      main: STATUS_IDLE,
      light: STATUS_IDLE_BG,
      contrastText: CAT_CHARCOAL,
    },
    info: {
      main: STATUS_MAINTENANCE,
      light: STATUS_MAINTENANCE_BG,
      contrastText: '#FFFFFF',
    },
  },

  // ── Typography ─────────────────────────────────────────
  typography: {
    fontFamily: '"Inter", "Roboto", "Helvetica Neue", sans-serif',
    h1: {
      fontFamily: '"Barlow Condensed", "Inter", sans-serif',
      fontWeight: 800,
      fontSize: '2.5rem',
      lineHeight: 1.1,
      letterSpacing: '-0.01em',
      color: CAT_CHARCOAL,
    },
    h2: {
      fontFamily: '"Barlow Condensed", "Inter", sans-serif',
      fontWeight: 700,
      fontSize: '2rem',
      lineHeight: 1.15,
      letterSpacing: '-0.01em',
      color: CAT_CHARCOAL,
    },
    h3: {
      fontFamily: '"Barlow Condensed", "Inter", sans-serif',
      fontWeight: 700,
      fontSize: '1.6rem',
      lineHeight: 1.2,
      color: CAT_CHARCOAL,
    },
    h4: {
      fontFamily: '"Barlow Condensed", "Inter", sans-serif',
      fontWeight: 700,
      fontSize: '1.3rem',
      lineHeight: 1.25,
      color: CAT_CHARCOAL,
    },
    h5: {
      fontFamily: '"Barlow Condensed", "Inter", sans-serif',
      fontWeight: 600,
      fontSize: '1.1rem',
      lineHeight: 1.3,
    },
    h6: {
      fontFamily: '"Barlow Condensed", "Inter", sans-serif',
      fontWeight: 600,
      fontSize: '1rem',
      lineHeight: 1.35,
    },
    subtitle1: {
      fontWeight: 600,
      fontSize: '0.9rem',
      letterSpacing: '0.01em',
    },
    subtitle2: {
      fontWeight: 500,
      fontSize: '0.8rem',
      color: TEXT_SECONDARY,
    },
    body1: {
      fontSize: '0.9rem',
      lineHeight: 1.6,
    },
    body2: {
      fontSize: '0.8rem',
      lineHeight: 1.5,
      color: TEXT_SECONDARY,
    },
    caption: {
      fontSize: '0.72rem',
      letterSpacing: '0.03em',
      color: TEXT_SECONDARY,
    },
    overline: {
      fontWeight: 700,
      fontSize: '0.68rem',
      letterSpacing: '0.1em',
      textTransform: 'uppercase',
      color: TEXT_SECONDARY,
    },
    button: {
      fontWeight: 700,
      letterSpacing: '0.04em',
      textTransform: 'none', // Don't all-caps buttons — looks aggressive
    },
  },

  // ── Spacing & Shape ────────────────────────────────────
  spacing: 8,
  shape: {
    borderRadius: 8,
  },

  // ── Shadows (subtle, industrial feel) ─────────────────
  shadows: [
    'none',
    '0 1px 3px rgba(0,0,0,0.08), 0 1px 2px rgba(0,0,0,0.05)',
    '0 2px 6px rgba(0,0,0,0.10), 0 1px 3px rgba(0,0,0,0.06)',
    '0 4px 12px rgba(0,0,0,0.12), 0 2px 4px rgba(0,0,0,0.06)',
    '0 6px 16px rgba(0,0,0,0.12), 0 2px 6px rgba(0,0,0,0.08)',
    '0 8px 24px rgba(0,0,0,0.14), 0 3px 8px rgba(0,0,0,0.08)',
    '0 10px 28px rgba(0,0,0,0.14)',
    '0 12px 32px rgba(0,0,0,0.16)',
    '0 14px 36px rgba(0,0,0,0.16)',
    '0 16px 40px rgba(0,0,0,0.18)',
    '0 18px 44px rgba(0,0,0,0.18)',
    '0 20px 48px rgba(0,0,0,0.20)',
    '0 22px 52px rgba(0,0,0,0.20)',
    '0 24px 56px rgba(0,0,0,0.22)',
    '0 26px 60px rgba(0,0,0,0.22)',
    '0 28px 64px rgba(0,0,0,0.24)',
    '0 30px 68px rgba(0,0,0,0.24)',
    '0 32px 72px rgba(0,0,0,0.24)',
    '0 34px 76px rgba(0,0,0,0.26)',
    '0 36px 80px rgba(0,0,0,0.26)',
    '0 38px 84px rgba(0,0,0,0.26)',
    '0 40px 88px rgba(0,0,0,0.28)',
    '0 42px 92px rgba(0,0,0,0.28)',
    '0 44px 96px rgba(0,0,0,0.28)',
    '0 46px 100px rgba(0,0,0,0.30)',
  ],

  // ── Component Overrides ────────────────────────────────
  components: {
    // ── CssBaseline ───────────────────────────────────────
    MuiCssBaseline: {
      styleOverrides: {
        body: {
          backgroundColor: CANVAS_BG,
          scrollbarWidth: 'thin',
          '&::-webkit-scrollbar': { width: '6px', height: '6px' },
          '&::-webkit-scrollbar-track': { background: 'transparent' },
          '&::-webkit-scrollbar-thumb': {
            background: '#BDBDBD',
            borderRadius: '3px',
          },
        },
      },
    },

    // ── AppBar ─────────────────────────────────────────────
    MuiAppBar: {
      styleOverrides: {
        root: {
          backgroundColor: CAT_CHARCOAL,
          color: '#FFFFFF',
          boxShadow: '0 2px 8px rgba(0,0,0,0.3)',
        },
        colorPrimary: {
          backgroundColor: CAT_CHARCOAL,
        },
      },
    },

    // ── Drawer (sidebar nav) ───────────────────────────────
    MuiDrawer: {
      styleOverrides: {
        paper: {
          backgroundColor: CAT_CHARCOAL,
          color: '#FFFFFF',
          borderRight: 'none',
        },
      },
    },

    // ── Card ───────────────────────────────────────────────
    MuiCard: {
      defaultProps: {
        elevation: 0,
      },
      styleOverrides: {
        root: {
          border: `1px solid ${BORDER_COLOR}`,
          borderRadius: 12,
          transition: 'box-shadow 0.2s ease, transform 0.15s ease',
          '&:hover': {
            boxShadow: '0 4px 16px rgba(0,0,0,0.10)',
          },
        },
      },
    },

    MuiCardHeader: {
      styleOverrides: {
        title: {
          fontFamily: '"Barlow Condensed", "Inter", sans-serif',
          fontWeight: 700,
          fontSize: '1.1rem',
        },
      },
    },

    // ── Button ─────────────────────────────────────────────
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          fontWeight: 700,
          padding: '10px 20px',
          minHeight: 44,        // Field operator: 44px tap targets
          transition: 'all 0.15s ease',
        },
        containedPrimary: {
          backgroundColor: CAT_YELLOW,
          color: CAT_CHARCOAL,
          boxShadow: 'none',
          '&:hover': {
            backgroundColor: CAT_YELLOW_DARK,
            boxShadow: `0 4px 12px ${alpha(CAT_YELLOW, 0.4)}`,
            transform: 'translateY(-1px)',
          },
          '&:active': {
            transform: 'translateY(0)',
          },
        },
        containedSecondary: {
          backgroundColor: CAT_CHARCOAL,
          color: '#FFFFFF',
          '&:hover': {
            backgroundColor: CAT_CHARCOAL_LIGHT,
            transform: 'translateY(-1px)',
          },
        },
        outlinedPrimary: {
          borderColor: CAT_YELLOW,
          color: CAT_CHARCOAL,
          '&:hover': {
            backgroundColor: alpha(CAT_YELLOW, 0.08),
            borderColor: CAT_YELLOW_DARK,
          },
        },
        sizeLarge: {
          minHeight: 52,
          fontSize: '1rem',
          padding: '12px 28px',
        },
      },
    },

    // ── IconButton ─────────────────────────────────────────
    MuiIconButton: {
      styleOverrides: {
        root: {
          minWidth: 44,
          minHeight: 44,
        },
      },
    },

    // ── Chip (status badges) ───────────────────────────────
    MuiChip: {
      styleOverrides: {
        root: {
          fontWeight: 600,
          fontSize: '0.75rem',
          letterSpacing: '0.02em',
          borderRadius: 6,
          height: 26,
        },
      },
    },

    // ── TextField ──────────────────────────────────────────
    MuiTextField: {
      defaultProps: {
        variant: 'outlined',
        size: 'small',
      },
    },

    MuiOutlinedInput: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          backgroundColor: SURFACE_WHITE,
          '&:hover .MuiOutlinedInput-notchedOutline': {
            borderColor: CAT_YELLOW,
          },
          '&.Mui-focused .MuiOutlinedInput-notchedOutline': {
            borderColor: CAT_YELLOW,
            borderWidth: 2,
          },
        },
      },
    },

    // ── Table ──────────────────────────────────────────────
    MuiTableHead: {
      styleOverrides: {
        root: {
          '& .MuiTableCell-head': {
            backgroundColor: '#F9FAFB',
            color: TEXT_SECONDARY,
            fontWeight: 700,
            fontSize: '0.72rem',
            letterSpacing: '0.08em',
            textTransform: 'uppercase',
            borderBottom: `2px solid ${BORDER_COLOR}`,
          },
        },
      },
    },

    MuiTableRow: {
      styleOverrides: {
        root: {
          transition: 'background-color 0.15s ease',
          '&:hover': {
            backgroundColor: alpha(CAT_YELLOW, 0.04),
          },
        },
      },
    },

    // ── Alert ──────────────────────────────────────────────
    MuiAlert: {
      styleOverrides: {
        root: {
          borderRadius: 10,
          fontWeight: 500,
        },
        standardError: {
          backgroundColor: STATUS_CRITICAL_BG,
          color: STATUS_CRITICAL,
          border: `1px solid ${alpha(STATUS_CRITICAL, 0.3)}`,
        },
        standardWarning: {
          backgroundColor: STATUS_IDLE_BG,
          color: '#92400E',
        },
        standardSuccess: {
          backgroundColor: STATUS_AVAILABLE_BG,
          color: STATUS_AVAILABLE,
        },
      },
    },

    // ── LinearProgress ─────────────────────────────────────
    MuiLinearProgress: {
      styleOverrides: {
        root: {
          borderRadius: 4,
          height: 8,
          backgroundColor: alpha(CAT_YELLOW, 0.15),
        },
        barColorPrimary: {
          backgroundColor: CAT_YELLOW,
        },
      },
    },

    // ── Tooltip ────────────────────────────────────────────
    MuiTooltip: {
      styleOverrides: {
        tooltip: {
          backgroundColor: CAT_CHARCOAL,
          fontSize: '0.78rem',
          fontWeight: 500,
          borderRadius: 6,
          padding: '6px 12px',
        },
        arrow: {
          color: CAT_CHARCOAL,
        },
      },
    },

    // ── List (sidebar nav items) ───────────────────────────
    MuiListItemButton: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          margin: '2px 8px',
          padding: '10px 12px',
          color: 'rgba(255,255,255,0.75)',
          '&:hover': {
            backgroundColor: alpha('#FFFFFF', 0.08),
            color: '#FFFFFF',
          },
          '&.Mui-selected': {
            backgroundColor: alpha(CAT_YELLOW, 0.15),
            color: CAT_YELLOW,
            '& .MuiListItemIcon-root': {
              color: CAT_YELLOW,
            },
            '&:hover': {
              backgroundColor: alpha(CAT_YELLOW, 0.22),
            },
          },
        },
      },
    },

    MuiListItemIcon: {
      styleOverrides: {
        root: {
          color: 'rgba(255,255,255,0.55)',
          minWidth: 40,
        },
      },
    },

    // ── Badge ──────────────────────────────────────────────
    MuiBadge: {
      styleOverrides: {
        badge: {
          fontWeight: 700,
          fontSize: '0.65rem',
        },
        colorError: {
          backgroundColor: STATUS_CRITICAL,
        },
      },
    },

    // ── Paper ──────────────────────────────────────────────
    MuiPaper: {
      styleOverrides: {
        root: {
          backgroundImage: 'none',
        },
      },
    },
  },
})

// ── Shared Status Chip Helpers ─────────────────────────────
// Import these in any dashboard for consistent status display.
// Usage: <Chip {...equipmentStatusChipProps('active')} />
export type EquipmentStatusKey =
  | 'available' | 'reserved' | 'rented'
  | 'active' | 'idle' | 'needs_inspection' | 'maintenance'

export const EQUIPMENT_STATUS_CONFIG: Record<
  EquipmentStatusKey,
  { label: string; color: 'success' | 'warning' | 'error' | 'info' | 'default'; icon: string }
> = {
  available:        { label: 'Available',         color: 'success', icon: '✓' },
  reserved:         { label: 'Reserved',           color: 'default', icon: '⏱' },
  rented:           { label: 'Rented',             color: 'info',    icon: '📋' },
  active:           { label: 'Active',             color: 'success', icon: '▶' },
  idle:             { label: 'Idle',               color: 'warning', icon: '⏸' },
  needs_inspection: { label: 'Needs Inspection',   color: 'warning', icon: '⚠' },
  maintenance:      { label: 'Maintenance',        color: 'info',    icon: '🔧' },
}

export default catTheme
