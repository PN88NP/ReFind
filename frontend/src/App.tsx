
import {
  Routes,
  Route,
  Navigate,
} from 'react-router-dom'

import AppLayout from './components/layout/AppLayout'
import ProtectedRoute from './components/layout/ProtectedRoute'

import Landing from './pages/Landing'
import Login from './pages/Login'
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import ComingSoon from './pages/ComingSoon'

export default function App() {
  return (
    <Routes>

      {/* Public routes */}

      <Route path="/" element={<Landing />} />

      <Route path="/login" element={<Login />} />

      <Route path="/register" element={<Register />} />

      {/* Authenticated routes */}

      <Route element={<ProtectedRoute />}>

        <Route element={<AppLayout />}>

          <Route
            path="/dashboard"
            element={<Dashboard />}
          />

          <Route
            path="/browse"
            element={<ComingSoon title="Browse items" />}
          />

          <Route
            path="/report"
            element={<ComingSoon title="Report an item" />}
          />

          <Route
            path="/my-reports"
            element={<ComingSoon title="My reports" />}
          />

          <Route
            path="/reports/:reportId"
            element={<ComingSoon title="Report details" />}
          />

          <Route
            path="/search"
            element={<ComingSoon title="Smart search" />}
          />

          <Route
            path="/matches"
            element={<ComingSoon title="Potential matches" />}
          />

          <Route
            path="/claims"
            element={<ComingSoon title="Ownership claims" />}
          />

          <Route
            path="/messages"
            element={<ComingSoon title="Private messages" />}
          />

          <Route
            path="/notifications"
            element={<ComingSoon title="Notifications" />}
          />

          <Route
            path="/settings"
            element={<ComingSoon title="Settings" />}
          />

          {/* Administrator routes */}

          <Route element={<ProtectedRoute adminOnly />}>

            <Route
              path="/admin"
              element={<ComingSoon title="Administration" />}
            />

          </Route>

        </Route>

      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />

    </Routes>
  )
}
