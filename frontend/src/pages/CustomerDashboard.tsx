/**
 * Customer Dashboard — CAT SRIP (Add-on Module 1)
 * Displays Customer's active rentals, rental history, invoices, extension requests, and PDF report exports.
 */
import { useState, useEffect } from 'react'
import {
  Box, Typography, Card, CardContent, Chip, Button, Table, TableHead, TableRow, TableCell, TableBody, Alert,
} from '@mui/material'
import Grid from '@mui/material/Grid2'
import PictureAsPdfIcon from '@mui/icons-material/PictureAsPdf'
import VerifiedIcon from '@mui/icons-material/Verified'
import { AppShell } from '@/components/layout/AppShell'
import { useAuthStore } from '@/store/authStore'

export function CustomerDashboard() {
  const token = useAuthStore((s) => s.tokens?.accessToken)
  const [customerData, setCustomerData] = useState<any>(null)
  const [downloadingPdf, setDownloadingPdf] = useState(false)

  const loadCustomerPortal = async () => {
    if (!token) return
    try {
      const res = await fetch('/api/v1/customers/portal/me', {
        headers: { Authorization: `Bearer ${token}` },
      })
      if (res.ok) {
        setCustomerData(await res.json())
      }
    } catch (e) {}
  }

  useEffect(() => {
    loadCustomerPortal()
  }, [token])

  const handleDownloadReport = async (reportType: string) => {
    setDownloadingPdf(true)
    try {
      const res = await fetch(`/api/v1/reports/pdf?report_type=${reportType}`, {
        headers: { Authorization: `Bearer ${token}` },
      })
      if (res.ok) {
        const blob = await res.blob()
        const url = window.URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = `CAT_SRIP_${reportType}_Report.pdf`
        a.click()
      }
    } catch (e) {
      alert('Error downloading report')
    } finally {
      setDownloadingPdf(false)
    }
  }

  return (
    <AppShell title="Customer Portal">
      {/* Account Verification Status */}
      <Box sx={{ mb: 3 }}>
        <Alert
          severity="success"
          icon={<VerifiedIcon />}
          sx={{ borderRadius: 2 }}
          action={
            <Button
              variant="contained"
              size="small"
              startIcon={<PictureAsPdfIcon />}
              onClick={() => handleDownloadReport('RENTAL_SUMMARY')}
              disabled={downloadingPdf}
              sx={{ backgroundColor: '#FFCD11', color: '#1A1A1A' }}
            >
              Download PDF Report
            </Button>
          }
        >
          <strong>Account Linked & Verified:</strong> {customerData?.company_name || 'Customer Account'} ({customerData?.registration_status || 'ACCOUNT_CREATED'})
        </Alert>
      </Box>

      {/* KPI Cards */}
      <Grid container spacing={2.5} sx={{ mb: 4 }}>
        <Grid size={{ xs: 12, md: 4 }}>
          <Card>
            <CardContent>
              <Typography variant="overline" color="text.secondary">Active Rentals</Typography>
              <Typography variant="h3" sx={{ fontWeight: 800, color: '#1976D2' }}>
                {customerData?.active_rentals?.length ?? 0}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid size={{ xs: 12, md: 4 }}>
          <Card>
            <CardContent>
              <Typography variant="overline" color="text.secondary">Total Fleet Orders</Typography>
              <Typography variant="h3" sx={{ fontWeight: 800, color: '#2E7D32' }}>
                {customerData?.total_rentals_count ?? 0}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid size={{ xs: 12, md: 4 }}>
          <Card>
            <CardContent>
              <Typography variant="overline" color="text.secondary">Invoices & Reports</Typography>
              <Typography variant="h3" sx={{ fontWeight: 800, color: '#FFCD11' }}>
                PDF
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Active Rentals Table */}
      <Card sx={{ mb: 4 }}>
        <CardContent>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
            <Typography variant="h6" sx={{ fontWeight: 700 }}>Your Active Equipment Rentals</Typography>
            <Chip label="Live Auto-linked" color="primary" size="small" />
          </Box>

          {!customerData?.active_rentals || customerData.active_rentals.length === 0 ? (
            <Typography variant="body2" color="text.secondary" align="center" sx={{ py: 3 }}>
              No active equipment rentals linked to your account.
            </Typography>
          ) : (
            <Table size="small">
              <TableHead>
                <TableRow>
                  <TableCell>Rental Code</TableCell>
                  <TableCell>Site Location</TableCell>
                  <TableCell>Dates</TableCell>
                  <TableCell>Status</TableCell>
                  <TableCell align="right">Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {customerData.active_rentals.map((r: any) => (
                  <TableRow key={r.id}>
                    <TableCell><strong>{r.rental_code}</strong></TableCell>
                    <TableCell>{r.site_location}</TableCell>
                    <TableCell>{new Date(r.start_date).toLocaleDateString()} - {new Date(r.end_date).toLocaleDateString()}</TableCell>
                    <TableCell><Chip label={r.status} size="small" color="primary" /></TableCell>
                    <TableCell align="right">
                      <Button size="small" variant="outlined" startIcon={<PictureAsPdfIcon />} onClick={() => handleDownloadReport('EQUIPMENT_UTILIZATION')}>
                        Export PDF
                      </Button>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </AppShell>
  )
}
