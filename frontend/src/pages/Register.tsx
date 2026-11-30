
import { useState } from 'react'
import type { FormEvent } from 'react'

import { Link, useNavigate } from 'react-router-dom'

import {
  UserPlus,
  MailCheck,
  LoaderCircle,
} from 'lucide-react'

import { supabase } from '../lib/supabase'
import { getErrorMessage } from '../lib/api'

import ThemeSelector from '../components/ui/ThemeSelector'

export default function Register() {
  const navigate = useNavigate()

  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirm, setConfirm] = useState('')

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState(false)

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    setError('')

    if (name.trim().length < 2) {
      setError('Please enter your full name.')
      return
    }

    if (password !== confirm) {
      setError('Passwords do not match.')
      return
    }

    if (password.length < 8) {
      setError('Password must contain at least 8 characters.')
      return
    }

    setLoading(true)

    try {
      const { data, error } = await supabase.auth.signUp({
        email: email.trim(),
        password,

        options: {
          data: {
            full_name: name.trim(),
          },
          emailRedirectTo: `${window.location.origin}/login`,
        },
      })

      if (error) throw error

      if (data.session) {
        navigate('/dashboard', { replace: true })
      } else {
        setSuccess(true)
      }
    } catch (error) {
      setError(getErrorMessage(error))
    } finally {
      setLoading(false)
    }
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

      <div className="max-w-md mx-auto mt-10">

        <div className="card">

          {success ? (
            <div className="text-center py-8">

              <MailCheck
                size={45}
                className="mx-auto text-[var(--success)]"
              />

              <h1 className="page-title mt-5">
                Check your email
              </h1>

              <p className="muted mt-4 text-sm leading-relaxed">
                Check your inbox for a confirmation link,
                verify your email and then sign in.
              </p>

              <Link
                to="/login"
                className="btn btn-primary mt-6"
              >
                Back to login
              </Link>

            </div>
          ) : (
            <>
              <UserPlus
                size={32}
                className="text-[var(--primary-text)]"
              />

              <h1 className="page-title mt-5">
                Create your account
              </h1>

              <p className="page-description">
                Join your campus lost and found community.
              </p>

              {error && (
                <p
                  role="alert"
                  className="text-[var(--danger)]
                             text-sm mt-4"
                >
                  {error}
                </p>
              )}

              <form
                onSubmit={handleSubmit}
                className="space-y-4 mt-6"
              >

                <label className="block text-sm font-medium">
                  Full name
                  <input
                    className="input mt-2"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    maxLength={100}
                    required
                  />
                </label>

                <label className="block text-sm font-medium">
                  Email address
                  <input
                    type="email"
                    className="input mt-2"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    autoComplete="email"
                    required
                  />
                </label>

                <label className="block text-sm font-medium">
                  Password
                  <input
                    type="password"
                    className="input mt-2"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    autoComplete="new-password"
                    minLength={8}
                    required
                  />
                </label>

                <label className="block text-sm font-medium">
                  Confirm password
                  <input
                    type="password"
                    className="input mt-2"
                    value={confirm}
                    onChange={(e) => setConfirm(e.target.value)}
                    autoComplete="new-password"
                    required
                  />
                </label>

                <button
                  type="submit"
                  disabled={loading}
                  className="btn btn-primary w-full"
                >
                  {loading && (
                    <LoaderCircle
                      size={18}
                      className="animate-spin"
                    />
                  )}

                  {loading
                    ? 'Creating account...'
                    : 'Create account'}
                </button>

              </form>

              <p className="muted text-sm text-center mt-6">
                Already registered?{' '}

                <Link
                  to="/login"
                  className="text-[var(--primary-text)]
                             font-semibold"
                >
                  Sign in
                </Link>
              </p>
            </>
          )}

        </div>
      </div>
    </main>
  )
}
