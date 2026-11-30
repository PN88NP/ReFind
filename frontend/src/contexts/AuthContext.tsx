
import {
  createContext,
  useContext,
  useEffect,
  useState,
} from 'react'

import type { ReactNode } from 'react'
import type { Session, User } from '@supabase/supabase-js'

import { supabase } from '../lib/supabase'
import api from '../lib/api'

interface Profile {
  id: string
  full_name: string
  department: string | null
  semester: number | null
}

interface AuthContextValue {
  user: User | null
  session: Session | null
  profile: Profile | null
  role: string | null
  loading: boolean
  signOut: () => Promise<void>
  refreshProfile: () => Promise<void>
}

const AuthContext =
  createContext<AuthContextValue | null>(null)

export function AuthProvider({
  children,
}: {
  children: ReactNode
}) {
  const [session, setSession] =
    useState<Session | null>(null)

  const [profile, setProfile] =
    useState<Profile | null>(null)

  const [role, setRole] =
    useState<string | null>(null)

  const [initialized, setInitialized] =
    useState(false)

  const [loading, setLoading] = useState(true)

  const user = session?.user ?? null

  async function refreshProfile() {
    const response = await api.get('/auth/me')

    setProfile(response.data.profile)
    setRole(response.data.role)
  }

  useEffect(() => {
    let active = true

    supabase.auth.getSession().then(({ data }) => {
      if (active) {
        setSession(data.session)
        setInitialized(true)
      }
    })

    const { data: { subscription } } =
      supabase.auth.onAuthStateChange((_event, next) => {
        if (active) {
          setSession(next)
          setInitialized(true)
        }
      })

    return () => {
      active = false
      subscription.unsubscribe()
    }
  }, [])

  useEffect(() => {
    if (!initialized) return

    let active = true

    setLoading(true)
    setRole(null)
    setProfile(null)

    if (!session) {
      setLoading(false)
      return
    }

    api.get('/auth/me')
      .then(({ data }) => {
        if (active) {
          setProfile(data.profile)
          setRole(data.role)
        }
      })
      .catch(console.error)
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [session?.user.id, initialized])

  async function signOut() {
    const { error } = await supabase.auth.signOut()

    if (error) throw error

    setSession(null)
    setProfile(null)
    setRole(null)
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        session,
        profile,
        role,
        loading,
        signOut,
        refreshProfile,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)

  if (!context) {
    throw new Error('useAuth requires AuthProvider')
  }

  return context
}
