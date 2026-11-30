
import { useEffect, useState } from 'react'

import {
  Link,
  NavLink,
  Outlet,
  useNavigate,
  useLocation,
} from 'react-router-dom'

import {
  ScanSearch,
  LayoutDashboard,
  PackageSearch,
  PackagePlus,
  Package,
  Search,
  ShieldCheck,
  MessageSquare,
  Bell,
  Settings,
  LogOut,
  Menu,
  X,
} from 'lucide-react'

import { useAuth } from '../../contexts/AuthContext'
import api, { getErrorMessage } from '../../lib/api'

const navigation = [
  { name: 'Overview', path: '/dashboard', icon: LayoutDashboard },
  { name: 'Browse items', path: '/browse', icon: PackageSearch },
  { name: 'Report item', path: '/report', icon: PackagePlus },
  { name: 'My reports', path: '/my-reports', icon: Package },
  { name: 'Smart search', path: '/search', icon: Search },
  { name: 'Matches', path: '/matches', icon: ScanSearch },
  { name: 'Claims', path: '/claims', icon: ShieldCheck },
  { name: 'Messages', path: '/messages', icon: MessageSquare },
  { name: 'Notifications', path: '/notifications', icon: Bell },
  { name: 'Settings', path: '/settings', icon: Settings },
]

