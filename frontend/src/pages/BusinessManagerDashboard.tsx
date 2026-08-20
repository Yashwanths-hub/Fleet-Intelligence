/**
 * Business Manager Dashboard — CAT SRIP
 * Real-time fleet overview, KPI metrics, Equipment Master CRUD, and Rental Approvals.
 */
import React, { useState, useEffect, useCallback } from 'react'
import {
  Box, Typography, Card, CardContent, Chip,
  Button, Skeleton, Alert, Table, TableHead, TableRow,
  TableCell, TableBody, TextField, MenuItem, Dialog,
  DialogTitle, DialogContent, DialogActions, InputAdornment,
  IconButton, Tooltip, LinearProgress,
} from '@mui/material'
import Grid from '@mui/material/Grid2'
import WarningAmberIcon from '@mui/icons-material/WarningAmber'
import DirectionsCarIcon from '@mui/icons-material/DirectionsCar'
import AddIcon from '@mui/icons-material/Add'
import SearchIcon from '@mui/icons-material/Search'
import CheckCircleIcon from '@mui/icons-material/CheckCircle'
import BuildIcon from '@mui/icons-material/Build'
import LocalShippingIcon from '@mui/icons-material/LocalShipping'
import HistoryIcon from '@mui/icons-material/History'
import AssignmentIcon from '@mui/icons-material/Assignment'
import RefreshIcon from '@mui/icons-material/Refresh'
import ArrowBackIcon from '@mui/icons-material/ArrowBack'
import PrecisionManufacturingIcon from '@mui/icons-material/PrecisionManufacturing'
import { AppShell } from '@/components/layout/AppShell'
import { useAuthStore } from '@/store/authStore'
import { LiveFleetMap } from '@/components/map/LiveFleetMap'
import { FleetUtilizationChart } from '@/components/charts/FleetUtilizationChart'
import { FleetHealthDistributionChart } from '@/components/charts/FleetHealthDistributionChart'

// Interfaces
interface Equipment {
  id: string
  cat_serial_number: string
  model: string
  category: string
  status: string
  fuel_level?: number
  engine_hours?: number
  idle_hours?: number
  health_score?: number
  current_site_location?: string
  current_customer_name?: string
  notes?: string
  created_at: string
}

interface Rental {
  id: string
  rental_code: string
  equipment_id: string
  customer_name: string
  site_location: string
  start_date: string
  end_date: string
  status: string
  notes?: string
}

interface StatusHistory {
  id: string
  previous_status: string
  new_status: string
  reason?: string
  created_at: string
}

// Status chip color configuration
const STATUS_CHIP_MAP: Record<string, { label: string; color: 'success' | 'warning' | 'error' | 'default' | 'info' | 'primary' }> = {
  available: { label: 'Available', color: 'success' },
  reserved: { label: 'Reserved', color: 'info' },
  rented: { label: 'Rented', color: 'primary' },
  active: { label: 'Active', color: 'primary' },
  idle: { label: 'Idle', color: 'warning' },
  needs_inspection: { label: 'Inspection', color: 'warning' },
  maintenance: { label: 'Maintenance', color: 'error' },
}

