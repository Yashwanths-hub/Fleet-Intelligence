/**
 * Field Operator Dashboard — Phase 0 Placeholder
 *
 * UX spec requirements:
 * - MOBILE-FIRST: large tap targets (44px+), minimal text entry
 * - QR Scanner is the FIRST thing visible — that's the operator's entire job
 * - Clear success/failure states after scan (big, readable in sunlight)
 * - High contrast, no small text in primary actions
 */
import { useState } from 'react'
import {
  Box, Typography, Button, Card, CardContent,
  Chip, Divider, TextField, Dialog, DialogTitle, DialogContent, DialogActions,
  FormControl, InputLabel, Select, MenuItem,
} from '@mui/material'
import QrCodeScannerIcon from '@mui/icons-material/QrCodeScanner'
import CheckCircleIcon from '@mui/icons-material/CheckCircle'
import ErrorIcon from '@mui/icons-material/Error'
import DirectionsCarIcon from '@mui/icons-material/DirectionsCar'
import ReportProblemIcon from '@mui/icons-material/ReportProblem'
import CloudUploadIcon from '@mui/icons-material/CloudUpload'
import { useAuthStore } from '@/store/authStore'

type ScanState = 'idle' | 'success' | 'error'

export function FieldOperatorDashboard() {
  const token = useAuthStore((s) => s.tokens?.accessToken)
  const [scanState, setScanState] = useState<ScanState>('idle')
  const [lastScanned, setLastScanned] = useState<string | null>(null)
  const [serialInput, setSerialInput] = useState('CAT-320-EX-00101')
  const [errorMessage, setErrorMessage] = useState<string | null>(null)

  // Damage Report Dialog state
  const [damageDialogOpen, setDamageDialogOpen] = useState(false)
  const [damageSeverity, setDamageSeverity] = useState('MEDIUM')
  const [damageDesc, setDamageDesc] = useState('')
  const [damagePhoto, setDamagePhoto] = useState<File | null>(null)
  const [submittingDamage, setSubmittingDamage] = useState(false)

  const handleScanSubmit = async (scanType: 'CHECK_IN' | 'CHECK_OUT') => {
    setErrorMessage(null)
    try {
      const res = await fetch('/api/v1/qr/scan', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          equipment_serial: serialInput,
          scan_type: scanType,
          latitude: 19.0760,
          longitude: 72.8777,
          notes: `Scan recorded via Operator Console`,
        }),
      })

      if (!res.ok) {
        const err = await res.json()
        throw new Error(err.detail || 'QR Scan Failed')
      }

      setScanState('success')
      setLastScanned(`${serialInput} (${scanType})`)
      setTimeout(() => setScanState('idle'), 4000)
    } catch (err) {
      setScanState('error')
      setErrorMessage(err instanceof Error ? err.message : 'QR Scan Failed')
      setTimeout(() => setScanState('idle'), 4000)
    }
  }

  const handleDamageSubmit = async () => {
    if (!damageDesc.trim()) return
    setSubmittingDamage(true)
    try {
      // Fetch equipment ID from serial first or pass serial
      const eqRes = await fetch('/api/v1/equipment', {
        headers: { Authorization: `Bearer ${token}` },
      })
      const eqList = await eqRes.json()
      const matched = eqList.find((e: any) => e.cat_serial_number === serialInput) || eqList[0]

      if (!matched) throw new Error('Machine not found')

      const formData = new FormData()
      formData.append('equipment_id', matched.id)
      formData.append('severity', damageSeverity)
      formData.append('description', damageDesc)
      if (damagePhoto) {
        formData.append('file', damagePhoto)
      }

      const res = await fetch('/api/v1/damage-reports', {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },
        body: formData,
      })

      if (!res.ok) throw new Error('Failed to submit damage report')

      setDamageDialogOpen(false)
      setDamageDesc('')
      setDamagePhoto(null)
      setScanState('success')
      setLastScanned(`Damage Reported for ${matched.cat_serial_number}`)
      setTimeout(() => setScanState('idle'), 4000)
    } catch (e) {
      setScanState('error')
      setErrorMessage(e instanceof Error ? e.message : 'Damage submission failed')
    } finally {
      setSubmittingDamage(false)
    }
  }

  return (
    <Box
      sx={{
        minHeight: '100vh',
        backgroundColor: '#1A1A1A',
        display: 'flex',
        flexDirection: 'column',
      }}
    >
      {/* ── Header bar ───────────────────────────────────────── */}
      <Box
        sx={{
          px: 2.5, pt: 3, pb: 2,
          display: 'flex', justifyContent: 'space-between', alignItems: 'center',
        }}
      >
        <Typography
          sx={{
            fontFamily: '"Barlow Condensed", sans-serif',
            fontWeight: 800,
            fontSize: '1.4rem',
            color: '#FFCD11',
            letterSpacing: '0.06em',
            textTransform: 'uppercase',
          }}
        >
          CAT SRIP
        </Typography>
        <Chip
          label="Field Operator"
          size="small"
          sx={{
            backgroundColor: 'rgba(255,205,17,0.12)',
            border: '1px solid rgba(255,205,17,0.3)',
            color: '#FFCD11',
            fontWeight: 600,
            fontSize: '0.7rem',
          }}
        />
      </Box>

      {/* ── Scan result feedback (sunlight-readable) ──────────── */}
      {scanState === 'success' && (
        <Box
          sx={{
            mx: 2, mb: 2, p: 2.5,
            backgroundColor: '#2E7D32',
            borderRadius: 3,
            display: 'flex', alignItems: 'center', gap: 2,
          }}
        >
          <CheckCircleIcon sx={{ fontSize: 40, color: '#FFFFFF' }} />
          <Box>
            <Typography sx={{ color: '#FFFFFF', fontWeight: 700, fontSize: '1.1rem' }}>
              Check-in Successful
            </Typography>
            <Typography sx={{ color: 'rgba(255,255,255,0.8)', fontSize: '0.85rem' }}>
              {lastScanned} — recorded at {new Date().toLocaleTimeString()}
            </Typography>
          </Box>
        </Box>
      )}
      {scanState === 'error' && (
        <Box
          sx={{
            mx: 2, mb: 2, p: 2.5,
            backgroundColor: '#C62828',
            borderRadius: 3,
            display: 'flex', alignItems: 'center', gap: 2,
          }}
        >
          <ErrorIcon sx={{ fontSize: 40, color: '#FFFFFF' }} />
          <Box>
            <Typography sx={{ color: '#FFFFFF', fontWeight: 700, fontSize: '1.1rem' }}>
              QR Code Not Recognised
            </Typography>
            <Typography sx={{ color: 'rgba(255,255,255,0.8)', fontSize: '0.85rem' }}>
              {errorMessage || 'This machine is not in your assigned fleet. Contact your dealer.'}
            </Typography>
          </Box>
        </Box>
      )}

      {/* ── QR Scanner area (PRIMARY action, top of screen) ───── */}
      <Box sx={{ px: 2, pb: 2 }}>
        <Card
          sx={{
            backgroundColor: '#2D2D2D',
            border: '1px solid rgba(255,255,255,0.1)',
            borderRadius: 3,
          }}
        >
          <CardContent sx={{ p: 3 }}>
            <Typography
              variant="h5"
              sx={{
                color: '#FFFFFF',
                fontFamily: '"Barlow Condensed", sans-serif',
                fontWeight: 700,
                mb: 0.5,
              }}
            >
              Scan Machine QR Code
            </Typography>
            <Typography variant="body2" sx={{ color: 'rgba(255,255,255,0.55)', mb: 3 }}>
              Point camera at the QR code on the machine to check in or out
            </Typography>

            {/* QR scanner viewport placeholder — html5-qrcode integrated in Phase 1 */}
            <Box
              sx={{
                height: 220,
                backgroundColor: '#1A1A1A',
                borderRadius: 2,
                border: '2px dashed rgba(255,205,17,0.4)',
                display: 'flex', flexDirection: 'column',
                alignItems: 'center', justifyContent: 'center',
                gap: 1.5, mb: 3,
                position: 'relative',
                overflow: 'hidden',
              }}
            >
              {/* Corner brackets for scanner framing */}
              {[
                { top: 12, left: 12 }, { top: 12, right: 12 },
                { bottom: 12, left: 12 }, { bottom: 12, right: 12 },
              ].map((pos, i) => (
                <Box
                  key={i}
                  sx={{
                    position: 'absolute', ...pos,
                    width: 28, height: 28,
                    borderTop: i < 2 ? '3px solid #FFCD11' : 'none',
                    borderBottom: i >= 2 ? '3px solid #FFCD11' : 'none',
                    borderLeft: i % 2 === 0 ? '3px solid #FFCD11' : 'none',
                    borderRight: i % 2 === 1 ? '3px solid #FFCD11' : 'none',
                    borderRadius: i === 0 ? '4px 0 0 0' : i === 1 ? '0 4px 0 0' : i === 2 ? '0 0 0 4px' : '0 0 4px 0',
                  }}
                />
              ))}
              <QrCodeScannerIcon sx={{ fontSize: 52, color: 'rgba(255,205,17,0.4)' }} />
              <Typography variant="body2" sx={{ color: 'rgba(255,255,255,0.4)' }}>
                Camera activates in Phase 1
              </Typography>
              <Chip
                label="html5-qrcode"
                size="small"
                sx={{ color: '#FFCD11', borderColor: 'rgba(255,205,17,0.3)', fontSize: '0.65rem' }}
                variant="outlined"
              />
            </Box>

            <TextField
              fullWidth
              size="small"
              label="Equipment Serial Number"
              placeholder="e.g. CAT-320-EX-00101"
              value={serialInput}
              onChange={(e) => setSerialInput(e.target.value)}
              sx={{
                mb: 2,
                '& .MuiInputBase-input': { color: '#FFFFFF' },
                '& .MuiInputLabel-root': { color: 'rgba(255,255,255,0.7)' },
                '& .MuiOutlinedInput-notchedOutline': { borderColor: 'rgba(255,255,255,0.3)' },
              }}
            />

            {/* Primary actions — large tap targets */}
            <Box sx={{ display: 'flex', gap: 1.5 }}>
              <Button
                variant="contained"
                fullWidth
                size="large"
                startIcon={<CheckCircleIcon />}
                onClick={() => handleScanSubmit('CHECK_IN')}
                sx={{ py: 1.75, fontSize: '1rem', backgroundColor: '#FFCD11', color: '#1A1A1A', '&:hover': { backgroundColor: '#E6B800' } }}
              >
                Check In
              </Button>
              <Button
                variant="outlined"
                fullWidth
                size="large"
                onClick={() => handleScanSubmit('CHECK_OUT')}
                sx={{
                  py: 1.75, fontSize: '1rem',
                  borderColor: 'rgba(255,255,255,0.2)', color: '#FFFFFF',
                  '&:hover': { borderColor: '#FFCD11', backgroundColor: 'rgba(255,205,17,0.08)' },
                }}
              >
                Check Out
              </Button>
            </Box>
          </CardContent>
        </Card>
      </Box>

      {/* ── Recent activity ───────────────────────────────────── */}
      <Box sx={{ px: 2, flex: 1 }}>
        <Typography
          variant="overline"
          sx={{ color: 'rgba(255,255,255,0.4)', px: 0.5 }}
        >
          Today's Activity
        </Typography>

        <Card
          sx={{
            mt: 1, backgroundColor: '#2D2D2D',
            border: '1px solid rgba(255,255,255,0.08)', borderRadius: 2,
          }}
        >
          {[
            { time: '09:42', machine: 'CAT 320-EX-00141', action: 'Check In', color: '#2E7D32' },
            { time: '08:15', machine: 'CAT D6-BD-00089', action: 'Check Out', color: '#455A64' },
          ].map((entry, i) => (
            <Box key={i}>
              {i > 0 && <Divider sx={{ borderColor: 'rgba(255,255,255,0.06)' }} />}
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, p: 2 }}>
                <Box
                  sx={{
                    width: 8, height: 8, borderRadius: '50%',
                    backgroundColor: entry.color, flexShrink: 0,
                  }}
                />
                <Box sx={{ flex: 1 }}>
                  <Typography sx={{ color: '#FFFFFF', fontWeight: 600, fontSize: '0.875rem' }}>
                    {entry.machine}
                  </Typography>
                  <Typography sx={{ color: 'rgba(255,255,255,0.4)', fontSize: '0.78rem' }}>
                    {entry.action} · {entry.time}
                  </Typography>
                </Box>
                <DirectionsCarIcon sx={{ color: 'rgba(255,255,255,0.2)', fontSize: 18 }} />
              </Box>
            </Box>
          ))}
        </Card>

        {/* Report damage — secondary action, clearly labelled */}
        <Button
          variant="outlined"
          fullWidth
          size="large"
          startIcon={<ReportProblemIcon />}
          onClick={() => setDamageDialogOpen(true)}
          sx={{
            mt: 2, mb: 3, py: 1.5,
            borderColor: '#C62828', color: '#C62828',
            '&:hover': { backgroundColor: 'rgba(198,40,40,0.08)', borderColor: '#C62828' },
          }}
        >
          Report Machine Damage
        </Button>
      </Box>

      {/* ── Damage Report Modal Dialog ────────────────────────── */}
      <Dialog open={damageDialogOpen} onClose={() => setDamageDialogOpen(false)} fullWidth maxWidth="xs">
        <DialogTitle sx={{ fontWeight: 700, pb: 1 }}>Report Equipment Damage</DialogTitle>
        <DialogContent>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, pt: 1 }}>
            <Typography variant="caption" color="text.secondary">
              Machine: <strong>{serialInput}</strong>
            </Typography>

            <FormControl fullWidth size="small">
              <InputLabel>Damage Severity</InputLabel>
              <Select value={damageSeverity} label="Damage Severity" onChange={(e) => setDamageSeverity(e.target.value)}>
                <MenuItem value="MINOR">Minor (Minor dent, light scrape)</MenuItem>
                <MenuItem value="MEDIUM">Medium (Hose leak, cracked glass)</MenuItem>
                <MenuItem value="CRITICAL">Critical (Engine breakdown, structural failure)</MenuItem>
              </Select>
            </FormControl>

            <TextField
              fullWidth
              multiline
              rows={3}
              label="Damage Description"
              placeholder="Describe what is damaged..."
              value={damageDesc}
              onChange={(e) => setDamageDesc(e.target.value)}
            />

            <Button
              variant="outlined"
              component="label"
              startIcon={<CloudUploadIcon />}
              sx={{ py: 1 }}
            >
              {damagePhoto ? damagePhoto.name : 'Upload Photo'}
              <input type="file" hidden accept="image/*" onChange={(e) => setDamagePhoto(e.target.files?.[0] || null)} />
            </Button>
          </Box>
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2 }}>
          <Button onClick={() => setDamageDialogOpen(false)} color="inherit">Cancel</Button>
          <Button onClick={handleDamageSubmit} variant="contained" color="error" disabled={submittingDamage || !damageDesc.trim()}>
            {submittingDamage ? 'Submitting...' : 'Submit Report'}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  )
}
