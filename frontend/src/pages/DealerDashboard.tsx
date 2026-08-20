/**
 * Dealer Dashboard — CAT SRIP
 * Primary role: manage fleet assignment, approve rentals, track returns & site geofences.
 */
import { useState, useEffect } from 'react'
import {
  Box, Typography, Card, CardContent, Button, Chip,
  Table, TableHead, TableRow, TableCell, TableBody, Alert,
  Dialog, DialogTitle, DialogContent, DialogActions, TextField,
  Snackbar,
} from '@mui/material'
import Grid from '@mui/material/Grid2'
import AssignmentTurnedInIcon from '@mui/icons-material/AssignmentTurnedIn'
import LocalShippingIcon from '@mui/icons-material/LocalShipping'
import BuildIcon from '@mui/icons-material/Build'
import PlaylistAddCheckIcon from '@mui/icons-material/PlaylistAddCheck'
import ArrowBackIcon from '@mui/icons-material/ArrowBack'
import PrecisionManufacturingIcon from '@mui/icons-material/PrecisionManufacturing'
import { AppShell } from '@/components/layout/AppShell'
import { LiveFleetMap } from '@/components/map/LiveFleetMap'
import { ReturnScheduleChart } from '@/components/charts/ReturnScheduleChart'
import { useAuthStore } from '@/store/authStore'

