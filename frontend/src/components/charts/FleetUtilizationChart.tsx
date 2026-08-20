/**
 * FleetUtilizationChart — Recharts Area & Line Chart
 * Displays Fleet Utilization (%) and Idle Hours trend over time.
 */
import {
  ResponsiveContainer, AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, Legend
} from 'recharts'
import { Box } from '@mui/material'

const DEFAULT_DATA = [
  { day: 'Mon', utilization: 68, idleHours: 42, activeMachines: 12 },
  { day: 'Tue', utilization: 74, idleHours: 35, activeMachines: 14 },
  { day: 'Wed', utilization: 82, idleHours: 28, activeMachines: 16 },
  { day: 'Thu', utilization: 78, idleHours: 31, activeMachines: 15 },
  { day: 'Fri', utilization: 85, idleHours: 22, activeMachines: 17 },
  { day: 'Sat', utilization: 90, idleHours: 18, activeMachines: 18 },
  { day: 'Sun', utilization: 88, idleHours: 20, activeMachines: 17 },
]

export function FleetUtilizationChart({ height = 260 }: { height?: number }) {
  return (
    <Box sx={{ width: '100%', height }}>
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={DEFAULT_DATA} margin={{ top: 10, right: 20, left: -10, bottom: 0 }}>
          <defs>
            <linearGradient id="utilGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#FFCD11" stopOpacity={0.8} />
              <stop offset="95%" stopColor="#FFCD11" stopOpacity={0.0} />
            </linearGradient>
            <linearGradient id="idleGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#F59E0B" stopOpacity={0.6} />
              <stop offset="95%" stopColor="#F59E0B" stopOpacity={0.0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
          <XAxis dataKey="day" stroke="rgba(255,255,255,0.6)" fontSize={12} />
          <YAxis stroke="rgba(255,255,255,0.6)" fontSize={12} unit="%" />
          <Tooltip
            contentStyle={{ backgroundColor: '#2D2D2D', border: '1px solid #FFCD11', borderRadius: 8, color: '#FFF' }}
          />
          <Legend wrapperStyle={{ color: '#FFF', fontSize: '0.8rem' }} />
          <Area type="monotone" dataKey="utilization" name="Utilization Rate (%)" stroke="#FFCD11" fillOpacity={1} fill="url(#utilGrad)" />
          <Area type="monotone" dataKey="idleHours" name="Idle Hours" stroke="#F59E0B" fillOpacity={1} fill="url(#idleGrad)" />
        </AreaChart>
      </ResponsiveContainer>
    </Box>
  )
}
