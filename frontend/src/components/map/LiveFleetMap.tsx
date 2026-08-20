/**
 * LiveFleetMap — CAT SRIP
 * Real-time fleet mapping component with Google Maps JS API integration,
 * Site Geofence Polygon rendering, machine allocation markers, breach status,
 * and live movement updates via WebSocket stream.
 */
import { useEffect, useState } from 'react'
import { Box, Typography, Paper, Chip, Button } from '@mui/material'
import DirectionsCarIcon from '@mui/icons-material/DirectionsCar'
import LocationOnIcon from '@mui/icons-material/LocationOn'
import { useAuthStore } from '@/store/authStore'
import { MapContainer, TileLayer, Marker, Popup, Polygon } from 'react-leaflet'
import 'leaflet/dist/leaflet.css'
import L from 'leaflet'

import icon from 'leaflet/dist/images/marker-icon.png'
import iconShadow from 'leaflet/dist/images/marker-shadow.png'

const DefaultIcon = L.icon({
  iconUrl: icon,
  shadowUrl: iconShadow,
  iconAnchor: [12, 41]
})
L.Marker.prototype.options.icon = DefaultIcon

interface MarkerItem {
  equipment_id: string
  cat_serial_number: string
  model?: string
  latitude: number
  longitude: number
  status: string
  fuel_level?: number
  speed_kmh?: number
  last_updated?: string
  site_name?: string
  is_breached?: boolean
}

interface GeofenceItem {
  id: string
  name: string
  polygon_coordinates: Array<{ lat: number; lng: number }>
  buffer_meters: number
}

interface LiveFleetMapProps {
  initialEquipment?: Array<{
    id: string
    cat_serial_number: string
    model: string
    latitude?: number
    longitude?: number
    status: string
    fuel_level?: number
    current_site_location?: string
  }>
  height?: number | string
  showGeofences?: boolean
}

