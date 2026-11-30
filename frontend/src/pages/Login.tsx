
import { useState } from 'react'
import type { FormEvent } from 'react'

import {
  Link,
  Navigate,
  useNavigate,
} from 'react-router-dom'

import {
  ScanSearch,
  Eye,
  EyeOff,
  ArrowRight,
  LoaderCircle,
} from 'lucide-react'

import { supabase } from '../lib/supabase'
import { getErrorMessage } from '../lib/api'
import { useAuth } from '../contexts/AuthContext'

import ThemeSelector from '../components/ui/ThemeSelector'

export default function Login() {
  const { user, loading: authLoading } = useAuth()
  const navigate = useNavigate()

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    setError('')
    setLoading(true)

    try {
      const { error } = await supabase.auth.signInWithPassword({
        email: email.trim(),
        password,
      })

      if (error) throw error

      navigate('/dashboard', { replace: true })
    } catch (error) {
      setError(getErrorMessage(error))
    } finally {
      setLoading(false)
    }
  }

  if (user && !authLoading) {
    return <Navigate to="/dashboard" replace />
  }

  return (
    <main className="min-h-screen px-5 py-6">

      <div className="flex justify-between
                      items-center flex-wrap gap-4">
        <Link to="/" className="font-bold text-xl">
          ReFind
        </Link>
        <ThemeSelector />
      </div>

      <div className="max-w-md mx-auto mt-16">

        <div className="card">

          <div className="inline-flex p-3 rounded-xl
                          bg-[var(--primary-soft)]
                          text-[var(--primary-text)]">
            <ScanSearch size={30} />
          </div>

          <h1 className="page-title mt-5">
            Welcome back
          </h1>

          <p className="page-description">
            Sign in to your ReFind account.
          </p>

          {error && (
            <div
              role="alert"
              className="border border-[var(--danger)]
                         text-[var(--danger)] rounded-lg
                         p-3 text-sm mt-5"
            >
              {error}
            </div>
          )}

          <form
            onSubmit={handleSubmit}
            className="space-y-5 mt-7"
          >

            <label className="block text-sm font-medium">
              Email address

              <input
                type="email"
                className="input mt-2"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                autoComplete="email"
                placeholder="you@example.com"
                required
              />
            </label>

            <label className="block text-sm font-medium">
              Password

              <div className="relative mt-2">

                <input
                  type={showPassword ? 'text' : 'password'}
                  className="input pr-12"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  autoComplete="current-password"
                  placeholder="Enter your password"
                  required
                />

                <button
                  type="button"
                  aria-label={showPassword
                    ? 'Hide password'
                    : 'Show password'}
                  className="absolute right-3 top-3.5 muted"
                  onClick={() => setShowPassword(!showPassword)}
                >
                  {showPassword
                    ? <EyeOff size={19} />
                    : <Eye size={19} />}
                </button>

              </div>
            </label>

            <button
              type="submit"
              disabled={loading}
              className="btn btn-primary w-full"
            >
              {loading
                ? <LoaderCircle size={18} className="animate-spin" />
                : <ArrowRight size={18} />}

              {loading ? 'Signing in...' : 'Sign in'}
            </button>

          </form>

          <p className="muted text-sm text-center mt-6">
            Don't have an account?{' '}

            <Link
              to="/register"
              className="font-semibold text-[var(--primary-text)]"
            >
              Create account
            </Link>
          </p>

        </div>
      </div>
    </main>
  )
}
