import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'

import { LoginPage } from '@/pages/LoginPage'
import { BusinessManagerDashboard } from '@/pages/BusinessManagerDashboard'
import { DealerDashboard } from '@/pages/DealerDashboard'
import { FieldOperatorDashboard } from '@/pages/FieldOperatorDashboard'
import { AnalystDashboard } from '@/pages/AnalystDashboard'
import { CustomerDashboard } from '@/pages/CustomerDashboard'
import { ProtectedRoute } from '@/components/layout/ProtectedRoute'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Public */}
        <Route path="/login" element={<LoginPage />} />

        {/* Protected — Business Manager */}
        <Route
          path="/dashboard/business-manager"
          element={
            <ProtectedRoute allowedRoles={['business_manager']}>
              <BusinessManagerDashboard />
            </ProtectedRoute>
          }
        />

        {/* Protected — Dealer */}
        <Route
          path="/dashboard/dealer"
          element={
            <ProtectedRoute allowedRoles={['dealer']}>
              <DealerDashboard />
            </ProtectedRoute>
          }
        />

        {/* Protected — Field Operator */}
        <Route
          path="/dashboard/field-operator"
          element={
            <ProtectedRoute allowedRoles={['field_operator']}>
              <FieldOperatorDashboard />
            </ProtectedRoute>
          }
        />

        {/* Protected — Analyst */}
        <Route
          path="/dashboard/analyst"
          element={
            <ProtectedRoute allowedRoles={['analyst']}>
              <AnalystDashboard />
            </ProtectedRoute>
          }
        />

        {/* Customer Portal */}
        <Route
          path="/dashboard/customer"
          element={
            <ProtectedRoute allowedRoles={['customer']}>
              <CustomerDashboard />
            </ProtectedRoute>
          }
        />

        {/* Root redirect */}
        <Route path="/" element={<Navigate to="/login" replace />} />

        {/* 404 fallback */}
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App