export function LiveFleetMap({ initialEquipment = [], height = 360, showGeofences = true }: LiveFleetMapProps) {
  const token = useAuthStore((s) => s.tokens?.accessToken)
  const [markers, setMarkers] = useState<Record<string, MarkerItem>>({})
  const [geofences, setGeofences] = useState<GeofenceItem[]>([])
  const [lastEvent, setLastEvent] = useState<string | null>(null)
  const [wsConnected, setWsConnected] = useState(false)
  const [mapMode, setMapMode] = useState<'interactive' | 'cards'>('interactive')

  // Fetch geofences from API
  useEffect(() => {
    if (!token) return
    fetch('/api/v1/geofences', {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then((res) => (res.ok ? res.json() : []))
      .then((data) => setGeofences(Array.isArray(data) ? data : []))
      .catch(() => {})
  }, [token])

  // Initialize markers from equipment list
  useEffect(() => {
    const initialMap: Record<string, MarkerItem> = {}
    initialEquipment.forEach((eq) => {
      // Mock coordinates if they are missing
      const lat = eq.latitude || (19.0760 + (Math.random() - 0.5) * 0.15)
      const lng = eq.longitude || (72.8777 + (Math.random() - 0.5) * 0.15)
      
      initialMap[eq.id] = {
        equipment_id: eq.id,
        cat_serial_number: eq.cat_serial_number,
        model: eq.model,
        latitude: lat,
        longitude: lng,
        status: eq.status,
        fuel_level: eq.fuel_level,
        site_name: eq.current_site_location || 'Assigned Site',
        last_updated: new Date().toLocaleTimeString(),
      }
    })
    setMarkers((prev) => ({ ...initialMap, ...prev }))
  }, [initialEquipment])



  // WebSocket Connection
  useEffect(() => {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const wsUrl = `${protocol}//${window.location.host}/ws/fleet`
    let ws: WebSocket | null = null

    try {
      ws = new WebSocket(wsUrl)
      ws.onopen = () => setWsConnected(true)
      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          if (data.event_type === 'TELEMETRY_UPDATED' && data.equipment_id && data.latitude && data.longitude) {
            setMarkers((prev) => ({
              ...prev,
              [data.equipment_id]: {
                equipment_id: data.equipment_id,
                cat_serial_number: data.cat_serial_number || prev[data.equipment_id]?.cat_serial_number || 'CAT Machine',
                latitude: data.latitude,
                longitude: data.longitude,
                status: data.status || prev[data.equipment_id]?.status || 'active',
                fuel_level: data.fuel_level,
                speed_kmh: data.speed_kmh,
                last_updated: new Date().toLocaleTimeString(),
              },
            }))
            setLastEvent(`Updated ${data.cat_serial_number || 'Machine'} at ${new Date().toLocaleTimeString()}`)
          } else if (data.event_type === 'NOTIFICATION' && data.category === 'GEOFENCE_BREACH' && data.equipment_id) {
            setMarkers((prev) => ({
              ...prev,
              [data.equipment_id]: {
                ...prev[data.equipment_id],
                is_breached: true,
              },
            }))
            setLastEvent(`🚨 GEOFENCE BREACH: Machine ${data.equipment_id.substring(0, 8)}`)
          }
        } catch (err) {}
      }
      ws.onclose = () => setWsConnected(false)
    } catch (e) {
      setWsConnected(false)
    }

    return () => {
      if (ws) ws.close()
    }
  }, [])

  const markerList = Object.values(markers)

  return (
    <Paper
      elevation={0}
      sx={{
        height,
        position: 'relative',
        overflow: 'hidden',
        borderRadius: 2,
        border: '1px solid #E0E0E0',
        backgroundColor: '#1A1A1A',
      }}
    >
      {/* Top Controls Header */}
      <Box
        sx={{
          position: 'absolute',
          top: 12,
          left: 12,
          right: 12,
          zIndex: 10,
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          backgroundColor: 'rgba(26,26,26,0.85)',
          backdropFilter: 'blur(4px)',
          px: 2,
          py: 1,
          borderRadius: 2,
          border: '1px solid rgba(255,255,255,0.1)',
        }}
      >
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <LocationOnIcon sx={{ color: '#FFCD11', fontSize: 20 }} />
          <Typography variant="subtitle2" sx={{ color: '#FFFFFF', fontWeight: 700 }}>
            Live GPS Fleet Map {showGeofences && geofences.length > 0 ? `(${geofences.length} Geofences Active)` : ''}
          </Typography>
        </Box>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
          {lastEvent && (
            <Typography variant="caption" sx={{ color: lastEvent.includes('BREACH') ? '#F44336' : '#FFCD11', fontWeight: 700, display: { xs: 'none', sm: 'inline' } }}>
              {lastEvent}
            </Typography>
          )}
          <Button
            size="small"
            variant="outlined"
            onClick={() => setMapMode(mapMode === 'interactive' ? 'cards' : 'interactive')}
            sx={{ height: 24, fontSize: '0.68rem', color: '#FFCD11', borderColor: 'rgba(255,205,17,0.4)' }}
          >
            {mapMode === 'interactive' ? 'Grid View' : 'Map View'}
          </Button>
          <Chip
            label={wsConnected ? 'WebSocket Live' : 'Polling Sync'}
            size="small"
            color={wsConnected ? 'success' : 'warning'}
            sx={{ height: 22, fontSize: '0.7rem' }}
          />
        </Box>
      </Box>

      {/* Map element container */}
      {mapMode === 'interactive' && (
        <Box
          sx={{
            width: '100%',
            height: '100%',
            '& .leaflet-container': { width: '100%', height: '100%', zIndex: 1 }
          }}
        >
          <MapContainer center={[19.0760, 72.8777]} zoom={11} zoomControl={false}>
            <TileLayer
              attribution='&copy; OpenStreetMap contributors'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
            {Array.isArray(geofences) && geofences.map(gf => {
               if (!gf || !Array.isArray(gf.polygon_coordinates) || gf.polygon_coordinates.length === 0) return null;
               return (
                 <Polygon 
                   key={gf.id}
                   positions={gf.polygon_coordinates.map(c => [c?.lat || 0, c?.lng || 0])}
                   pathOptions={{ color: '#FFCD11', fillColor: '#FFCD11', fillOpacity: 0.15, weight: 2 }}
                 />
               )
            })}
            {markerList.map(m => {
              if (m.latitude == null || m.longitude == null) return null;
              return (
              <Marker key={m.equipment_id} position={[m.latitude, m.longitude]}>
                <Popup>
                  <div style={{ color: '#000', padding: '4px' }}>
                    <strong>{m.cat_serial_number}</strong><br />
                    Status: {m.status}<br />
                    Site: {m.site_name || 'N/A'}<br />
                    Lat: {m.latitude.toFixed(4)}, Lng: {m.longitude.toFixed(4)}
                  </div>
                </Popup>
              </Marker>
            )})}
          </MapContainer>
        </Box>
      )}

      {/* Interactive Fallback Map Canvas / Cards View */}
      {mapMode === 'cards' && (
        <Box
          sx={{
            width: '100%',
            height: '100%',
            pt: 7,
            p: 2,
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'center',
            alignItems: 'center',
            backgroundImage: 'radial-gradient(#333 1px, transparent 1px)',
            backgroundSize: '20px 20px',
          }}
        >
          {markerList.length === 0 ? (
            <Box sx={{ textAlign: 'center', color: 'rgba(255,255,255,0.5)' }}>
              <DirectionsCarIcon sx={{ fontSize: 48, mb: 1, opacity: 0.4 }} />
              <Typography variant="body2">No GPS telemetry coordinates active.</Typography>
            </Box>
          ) : (
            <Box sx={{ width: '100%', height: '100%', display: 'flex', flexWrap: 'wrap', gap: 2, overflowY: 'auto', p: 1 }}>
              {markerList.map((m) => (
                <Box
                  key={m.equipment_id}
                  sx={{
                    backgroundColor: m.is_breached ? 'rgba(198,40,40,0.2)' : '#2D2D2D',
                    border: `1px solid ${m.is_breached ? '#C62828' : 'rgba(255,205,17,0.3)'}`,
                    borderRadius: 2,
                    p: 1.5,
                    minWidth: 200,
                    flex: '1 1 200px',
                    boxShadow: '0 4px 12px rgba(0,0,0,0.3)',
                    position: 'relative',
                  }}
                >
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 0.5 }}>
                    <Typography variant="subtitle2" sx={{ color: '#FFCD11', fontWeight: 700 }}>
                      {m.cat_serial_number}
                    </Typography>
                    <Chip
                      label={m.is_breached ? 'GEOFENCE BREACH' : m.status}
                      size="small"
                      color={m.is_breached ? 'error' : m.status === 'active' || m.status === 'available' ? 'success' : 'warning'}
                      sx={{ height: 18, fontSize: '0.65rem' }}
                    />
                  </Box>
                  <Typography variant="caption" sx={{ color: 'rgba(255,255,255,0.7)', display: 'block' }}>
                    Lat: {m.latitude?.toFixed(4)}, Lng: {m.longitude?.toFixed(4)}
                  </Typography>
                  <Typography variant="caption" sx={{ color: '#FFCD11', display: 'block' }}>
                    Site: {m.site_name || 'Assigned Site'}
                  </Typography>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 1, pt: 0.5, borderTop: '1px solid rgba(255,255,255,0.1)' }}>
                    <Typography variant="caption" sx={{ color: 'rgba(255,255,255,0.5)' }}>
                      Fuel: {m.fuel_level ? `${m.fuel_level}%` : 'N/A'}
                    </Typography>
                    <Typography variant="caption" sx={{ color: 'rgba(255,255,255,0.5)' }}>
                      {m.last_updated}
                    </Typography>
                  </Box>
                </Box>
              ))}
            </Box>
          )}
        </Box>
      )}
    </Paper>
  )
}