export function BusinessManagerDashboard() {
  const token = useAuthStore((s) => s.tokens?.accessToken)

  // State
  const [equipmentList, setEquipmentList] = useState<Equipment[]>([])
  const [rentalsList, setRentalsList] = useState<Rental[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  // Filters
  const [statusFilter, setStatusFilter] = useState('all')
  const [searchQuery, setSearchQuery] = useState('')
  const [showInventory, setShowInventory] = useState(false)
  const [inventoryFilter, setInventoryFilter] = useState('all')

  // Dialog states
  const [openAddModal, setOpenAddModal] = useState(false)
  const [openAssignModal, setOpenAssignModal] = useState(false)
  const [openHistoryModal, setOpenHistoryModal] = useState(false)
  const [openGeofenceModal, setOpenGeofenceModal] = useState(false)
  
  const [selectedEquipment, setSelectedEquipment] = useState<Equipment | null>(null)
  const [historyList, setHistoryList] = useState<StatusHistory[]>([])

  // Form states
  const [addForm, setAddForm] = useState({
    cat_serial_number: '',
    model: '',
    category: 'excavator',
    fuel_level: 100,
    health_score: 100,
    current_site_location: 'Central Depot',
  })

  const [geofenceForm, setGeofenceForm] = useState({
    name: 'Mumbai Site Alpha Geofence',
    polygon_coordinates: [
      { lat: 19.0700, lng: 72.8700 },
      { lat: 19.0800, lng: 72.8700 },
      { lat: 19.0800, lng: 72.8800 },
      { lat: 19.0700, lng: 72.8800 },
    ],
    buffer_meters: 15.0,
    consecutive_breach_threshold: 3,
  })

  const [assignForm, setAssignForm] = useState({
    customer_name: '',
    site_location: '',
    start_date: new Date().toISOString().split('T')[0],
    end_date: new Date(Date.now() + 14 * 86400000).toISOString().split('T')[0],
    notes: '',
  })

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
      if (!res.ok) throw new Error('Failed to create site geofence')
      setOpenGeofenceModal(false)
      fetchData()
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Error creating geofence')
    }
  }

  // Fetch Data
  const fetchData = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const headers = { Authorization: `Bearer ${token}` }
      const [eqRes, rentRes] = await Promise.all([
        fetch('/api/v1/equipment', { headers }),
        fetch('/api/v1/rentals', { headers }),
      ])

      if (!eqRes.ok || !rentRes.ok) {
        throw new Error('Failed to load fleet data')
      }

      const eqData = await eqRes.json()
      const rentData = await rentRes.json()
      setEquipmentList(eqData)
      setRentalsList(rentData)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error fetching dashboard data')
    } finally {
      setLoading(false)
    }
  }, [token])

  useEffect(() => {
    fetchData()
  }, [fetchData])

  // Handlers
  const handleAddEquipment = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      const res = await fetch('/api/v1/equipment', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify(addForm),
      })

      if (!res.ok) {
        const err = await res.json()
        throw new Error(err.detail || 'Failed to create equipment')
      }

      setOpenAddModal(false)
      setAddForm({
        cat_serial_number: '',
        model: '',
        category: 'excavator',
        fuel_level: 100,
        health_score: 100,
        current_site_location: 'Central Depot',
      })
      fetchData()
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Error adding equipment')
    }
  }

  const handleAssignRental = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!selectedEquipment) return

    try {
      const res = await fetch('/api/v1/rentals', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          equipment_id: selectedEquipment.id,
          customer_name: assignForm.customer_name,
          site_location: assignForm.site_location,
          start_date: new Date(assignForm.start_date).toISOString(),
          end_date: new Date(assignForm.end_date).toISOString(),
          notes: assignForm.notes,
        }),
      })

      if (!res.ok) {
        const err = await res.json()
        throw new Error(err.detail || 'Failed to assign rental')
      }

      setOpenAssignModal(false)
      fetchData()
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Error assigning rental')
    }
  }

  const handleApproveRental = async (rentalId: string) => {
    try {
      const res = await fetch(`/api/v1/rentals/${rentalId}/approve`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },
      })
      if (!res.ok) throw new Error('Failed to approve rental')
      fetchData()
    } catch (err) {
      alert('Error approving rental request')
    }
  }

  const handleViewHistory = async (eq: Equipment) => {
    setSelectedEquipment(eq)
    setOpenHistoryModal(true)
    try {
      const res = await fetch(`/api/v1/equipment/${eq.id}/history`, {
        headers: { Authorization: `Bearer ${token}` },
      })
      if (res.ok) {
        const data = await res.json()
        setHistoryList(data)
      }
    } catch (err) {
      setHistoryList([])
    }
  }

  // Filtered equipment
  const filteredEquipment = equipmentList.filter((eq) => {
    const matchesStatus = statusFilter === 'all' || eq.status === statusFilter
    const matchesSearch =
      searchQuery === '' ||
      eq.cat_serial_number.toLowerCase().includes(searchQuery.toLowerCase()) ||
      eq.model.toLowerCase().includes(searchQuery.toLowerCase()) ||
      (eq.current_customer_name && eq.current_customer_name.toLowerCase().includes(searchQuery.toLowerCase()))
    return matchesStatus && matchesSearch
  })

  // Calculated Metrics
  const totalEquipment = equipmentList.length
  const availableCount = equipmentList.filter((e) => e.status === 'available').length
  const rentedCount = equipmentList.filter((e) => ['rented', 'active', 'reserved'].includes(e.status)).length
  const maintenanceCount = equipmentList.filter((e) => e.status === 'maintenance').length
  const criticalCount = equipmentList.filter((e) => (e.health_score ?? 100) < 50).length
  const pendingRequestsCount = rentalsList.filter((r) => r.status === 'PENDING_APPROVAL').length

  const inventoryEquipment = equipmentList.filter((eq) => {
    if (inventoryFilter === 'all' || inventoryFilter === 'total') return true
    if (inventoryFilter === 'available') return eq.status === 'available'
    if (inventoryFilter === 'rented') return ['rented', 'active', 'reserved'].includes(eq.status)
    if (inventoryFilter === 'maintenance') return eq.status === 'maintenance'
    return true
  })

  return (
    <AppShell title={showInventory ? "Fleet Inventory View" : "Fleet Overview & Operations"} alertCount={pendingRequestsCount}>
      
      {showInventory ? (
        <>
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
              Fleet Inventory
            </Typography>
          </Box>

          <Grid container spacing={3} sx={{ mb: 4 }}>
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
                      label={eq.status === 'available' ? 'Available' : eq.status.replace('_', ' ').toUpperCase()} 
                      size="small"
                      color={eq.status === 'available' ? 'success' : 'default'}
                      sx={{ position: 'absolute', top: 12, right: 12, fontWeight: 700 }}
                    />
                    <Chip 
                      label={`Health: ${eq.health_score ?? 100}%`} 
                      size="small"
                      color={(eq.health_score ?? 100) > 80 ? 'success' : (eq.health_score ?? 100) > 50 ? 'warning' : 'error'}
                      sx={{ position: 'absolute', top: 12, left: 12, fontWeight: 700 }}
                    />
                  </Box>
                  <CardContent sx={{ flexGrow: 1, p: 2.5 }}>
                    <Typography variant="overline" color="text.secondary" sx={{ display: 'block', mb: 0.5 }}>
                      {eq.category.replace('_', ' ').toUpperCase()}
                    </Typography>
                    <Typography variant="h6" sx={{ fontWeight: 700, mb: 1, lineHeight: 1.2 }}>
                      {eq.model}
                    </Typography>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2, fontFamily: 'monospace' }}>
                      S/N: {eq.cat_serial_number}
                    </Typography>
                    
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                      <Typography variant="body2" color="text.secondary">Fuel Level:</Typography>
                      <Typography variant="body2" sx={{ fontWeight: 600 }}>{eq.fuel_level ?? 100}%</Typography>
                    </Box>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                      <Typography variant="body2" color="text.secondary">Engine Hours:</Typography>
                      <Typography variant="body2" sx={{ fontWeight: 600 }}>{eq.engine_hours ?? 0} h</Typography>
                    </Box>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                      <Typography variant="body2" color="text.secondary">Location:</Typography>
                      <Typography variant="body2" sx={{ fontWeight: 600 }} noWrap title={eq.current_site_location}>
                        {eq.current_site_location || 'Unknown'}
                      </Typography>
                    </Box>
                  </CardContent>
                  <Box sx={{ p: 2, pt: 0 }}>
                    <Button 
                      variant="contained" 
                      fullWidth 
                      color="primary" 
                      disabled={eq.status !== 'available'}
                      onClick={() => {
                          setSelectedEquipment(eq)
                          setOpenAssignModal(true)
                      }}
                    >
                      {eq.status === 'available' ? 'Assign Rental' : 'Unavailable'}
                    </Button>
                  </Box>
                </Card>
              </Grid>
            ))}
          </Grid>
        </>
      ) : (
        <>
          {/* Action Header */}
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h5" sx={{ fontFamily: '"Barlow Condensed", sans-serif', fontWeight: 700 }}>
          Fleet Command Center
        </Typography>
        <Box sx={{ display: 'flex', gap: 1.5 }}>
          <Button
            variant="outlined"
            startIcon={<RefreshIcon />}
            onClick={fetchData}
            size="small"
          >
            Refresh
          </Button>
          <Button
            variant="outlined"
            onClick={() => setOpenGeofenceModal(true)}
            sx={{ borderColor: '#FFCD11', color: '#FFCD11' }}
          >
            Define Geofence
          </Button>
          <Button
            variant="contained"
            startIcon={<AddIcon />}
            onClick={() => setOpenAddModal(true)}
            sx={{ backgroundColor: '#FFCD11', color: '#1A1A1A', '&:hover': { backgroundColor: '#E6B800' } }}
          >
            Add Equipment
          </Button>
        </Box>
      </Box>

      {/* Critical Alert Banner if needed */}
      {error && (
        <Alert severity="error" sx={{ mb: 3 }} onClose={() => setError(null)}>
          {error}
        </Alert>
      )}

      {criticalCount > 0 && (
        <Alert severity="error" icon={<WarningAmberIcon />} sx={{ mb: 3 }}>
          <strong>{criticalCount} machine(s) have critical health scores (&lt;50)</strong>. Review health status and schedule maintenance.
        </Alert>
      )}

      {/* KPI Cards Grid */}
      <Grid container spacing={2} sx={{ mb: 4 }}>
        {[
          { id: 'total', label: 'Total Fleet', value: totalEquipment, icon: <DirectionsCarIcon />, color: '#1A1A1A' },
          { id: 'available', label: 'Available', value: availableCount, icon: <CheckCircleIcon />, color: '#2E7D32' },
          { id: 'rented', label: 'Rented / Active', value: rentedCount, icon: <LocalShippingIcon />, color: '#1976D2' },
          { id: 'maintenance', label: 'Under Maintenance', value: maintenanceCount, icon: <BuildIcon />, color: '#C62828' },
          { id: 'pending', label: 'Pending Approvals', value: pendingRequestsCount, icon: <AssignmentIcon />, color: '#F59E0B', urgent: pendingRequestsCount > 0 },
        ].map((m) => (
          <Grid key={m.label} size={{ xs: 12, sm: 6, md: 2.4 }}>
            <Card 
              onClick={() => {
                if (m.id !== 'pending') {
                  setInventoryFilter(m.id)
                  setShowInventory(true)
                }
              }}
              sx={{ 
                height: '100%', 
                borderTop: m.urgent ? '3px solid #F59E0B' : undefined,
                cursor: m.id !== 'pending' ? 'pointer' : 'default',
                transition: 'transform 0.2s',
                '&:hover': m.id !== 'pending' ? { transform: 'translateY(-2px)', boxShadow: 3 } : {}
              }}
            >
              <CardContent sx={{ p: 2 }}>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                  <Typography variant="caption" color="text.secondary" sx={{ textTransform: 'uppercase', fontWeight: 600 }}>
                    {m.label}
                  </Typography>
                  <Box sx={{ color: m.color, opacity: 0.8 }}>{m.icon}</Box>
                </Box>
                <Typography sx={{ fontFamily: '"Barlow Condensed", sans-serif', fontWeight: 800, fontSize: '2rem', color: m.color }}>
                  {loading ? <Skeleton width={40} /> : m.value}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Pending Rental Approvals Table (if any) */}
      {pendingRequestsCount > 0 && (
        <Card sx={{ mb: 4, borderLeft: '4px solid #FFCD11' }}>
          <CardContent>
            <Typography variant="h6" sx={{ mb: 2, display: 'flex', alignItems: 'center', gap: 1 }}>
              <AssignmentIcon sx={{ color: '#F59E0B' }} /> Pending Rental Approvals ({pendingRequestsCount})
            </Typography>
            <Table size="small">
              <TableHead>
                <TableRow>
                  <TableCell>Rental Code</TableCell>
                  <TableCell>Customer</TableCell>
                  <TableCell>Site Location</TableCell>
                  <TableCell>Duration</TableCell>
                  <TableCell align="right">Action</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {rentalsList
                  .filter((r) => r.status === 'PENDING_APPROVAL')
                  .map((r) => (
                    <TableRow key={r.id}>
                      <TableCell><strong>{r.rental_code}</strong></TableCell>
                      <TableCell>{r.customer_name}</TableCell>
                      <TableCell>{r.site_location}</TableCell>
                      <TableCell>{new Date(r.start_date).toLocaleDateString()} - {new Date(r.end_date).toLocaleDateString()}</TableCell>
                      <TableCell align="right">
                        <Button
                          size="small"
                          variant="contained"
                          color="success"
                          onClick={() => handleApproveRental(r.id)}
                        >
                          Approve Rental
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      )}

      {/* Visual Analytics Charts Section */}
      <Grid container spacing={2.5} sx={{ mb: 4 }}>
        <Grid size={{ xs: 12, md: 8 }}>
          <Card sx={{ backgroundColor: '#2D2D2D', color: '#FFF' }}>
            <CardContent>
              <Typography variant="h6" sx={{ color: '#FFCD11', fontWeight: 700, mb: 1 }}>
                Fleet Utilization Rate & Idle Hours Trend
              </Typography>
              <FleetUtilizationChart height={240} />
            </CardContent>
          </Card>
        </Grid>
        <Grid size={{ xs: 12, md: 4 }}>
          <Card sx={{ backgroundColor: '#2D2D2D', color: '#FFF', height: '100%' }}>
            <CardContent>
              <Typography variant="h6" sx={{ color: '#FFCD11', fontWeight: 700, mb: 1 }}>
                Equipment Health Bands
              </Typography>
              <FleetHealthDistributionChart
                excellentCount={availableCount + rentedCount}
                needsMaintCount={maintenanceCount}
                criticalCount={criticalCount}
                height={220}
              />
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Real-time Fleet GPS Map Section */}
      <Box sx={{ mb: 4 }}>
        <LiveFleetMap initialEquipment={equipmentList} height={340} />
      </Box>

      {/* Fleet Equipment Master Table */}
      <Card>
        <CardContent>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3, flexWrap: 'wrap', gap: 2 }}>
            <Typography variant="h6">Equipment Master List</Typography>

            <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
              <TextField
                size="small"
                placeholder="Search serial, model..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                InputProps={{
                  startAdornment: (
                    <InputAdornment position="start">
                      <SearchIcon fontSize="small" />
                    </InputAdornment>
                  ),
                }}
              />

              <TextField
                select
                size="small"
                label="Status Filter"
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                sx={{ minWidth: 140 }}
              >
                <MenuItem value="all">All Statuses</MenuItem>
                <MenuItem value="available">Available</MenuItem>
                <MenuItem value="reserved">Reserved</MenuItem>
                <MenuItem value="rented">Rented</MenuItem>
                <MenuItem value="maintenance">Maintenance</MenuItem>
              </TextField>
            </Box>
          </Box>

          <Table>
            <TableHead>
              <TableRow>
                <TableCell>Serial Number</TableCell>
                <TableCell>Model</TableCell>
                <TableCell>Status</TableCell>
                <TableCell>Health Score</TableCell>
                <TableCell>Fuel %</TableCell>
                <TableCell>Location / Customer</TableCell>
                <TableCell align="right">Actions</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {loading ? (
                Array.from({ length: 3 }).map((_, i) => (
                  <TableRow key={i}>
                    <TableCell colSpan={7}><Skeleton height={30} /></TableCell>
                  </TableRow>
                ))
              ) : filteredEquipment.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={7} align="center">
                    <Typography variant="body2" color="text.secondary" sx={{ py: 3 }}>
                      No equipment records found matching filter.
                    </Typography>
                  </TableCell>
                </TableRow>
              ) : (
                filteredEquipment.map((eq) => {
                  const statusInfo = STATUS_CHIP_MAP[eq.status] || { label: eq.status, color: 'default' }
                  return (
                    <TableRow key={eq.id} hover>
                      <TableCell>
                        <Typography variant="body2" fontWeight={700}>
                          {eq.cat_serial_number}
                        </Typography>
                      </TableCell>
                      <TableCell>{eq.model}</TableCell>
                      <TableCell>
                        <Chip label={statusInfo.label} color={statusInfo.color} size="small" />
                      </TableCell>
                      <TableCell>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                          <Box sx={{ width: 60 }}>
                            <LinearProgress
                              variant="determinate"
                              value={eq.health_score ?? 100}
                              color={(eq.health_score ?? 100) < 50 ? 'error' : (eq.health_score ?? 100) < 80 ? 'warning' : 'success'}
                            />
                          </Box>
                          <Typography variant="caption">{eq.health_score ?? 100}%</Typography>
                        </Box>
                      </TableCell>
                      <TableCell>{eq.fuel_level ?? 100}%</TableCell>
                      <TableCell>
                        <Typography variant="body2">{eq.current_site_location || 'Depot'}</Typography>
                        {eq.current_customer_name && (
                          <Typography variant="caption" color="text.secondary">
                            Client: {eq.current_customer_name}
                          </Typography>
                        )}
                      </TableCell>
                      <TableCell align="right">
                        <Tooltip title="Status Audit Trail">
                          <IconButton size="small" onClick={() => handleViewHistory(eq)}>
                            <HistoryIcon fontSize="small" />
                          </IconButton>
                        </Tooltip>
                        {eq.status === 'available' && (
                          <Button
                            size="small"
                            variant="outlined"
                            sx={{ ml: 1 }}
                            onClick={() => {
                              setSelectedEquipment(eq)
                              setOpenAssignModal(true)
                            }}
                          >
                            Assign Rental
                          </Button>
                        )}
                      </TableCell>
                    </TableRow>
                  )
                })
              )}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
      </>
      )}

      {/* Add Equipment Dialog */}
      <Dialog open={openAddModal} onClose={() => setOpenAddModal(false)} maxWidth="sm" fullWidth>
        <form onSubmit={handleAddEquipment}>
          <DialogTitle sx={{ fontFamily: '"Barlow Condensed", sans-serif', fontWeight: 700 }}>
            Register New Machine to Equipment Master
          </DialogTitle>
          <DialogContent dividers>
            <Grid container spacing={2}>
              <Grid size={{ xs: 12 }}>
                <TextField
                  fullWidth
                  required
                  label="CAT Serial Number"
                  placeholder="e.g. CAT-320-EX-00999"
                  value={addForm.cat_serial_number}
                  onChange={(e) => setAddForm({ ...addForm, cat_serial_number: e.target.value })}
                />
              </Grid>
              <Grid size={{ xs: 12 }}>
                <TextField
                  fullWidth
                  required
                  label="Model Name"
                  placeholder="e.g. CAT 320 Hydraulic Excavator"
                  value={addForm.model}
                  onChange={(e) => setAddForm({ ...addForm, model: e.target.value })}
                />
              </Grid>
              <Grid size={{ xs: 6 }}>
                <TextField
                  select
                  fullWidth
                  label="Category"
                  value={addForm.category}
                  onChange={(e) => setAddForm({ ...addForm, category: e.target.value })}
                >
                  <MenuItem value="excavator">Excavator</MenuItem>
                  <MenuItem value="bulldozer">Bulldozer</MenuItem>
                  <MenuItem value="wheel_loader">Wheel Loader</MenuItem>
                  <MenuItem value="motor_grader">Motor Grader</MenuItem>
                  <MenuItem value="compact_truck">Compactor</MenuItem>
                </TextField>
              </Grid>
              <Grid size={{ xs: 6 }}>
                <TextField
                  fullWidth
                  label="Initial Location"
                  value={addForm.current_site_location}
                  onChange={(e) => setAddForm({ ...addForm, current_site_location: e.target.value })}
                />
              </Grid>
            </Grid>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setOpenAddModal(false)}>Cancel</Button>
            <Button type="submit" variant="contained" sx={{ backgroundColor: '#FFCD11', color: '#1A1A1A' }}>
              Create Machine Record
            </Button>
          </DialogActions>
        </form>
      </Dialog>

      {/* Assign Rental Dialog */}
      <Dialog open={openAssignModal} onClose={() => setOpenAssignModal(false)} maxWidth="sm" fullWidth>
        <form onSubmit={handleAssignRental}>
          <DialogTitle sx={{ fontFamily: '"Barlow Condensed", sans-serif', fontWeight: 700 }}>
            Assign Rental for {selectedEquipment?.cat_serial_number}
          </DialogTitle>
          <DialogContent dividers>
            <Grid container spacing={2}>
              <Grid size={{ xs: 12 }}>
                <TextField
                  fullWidth
                  required
                  label="Customer / Client Name"
                  placeholder="e.g. L&T Construction"
                  value={assignForm.customer_name}
                  onChange={(e) => setAssignForm({ ...assignForm, customer_name: e.target.value })}
                />
              </Grid>
              <Grid size={{ xs: 12 }}>
                <TextField
                  fullWidth
                  required
                  label="Deployment Site Location"
                  placeholder="e.g. Navi Mumbai Airport Project"
                  value={assignForm.site_location}
                  onChange={(e) => setAssignForm({ ...assignForm, site_location: e.target.value })}
                />
              </Grid>
              <Grid size={{ xs: 6 }}>
                <TextField
                  type="date"
                  fullWidth
                  required
                  label="Start Date"
                  InputLabelProps={{ shrink: true }}
                  value={assignForm.start_date}
                  onChange={(e) => setAssignForm({ ...assignForm, start_date: e.target.value })}
                />
              </Grid>
              <Grid size={{ xs: 6 }}>
                <TextField
                  type="date"
                  fullWidth
                  required
                  label="End Date"
                  InputLabelProps={{ shrink: true }}
                  value={assignForm.end_date}
                  onChange={(e) => setAssignForm({ ...assignForm, end_date: e.target.value })}
                />
              </Grid>
            </Grid>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setOpenAssignModal(false)}>Cancel</Button>
            <Button type="submit" variant="contained" color="primary">
              Initiate Assignment
            </Button>
          </DialogActions>
        </form>
      </Dialog>

      {/* Status History Audit Dialog */}
      <Dialog open={openHistoryModal} onClose={() => setOpenHistoryModal(false)} maxWidth="md" fullWidth>
        <DialogTitle sx={{ fontFamily: '"Barlow Condensed", sans-serif', fontWeight: 700 }}>
          Audit Trail: {selectedEquipment?.cat_serial_number}
        </DialogTitle>
        <DialogContent dividers>
          {historyList.length === 0 ? (
            <Typography variant="body2" color="text.secondary">No status history records found.</Typography>
          ) : (
            <Table size="small">
              <TableHead>
                <TableRow>
                  <TableCell>Date & Time</TableCell>
                  <TableCell>From Status</TableCell>
                  <TableCell>To Status</TableCell>
                  <TableCell>Reason / Action</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {historyList.map((h) => (
                  <TableRow key={h.id}>
                    <TableCell>{new Date(h.created_at).toLocaleString()}</TableCell>
                    <TableCell><Chip label={h.previous_status} size="small" variant="outlined" /></TableCell>
                    <TableCell><Chip label={h.new_status} size="small" color="primary" /></TableCell>
                    <TableCell>{h.reason || 'Status change'}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenHistoryModal(false)}>Close</Button>
        </DialogActions>
      </Dialog>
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
    </AppShell>
  )
}
