
import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../../contexts/AuthContext'
import Loading from '../ui/Loading'
import ErrorState from '../ui/ErrorState'

export default function ProtectedRoute({
  adminOnly = false,
}: {
  adminOnly?: boolean
}) {
  const { user, role, loading } = useAuth()
  const location = useLocation()

  if (loading) {
    return <Loading message="Verifying your account..." />
  }

  if (!user) {
    return (
      <Navigate
        to="/login"
        state={{ from: location.pathname }}
        replace
      />
    )
  }

  if (!role) {
    return (
      <ErrorState
        message="Unable to verify your account. Check the backend connection."
        onRetry={() => window.location.reload()}
      />
    )
  }

  if (adminOnly && role !== 'admin') {
    return <Navigate to="/dashboard" replace />
  }

  return <Outlet />
}
