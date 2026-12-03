import { Navigate, Outlet, Route, Routes } from 'react-router-dom'
import { AppLayout } from '../components/AppLayout'
import { CameraPage } from '../pages/CameraPage'
import { DashboardPage } from '../pages/DashboardPage'
import { DefectsPage } from '../pages/DefectsPage'
import { InspectionPage } from '../pages/InspectionPage'
import { LoginPage } from '../pages/LoginPage'
import { ProjectDetailPage } from '../pages/ProjectDetailPage'
import { ProjectsPage } from '../pages/ProjectsPage'
import { ReportsPage } from '../pages/ReportsPage'
import { SettingsPage } from '../pages/SettingsPage'
import { isAuthenticated } from '../lib/api'

function ProtectedRoute() {
  return isAuthenticated() ? <Outlet /> : <Navigate to="/login" replace />
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />

      <Route element={<ProtectedRoute />}>
        <Route element={<AppLayout />}>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/projekte" element={<ProjectsPage />} />
          <Route path="/projekte/:id" element={<ProjectDetailPage />} />
          <Route path="/inspektion" element={<InspectionPage />} />
          <Route path="/kamera" element={<CameraPage />} />
          <Route path="/maengel" element={<DefectsPage />} />
          <Route path="/berichte" element={<ReportsPage />} />
          <Route path="/einstellungen" element={<SettingsPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Route>
    </Routes>
  )
}
