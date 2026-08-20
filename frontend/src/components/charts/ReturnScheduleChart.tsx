/**
 * ReturnScheduleChart — Recharts Bar Chart
 * Visualizes machine return schedule per site/day.
 */
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend } from 'recharts'
import { Box } from '@mui/material'

const DEFAULT_DATA = [
  { day: 'Mon', returns: 2, dispatches: 4 },
  { day: 'Tue', returns: 1, dispatches: 3 },
  { day: 'Wed', returns: 5, dispatches: 2 },
  { day: 'Thu', returns: 3, dispatches: 5 },
  { day: 'Fri', returns: 6, dispatches: 1 },
  { day: 'Sat', returns: 2, dispatches: 0 },
]

export function ReturnScheduleChart({ height = 220 }: { height?: number }) {
  return (
    <Box sx={{ width: '100%', height }}>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={DEFAULT_DATA} margin={{ top: 10, right: 20, left: -10, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
          <XAxis dataKey="day" stroke="rgba(255,255,255,0.6)" fontSize={12} />
          <YAxis stroke="rgba(255,255,255,0.6)" fontSize={12} />
          <Tooltip contentStyle={{ backgroundColor: '#2D2D2D', border: '1px solid #FFCD11', borderRadius: 8, color: '#FFF' }} />
          <Legend wrapperStyle={{ color: '#FFF', fontSize: '0.75rem' }} />
          <Bar dataKey="returns" name="Rental Returns" fill="#F59E0B" radius={[4, 4, 0, 0]} />
          <Bar dataKey="dispatches" name="Site Dispatches" fill="#2E7D32" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </Box>
  )
}
