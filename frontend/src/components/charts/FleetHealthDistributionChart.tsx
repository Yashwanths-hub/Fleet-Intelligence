/**
 * FleetHealthDistributionChart — Recharts Donut Pie Chart
 * Visualizes Excellent, Needs Maintenance, and Critical health bands.
 */
import { ResponsiveContainer, PieChart, Pie, Cell, Tooltip, Legend } from 'recharts'
import { Box } from '@mui/material'

interface FleetHealthDistributionChartProps {
  excellentCount?: number
  needsMaintCount?: number
  criticalCount?: number
  height?: number
}

export function FleetHealthDistributionChart({
  excellentCount = 14,
  needsMaintCount = 4,
  criticalCount = 1,
  height = 240,
}: FleetHealthDistributionChartProps) {
  const data = [
    { name: 'Excellent (85-100)', value: excellentCount, color: '#2E7D32' },
    { name: 'Needs Maintenance (50-84)', value: needsMaintCount, color: '#F59E0B' },
    { name: 'Critical Health (<50)', value: criticalCount, color: '#C62828' },
  ]

  return (
    <Box sx={{ width: '100%', height, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie
            data={data}
            cx="50%"
            cy="50%"
            innerRadius={55}
            outerRadius={80}
            paddingAngle={5}
            dataKey="value"
          >
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={entry.color} stroke="none" />
            ))}
          </Pie>
          <Tooltip
            contentStyle={{ backgroundColor: '#2D2D2D', border: '1px solid rgba(255,255,255,0.2)', borderRadius: 8, color: '#FFF' }}
          />
          <Legend wrapperStyle={{ fontSize: '0.75rem', color: '#FFF' }} />
        </PieChart>
      </ResponsiveContainer>
    </Box>
  )
}
