
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'

import {
  Package,
  ScanSearch,
  ShieldCheck,
  CheckCircle,
  ArrowRight,
  Plus,
  Search,
  Bell,
} from 'lucide-react'

import { useAuth } from '../contexts/AuthContext'
import api, { getErrorMessage } from '../lib/api'

import Loading from '../components/ui/Loading'
import ErrorState from '../components/ui/ErrorState'

interface RecentReport {
  id: string
  title: string
  report_type: 'lost' | 'found'
  category: string
  status: string
  item_date: string
  created_at: string
}

interface RecentNotification {
  id: string
  type: string
  title: string
  message: string
  is_read: boolean
  created_at: string
}

interface DashboardData {
  total_reports: number
  lost_reports: number
  found_reports: number
  active_reports: number
  recovered_reports: number
  potential_matches: number
  submitted_pending_claims: number
  received_pending_claims: number
  approved_claims: number
  unread_notifications: number
  recent_reports: RecentReport[]
  recent_notifications: RecentNotification[]
}

export default function Dashboard() {
  const { profile, user } = useAuth()

  const [data, setData] = useState<DashboardData | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)
  const [retry, setRetry] = useState(0)

  useEffect(() => {
    let active = true

    async function loadDashboard() {
      setLoading(true)
      setError('')

      try {
        const response = await api.get<DashboardData>(
          '/dashboard/student'
        )

        if (active) setData(response.data)
      } catch (error) {
        if (active) {
          setError(getErrorMessage(error))
        }
      } finally {
        if (active) setLoading(false)
      }
    }

    void loadDashboard()

    return () => {
      active = false
    }
  }, [retry])

  if (loading) {
    return <Loading message="Loading your dashboard..." />
  }

  if (error || !data) {
    return (
      <ErrorState
        message={error || 'Unable to load dashboard'}
        onRetry={() => setRetry((value) => value + 1)}
      />
    )
  }

  const name =
    profile?.full_name?.trim().split(' ')[0] ||
    user?.email?.split('@')[0] ||
    'Student'

  const stats = [
    {
      label: 'Active reports',
      value: data.active_reports,
      icon: Package,
      color: 'var(--primary-text)',
      path: '/my-reports',
    },
    {
      label: 'Potential matches',
      value: data.potential_matches,
      icon: ScanSearch,
      color: 'var(--primary-text)',
      path: '/matches',
    },
    {
      label: 'Pending claims',
      value:
        data.submitted_pending_claims +
        data.received_pending_claims,
      icon: ShieldCheck,
      color: 'var(--warning)',
      path: '/claims',
    },
    {
      label: 'Recovered reports',
      value: data.recovered_reports,
      icon: CheckCircle,
      color: 'var(--success)',
      path: '/my-reports',
    },
  ]

  return (
    <div className="space-y-7">

      <header>
        <h1 className="page-title">
          Welcome back, {name}!
        </h1>

        <p className="page-description">
          Find what matters. Recover what is yours.
        </p>
      </header>

      <section className="grid grid-cols-2
                          xl:grid-cols-4 gap-4">

        {stats.map(({ label, value, icon: Icon, color, path }) => (
          <Link to={path} className="card" key={label}>

            <div className="flex justify-between items-center">
              <Icon size={23} style={{ color }} />

              <ArrowRight size={16} className="muted" />
            </div>

            <p className="text-3xl font-bold mt-5">
              {value}
            </p>

            <p className="muted text-sm mt-2">
              {label}
            </p>

          </Link>
        ))}

      </section>

      <section className="grid sm:grid-cols-3 gap-3">

        <Link
          to="/report?type=lost"
          className="btn btn-primary"
        >
          <Plus size={18} />
          Report lost item
        </Link>

        <Link
          to="/report?type=found"
          className="btn btn-secondary"
        >
          <Package size={18} />
          Report found item
        </Link>

        <Link
          to="/search"
          className="btn btn-secondary"
        >
          <Search size={18} />
          Smart search
        </Link>

      </section>

      <div className="grid xl:grid-cols-2 gap-5">

        <section className="card">

          <div className="flex justify-between
                          items-center gap-3 mb-5">
            <h2 className="font-semibold text-lg">
              Recent reports
            </h2>

            <Link
              to="/my-reports"
              className="text-[var(--primary-text)] text-sm"
            >
              View all
            </Link>
          </div>

          {data.recent_reports.length === 0 ? (
            <p className="muted text-sm py-10 text-center">
              You haven't reported any items yet.
            </p>
          ) : (
            <div className="space-y-3">

              {data.recent_reports.map((report) => (
                <Link
                  to={`/reports/${report.id}`}
                  key={report.id}
                  className="flex items-center gap-3 p-3
                             rounded-xl border
                             border-[var(--border)]
                             hover:bg-[var(--surface-hover)]"
                >

                  <div className="rounded-lg p-3
                                  bg-[var(--surface-secondary)]">
                    <Package size={20} />
                  </div>

                  <div className="flex-1 min-w-0">

                    <h3 className="font-medium text-sm truncate">
                      {report.title}
                    </h3>

                    <p className="muted text-xs mt-1 capitalize">
                      {report.report_type} · {report.category}
                    </p>

                  </div>

                  <span
                    className="rounded-full px-2.5 py-1
                               bg-[var(--surface-secondary)]
                               text-xs capitalize"
                    style={{
                      color: report.status === 'recovered'
                        ? 'var(--success)'
                        : 'var(--muted)',
                    }}
                  >
                    {report.status.replaceAll('_', ' ')}
                  </span>

                </Link>
              ))}

            </div>
          )}

        </section>

        <section className="card">

          <div className="flex justify-between
                          items-center gap-3 mb-5">
            <h2 className="font-semibold text-lg">
              Recent notifications
            </h2>

            <Link
              to="/notifications"
              className="text-[var(--primary-text)] text-sm"
            >
              View all
            </Link>
          </div>

          {data.recent_notifications.length === 0 ? (
            <p className="muted text-sm py-10 text-center">
              You're all caught up!
            </p>
          ) : (
            <div className="space-y-3">

              {data.recent_notifications.map((notification) => (
                <Link
                  to="/notifications"
                  key={notification.id}
                  className="flex items-start gap-3 p-3
                             rounded-xl border
                             border-[var(--border)]"
                >

                  <Bell
                    size={19}
                    className="mt-1 text-[var(--primary-text)]
                               shrink-0"
                  />

                  <div className="flex-1 min-w-0">
                    <h3 className="font-medium text-sm">
                      {notification.title}
                    </h3>

                    <p className="muted text-xs mt-1">
                      {notification.message}
                    </p>

                    <p className="muted text-xs mt-2">
                      {new Date(
                        notification.created_at
                      ).toLocaleString()}
                    </p>
                  </div>

                  {!notification.is_read && (
                    <div className="w-2 h-2 rounded-full
                                    bg-[var(--primary)]
                                    mt-2 shrink-0" />
                  )}

                </Link>
              ))}

            </div>
          )}

        </section>

      </div>

    </div>
  )
}