export function DealerDashboard() {
  const token = useAuthStore((s) => s.tokens?.accessToken)
  const [rentals, setRentals] = useState<any[]>([])
  const [equipment, setEquipment] = useState<any[]>([])
  const [showInventory, setShowInventory] = useState(false)
  const [inventoryFilter, setInventoryFilter] = useState('all')
  const [toastMessage, setToastMessage] = useState('')

  const [maintenanceModalOpen, setMaintenanceModalOpen] = useState(false)
  const [activeMaintenanceEq, setActiveMaintenanceEq] = useState<any>(null)
  const [maintenanceNotes, setMaintenanceNotes] = useState('')

  const [openGeofenceModal, setOpenGeofenceModal] = useState(false)
  const [geofenceForm, setGeofenceForm] = useState({
    name: '',
    polygon_coordinates: [
      { lat: 19.0760, lng: 72.8777 },
      { lat: 19.0760, lng: 72.8877 },
      { lat: 19.0860, lng: 72.8877 },
      { lat: 19.0860, lng: 72.8777 },
    ],
    buffer_meters: 15.0,
    consecutive_breach_threshold: 3,
  })

  const loadDealerData = async () => {
    if (!token) return
    try {
      const [rRes, eRes] = await Promise.all([
        fetch('/api/v1/rentals', { headers: { Authorization: `Bearer ${token}` } }),
        fetch('/api/v1/equipment', { headers: { Authorization: `Bearer ${token}` } }),
      ])
      if (rRes.ok) setRentals(await rRes.json())
      if (eRes.ok) setEquipment(await eRes.json())
    } catch (e) {
      // ignore
    }
  }

  useEffect(() => {
    loadDealerData()
  }, [token])

  const handleApprove = async (rentalId: string) => {
    try {
      const res = await fetch(`/api/v1/rentals/${rentalId}/approve`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },
      })
      if (res.ok) {
        loadDealerData()
      }
    } catch (e) {}
  }

  const handleCreateGeofence = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      const res = await fetch('/api/v1/geofences', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify(geofenceForm),
      })
      if (!res.ok) {
        const err = await res.json()
        throw new Error(err.detail || 'Failed to create geofence')
      }
      setOpenGeofenceModal(false)
      alert('Geofence created successfully!')
      // Optionally reload the map data if map handles it, or map fetches it itself
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Error creating geofence')
    }
  }

  const handleResolveMaintenance = async () => {
    if (!activeMaintenanceEq) return
    try {
      const res = await fetch(`/api/v1/equipment/${activeMaintenanceEq.id}`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({
          status: 'available',
          notes: maintenanceNotes || 'Maintenance completed by Dealer'
        })
      })
      if (!res.ok) throw new Error('Failed to update status')
      
      // Update local state to reflect the change
      setEquipment(prev => prev.map(e => e.id === activeMaintenanceEq.id ? { ...e, status: 'available' } : e))
      setMaintenanceModalOpen(false)
      setActiveMaintenanceEq(null)
      setMaintenanceNotes('')
      setToastMessage('Maintenance logged. Machine is now available.')
    } catch (err) {
      alert('Failed to resolve maintenance')
    }
  }

  const pendingRequests = rentals ? rentals.filter((r) => r?.status === 'PENDING_APPROVAL') : []
  const activeRentalsCount = rentals ? rentals.filter((r) => r?.status === 'ACTIVE').length : 0

  const inventoryEquipment = equipment ? equipment.filter((eq) => {
    if (inventoryFilter === 'all' || inventoryFilter === 'active') return true
    if (inventoryFilter === 'rentals') return eq?.status && ['rented', 'active', 'reserved'].includes(eq.status)
    if (inventoryFilter === 'inspection') return eq?.status === 'needs_inspection'
    return true
  }) : []

  if (showInventory) {
    return (
      <AppShell title="Dealer Console — Inventory View" alertCount={pendingRequests.length}>
        <Box sx={{ mb: 3, display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <Button 
            startIcon={<ArrowBackIcon />} 
            onClick={() => setShowInventory(false)}
            variant="outlined"
            sx={{ borderColor: '#E0E0E0', color: 'text.primary' }}
          >
            Back to Dashboard
          </Button>
          <Typography variant="h5" sx={{ fontWeight: 700, fontFamily: '"Barlow Condensed", sans-serif' }}>
            Available Fleet Inventory
          </Typography>
        </Box>

        <Grid container spacing={3}>
          {inventoryEquipment.map((eq) => (
            <Grid key={eq.id} size={{ xs: 12, sm: 6, md: 4, lg: 3 }}>
              <Card sx={{ 
                height: '100%', 
                display: 'flex', 
                flexDirection: 'column',
                transition: 'transform 0.2s, box-shadow 0.2s',
                '&:hover': {
                  transform: 'translateY(-4px)',
                  boxShadow: '0 12px 24px rgba(0,0,0,0.1)'
                }
              }}>
                <Box sx={{ 
                  height: 160, 
                  backgroundColor: '#F5F5F5', 
                  display: 'flex', 
                  alignItems: 'center', 
                  justifyContent: 'center',
                  borderBottom: '1px solid #E0E0E0',
                  position: 'relative'
                }}>
                  <PrecisionManufacturingIcon sx={{ fontSize: 80, color: '#9E9E9E' }} />
                  <Chip 
                    label={eq?.status === 'available' ? 'Available' : (eq?.status || '').replace('_', ' ').toUpperCase()} 
                    size="small"
                    color={eq?.status === 'available' ? 'success' : 'default'}
                    sx={{ position: 'absolute', top: 12, right: 12, fontWeight: 700 }}
                  />
                  <Chip 
                    label={`Health: ${eq?.health_score ?? 100}%`} 
                    size="small"
                    color={(eq?.health_score ?? 100) > 80 ? 'success' : (eq?.health_score ?? 100) > 50 ? 'warning' : 'error'}
                    sx={{ position: 'absolute', top: 12, left: 12, fontWeight: 700 }}
                  />
                </Box>
                <CardContent sx={{ flexGrow: 1, p: 2.5 }}>
                  <Typography variant="overline" color="text.secondary" sx={{ display: 'block', mb: 0.5 }}>
                    {(eq?.category || '').replace('_', ' ').toUpperCase()}
                  </Typography>
                  <Typography variant="h6" sx={{ fontWeight: 700, mb: 1, lineHeight: 1.2 }}>
                    {eq.model}
                  </Typography>
                  <Typography variant="body2" color="text.secondary" sx={{ mb: 2, fontFamily: 'monospace' }}>
                    S/N: {eq.cat_serial_number}
                  </Typography>
                  
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                    <Typography variant="body2" color="text.secondary">Fuel Level:</Typography>
                    <Typography variant="body2" sx={{ fontWeight: 600 }}>{eq.fuel_level}%</Typography>
                  </Box>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                    <Typography variant="body2" color="text.secondary">Engine Hours:</Typography>
                    <Typography variant="body2" sx={{ fontWeight: 600 }}>{eq.engine_hours} h</Typography>
                  </Box>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                    <Typography variant="body2" color="text.secondary">Location:</Typography>
                    <Typography variant="body2" sx={{ fontWeight: 600 }} noWrap title={eq.current_site_location}>
                      {eq.current_site_location || 'Unknown'}
                    </Typography>
                  </Box>
                </CardContent>
                <Box sx={{ p: 2, pt: 0 }}>
                  {eq.status === 'needs_inspection' ? (
                    <Button 
                      variant="contained" 
                      fullWidth 
                      color="warning" 
                      startIcon={<BuildIcon />}
                      onClick={() => {
                        setActiveMaintenanceEq(eq)
                        setMaintenanceModalOpen(true)
                      }}
                    >
                      Log Maintenance
                    </Button>
                  ) : (
                    <Button variant="contained" fullWidth color="primary" disabled={eq.status !== 'available'}>
                      {eq.status === 'available' ? 'Assign to Rental' : 'Unavailable'}
                    </Button>
                  )}
                </Box>
              </Card>
            </Grid>
          ))}
        </Grid>

        <Dialog open={maintenanceModalOpen} onClose={() => setMaintenanceModalOpen(false)}>
          <DialogTitle>Resolve Maintenance</DialogTitle>
          <DialogContent sx={{ minWidth: 400 }}>
            <Alert severity="info" sx={{ mb: 2 }}>
              Logging maintenance for {activeMaintenanceEq?.cat_serial_number}. This will make the machine available for rent again.
            </Alert>
            <TextField
              fullWidth
              multiline
              rows={4}
              label="Maintenance & Repair Notes"
              value={maintenanceNotes}
              onChange={(e) => setMaintenanceNotes(e.target.value)}
              placeholder="e.g. Replaced hydraulic filter, checked tire pressure..."
            />
          </DialogContent>
          <DialogActions sx={{ p: 2, pt: 0 }}>
            <Button onClick={() => setMaintenanceModalOpen(false)}>Cancel</Button>
            <Button onClick={handleResolveMaintenance} variant="contained" color="warning">
              Complete Maintenance
            </Button>
          </DialogActions>
        </Dialog>
      </AppShell>
    )
  }

  return (
    <AppShell title="Dealer Console" alertCount={pendingRequests.length}>
      {/* Primary action banner */}
      {pendingRequests.length > 0 && (
        <Alert
          severity="warning"
          icon={<AssignmentTurnedInIcon />}
          sx={{ mb: 3 }}
        >
          <strong>{pendingRequests.length} rental request(s)</strong> are awaiting your approval.
        </Alert>
      )}

      {/* KPI row */}
      <Grid container spacing={2.5} sx={{ mb: 3 }}>
        {[
          { id: 'pending', label: 'Pending Approvals', value: pendingRequests.length, icon: <PlaylistAddCheckIcon />, color: '#F59E0B' },
          { id: 'active', label: 'Active Fleet', value: equipment.length, icon: <LocalShippingIcon />, color: '#2E7D32' },
          { id: 'rentals', label: 'Active Rentals', value: activeRentalsCount, icon: <AssignmentTurnedInIcon />, color: '#1976D2' },
          { id: 'inspection', label: 'Needs Inspection', value: equipment.filter((e) => e.status === 'needs_inspection').length, icon: <BuildIcon />, color: '#C62828' },
        ].map((m) => (
          <Grid key={m.label} size={{ xs: 12, sm: 6, lg: 3 }}>
            <Card 
              onClick={() => {
                if (m.id !== 'pending') {
                  setInventoryFilter(m.id)
                  setShowInventory(true)
                }
              }}
              sx={{ 
                cursor: m.id !== 'pending' ? 'pointer' : 'default',
                transition: 'transform 0.2s',
                '&:hover': m.id !== 'pending' ? { transform: 'translateY(-2px)', boxShadow: 3 } : {}
              }}
            >
              <CardContent sx={{ p: 2.5 }}>
                <Typography variant="overline" color="text.secondary">{m.label}</Typography>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', mt: 1 }}>
                  <Typography sx={{ fontFamily: '"Barlow Condensed", sans-serif', fontWeight: 800, fontSize: '2.2rem', lineHeight: 1, color: m.color }}>
                    {m.value}
                  </Typography>
                  <Box sx={{ color: m.color, opacity: 0.7 }}>{m.icon}</Box>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Pending requests table */}
      <Card sx={{ mb: 2.5 }}>
        <CardContent>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
            <Typography variant="h6" sx={{ fontWeight: 700 }}>Pending Rental Requests</Typography>
            <Chip label="Real-time Queue" size="small" color="primary" />
          </Box>
          {pendingRequests.length === 0 ? (
            <Typography variant="body2" color="text.secondary" sx={{ py: 3 }} align="center">
              No pending rental requests at this time.
            </Typography>
          ) : (
            <Table size="small">
              <TableHead>
                <TableRow>
                  <TableCell>Rental Code</TableCell>
                  <TableCell>Customer</TableCell>
                  <TableCell>Site Location</TableCell>
                  <TableCell>Dates</TableCell>
                  <TableCell align="right">Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {pendingRequests.map((row) => (
                  <TableRow key={row.id}>
                    <TableCell><strong>{row.rental_code}</strong></TableCell>
                    <TableCell>{row.customer_name}</TableCell>
                    <TableCell>{row.site_location}</TableCell>
                    <TableCell>{new Date(row.start_date).toLocaleDateString()} - {new Date(row.end_date).toLocaleDateString()}</TableCell>
                    <TableCell align="right">
                      <Button size="small" variant="contained" color="success" onClick={() => handleApprove(row.id)}>
                        Approve & Fulfill
                      </Button>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      {/* Charts row */}
      <Grid container spacing={2.5}>
        <Grid size={{ xs: 12, md: 7 }}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                <Typography variant="h6" sx={{ fontWeight: 700 }}>Active Rentals Live GPS Map</Typography>
                <Button
                  variant="outlined"
                  onClick={() => setOpenGeofenceModal(true)}
                  sx={{ borderColor: '#FFCD11', color: '#FFCD11' }}
                  size="small"
                >
                  Define Geofence
                </Button>
              </Box>
              <LiveFleetMap 
                height={320} 
                initialEquipment={equipment ? equipment.filter(eq => eq?.status && ['rented', 'active', 'reserved'].includes(eq.status)) : []} 
              />
            </CardContent>
          </Card>
        </Grid>
        <Grid size={{ xs: 12, md: 5 }}>
          <Card sx={{ height: '100%', backgroundColor: '#2D2D2D', color: '#FFF' }}>
            <CardContent>
              <Typography variant="h6" sx={{ mb: 2, fontWeight: 700, color: '#FFCD11' }}>Return & Dispatch Schedule</Typography>
              <ReturnScheduleChart height={260} />
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Define Site Geofence Dialog */}
      <Dialog open={openGeofenceModal} onClose={() => setOpenGeofenceModal(false)} maxWidth="sm" fullWidth>
        <form onSubmit={handleCreateGeofence}>
          <DialogTitle sx={{ fontFamily: '"Barlow Condensed", sans-serif', fontWeight: 700 }}>
            Define Site Geofence Boundary
          </DialogTitle>
          <DialogContent dividers sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
            <TextField
              fullWidth
              required
              label="Geofence Name"
              value={geofenceForm.name}
              onChange={(e) => setGeofenceForm({ ...geofenceForm, name: e.target.value })}
            />
            <TextField
              fullWidth
              type="number"
              label="Buffer Distance (Meters)"
              value={geofenceForm.buffer_meters}
              onChange={(e) => setGeofenceForm({ ...geofenceForm, buffer_meters: parseFloat(e.target.value) || 15.0 })}
            />
            <TextField
              fullWidth
              type="number"
              label="Consecutive Breach Count Threshold"
              value={geofenceForm.consecutive_breach_threshold}
              onChange={(e) => setGeofenceForm({ ...geofenceForm, consecutive_breach_threshold: parseInt(e.target.value) || 3 })}
              helperText="Prevents false positives from single GPS drift updates"
            />
            <Typography variant="caption" color="text.secondary">
              Polygon Boundary Coordinates: 4 vertices around Navi Mumbai site (19.0700-19.0800, 72.8700-72.8800).
            </Typography>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setOpenGeofenceModal(false)}>Cancel</Button>
            <Button type="submit" variant="contained" sx={{ backgroundColor: '#FFCD11', color: '#1A1A1A' }}>
              Create Geofence
            </Button>
          </DialogActions>
        </form>
      </Dialog>
      {/* Snackbar for Notifications */}
      <Snackbar
        open={Boolean(toastMessage)}
        autoHideDuration={4000}
        onClose={() => setToastMessage('')}
        message={toastMessage}
      />
    </AppShell>
  )
}
