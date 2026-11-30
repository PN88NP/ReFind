
import {
  createContext,
  useContext,
  useEffect,
  useState,
} from 'react'

import type { ReactNode } from 'react'

export type Theme = 'light' | 'dim' | 'dark' | 'system'

interface ThemeContextValue {
  theme: Theme
  setTheme: (theme: Theme) => void
}

const ThemeContext =
  createContext<ThemeContextValue | null>(null)

const validThemes: Theme[] = [
  'light',
  'dim',
  'dark',
  'system',
]

export function ThemeProvider({
  children,
}: {
  children: ReactNode
}) {
  const [theme, setTheme] = useState<Theme>(() => {
    const saved = localStorage.getItem('refind-theme')

    return validThemes.includes(saved as Theme)
      ? (saved as Theme)
      : 'system'
  })

  useEffect(() => {
    const media = window.matchMedia(
      '(prefers-color-scheme: dark)'
    )

    function applyTheme() {
      const resolved =
        theme === 'system'
          ? media.matches
            ? 'dark'
            : 'light'
          : theme

      document.documentElement.dataset.theme = resolved

      localStorage.setItem('refind-theme', theme)
    }

    applyTheme()

    media.addEventListener('change', applyTheme)

    return () => {
      media.removeEventListener('change', applyTheme)
    }
  }, [theme])

  return (
    <ThemeContext.Provider value={{ theme, setTheme }}>
      {children}
    </ThemeContext.Provider>
  )
}

export function useTheme() {
  const context = useContext(ThemeContext)

  if (!context) {
    throw new Error('useTheme requires ThemeProvider')
  }

  return context
}