export default function AppLayout() {
  const { user, profile, role, signOut } = useAuth()

  const navigate = useNavigate()
  const location = useLocation()

  const [mobileOpen, setMobileOpen] = useState(false)
  const [unread, setUnread] = useState(0)
  const [loggingOut, setLoggingOut] = useState(false)
  const [error, setError] = useState('')

  const displayName =
    profile?.full_name?.trim() ||
    user?.email?.split('@')[0] ||
    'Student'

  useEffect(() => {
    let active = true

    async function fetchUnread() {
      try {
        const { data } = await api.get(
          '/notifications/unread-count'
        )

        if (active) {
          setUnread(data.unread_count)
        }
      } catch {
        // Notification counter should not block navigation.
      }
    }

    void fetchUnread()

    const interval = window.setInterval(fetchUnread, 15000)

    return () => {
      active = false
      window.clearInterval(interval)
    }
  }, [user?.id, location.pathname])

  async function handleLogout() {
    setLoggingOut(true)
    setError('')

    try {
      await signOut()
      navigate('/login', { replace: true })
    } catch (error) {
      setError(getErrorMessage(error))
    } finally {
      setLoggingOut(false)
    }
  }

  return (
    <div className="min-h-screen">

      {mobileOpen && (
        <button
          aria-label="Close navigation"
          className="fixed inset-0 bg-black/50
                     z-40 lg:hidden"
          onClick={() => setMobileOpen(false)}
        />
      )}

      <aside
        className={`
          fixed inset-y-0 left-0 z-50
          w-64 flex flex-col
          bg-[var(--surface)]
          border-r border-[var(--border)]
          transition-transform
          lg:translate-x-0
          ${mobileOpen
            ? 'translate-x-0'
            : '-translate-x-full'}
        `}
      >

        <div className="flex items-center justify-between
                        px-5 py-6">

          <Link
            to="/dashboard"
            onClick={() => setMobileOpen(false)}
            className="flex items-center gap-3"
          >
            <div className="bg-[var(--primary)] text-white
                            rounded-xl p-2.5">
              <ScanSearch size={24} />
            </div>

            <div>
              <h1 className="text-xl font-bold">ReFind</h1>
              <p className="muted text-xs">
                Campus lost & found
              </p>
            </div>
          </Link>

          <button
            aria-label="Close sidebar"
            className="lg:hidden"
            onClick={() => setMobileOpen(false)}
          >
            <X size={20} />
          </button>

        </div>

        <nav className="flex-1 overflow-y-auto px-3 py-2">

          <p className="muted text-xs font-semibold
                        tracking-wider px-3 mb-3">
            WORKSPACE
          </p>

          {navigation.map(({ name, path, icon: Icon }) => (
            <NavLink
              key={path}
              to={path}
              onClick={() => setMobileOpen(false)}
              className={({ isActive }) => `
                flex items-center gap-3 rounded-lg
                px-3 py-3 mb-1 text-sm font-medium
                ${isActive
                  ? 'bg-[var(--primary-soft)] text-[var(--primary-text)]'
                  : 'text-[var(--muted)] hover:bg-[var(--surface-hover)]'}
              `}
            >
              <Icon size={19} />
              <span className="flex-1">{name}</span>

              {path === '/notifications' && unread > 0 && (
                <span className="rounded-full
                                 bg-[var(--primary)]
                                 text-white px-2 py-0.5 text-xs">
                  {unread > 99 ? '99+' : unread}
                </span>
              )}
            </NavLink>
          ))}

          {role === 'admin' && (
            <div className="mt-5">

              <p className="muted text-xs font-semibold
                            px-3 mb-3 tracking-wider">
                ADMINISTRATION
              </p>

              <NavLink
                to="/admin"
                onClick={() => setMobileOpen(false)}
                className={({ isActive }) => `
                  flex items-center gap-3 rounded-lg
                  px-3 py-3 text-sm font-medium
                  ${isActive
                    ? 'bg-[var(--primary-soft)] text-[var(--primary-text)]'
                    : 'text-[var(--muted)]'}
                `}
              >
                <ShieldCheck size={19} />
                Admin dashboard
              </NavLink>

            </div>
          )}

        </nav>

        <div className="border-t border-[var(--border)] p-4">

          <div className="flex items-center gap-3 mb-4">
            <div className="w-10 h-10 flex items-center
                            justify-center rounded-full
                            bg-[var(--primary-soft)]
                            text-[var(--primary-text)]
                            font-bold shrink-0">
              {displayName.charAt(0).toUpperCase()}
            </div>

            <div className="min-w-0">
              <p className="font-medium text-sm truncate">
                {displayName}
              </p>

              <p className="muted text-xs capitalize">
                {role}
              </p>
            </div>
          </div>

          {error && (
            <p className="text-[var(--danger)] text-xs mb-2">
              {error}
            </p>
          )}

          <button
            onClick={handleLogout}
            disabled={loggingOut}
            className="btn btn-secondary w-full"
          >
            <LogOut size={17} />
            {loggingOut ? 'Signing out...' : 'Sign out'}
          </button>

        </div>

      </aside>

      <div className="lg:ml-64">

        <header className="sticky top-0 z-30
                           bg-[var(--surface)]
                           border-b border-[var(--border)]
                           flex items-center gap-4
                           px-4 md:px-7 h-[70px]">

          <button
            className="lg:hidden"
            aria-label="Open navigation"
            onClick={() => setMobileOpen(true)}
          >
            <Menu size={24} />
          </button>

          <Link
            to="/search"
            className="flex items-center gap-3
                       rounded-xl px-4 py-2.5
                       bg-[var(--surface-secondary)]
                       muted text-sm max-w-md flex-1"
          >
            <Search size={18} />
            <span className="truncate">
              Search for an item...
            </span>
          </Link>

          <div className="flex items-center gap-4 ml-auto">

            <Link
              to="/notifications"
              aria-label="Notifications"
              className="relative muted"
            >
              <Bell size={22} />

              {unread > 0 && (
                <span className="absolute -right-2 -top-2
                                 rounded-full text-white
                                 bg-[var(--primary)]
                                 text-[10px] px-1.5 py-0.5">
                  {unread > 99 ? '99+' : unread}
                </span>
              )}
            </Link>

            <Link
              to="/settings"
              aria-label="Account settings"
              className="w-9 h-9 rounded-full
                         flex items-center justify-center
                         bg-[var(--primary-soft)]
                         text-[var(--primary-text)]
                         font-semibold"
            >
              {displayName.charAt(0).toUpperCase()}
            </Link>

          </div>

        </header>

        <main className="p-4 md:p-7 max-w-[1500px] mx-auto">
          <Outlet />
        </main>

      </div>
    </div>
  )
}
