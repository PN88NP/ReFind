
import { Sun, Moon, Sunset, Monitor } from 'lucide-react'

import {
  useTheme,
  type Theme,
} from '../../contexts/ThemeContext'

const themes = [
  { value: 'light', label: 'Light', icon: Sun },
  { value: 'dim', label: 'Dim', icon: Sunset },
  { value: 'dark', label: 'Dark', icon: Moon },
  { value: 'system', label: 'System', icon: Monitor },
] as const

export default function ThemeSelector() {
  const { theme, setTheme } = useTheme()

  return (
    <div className="flex flex-wrap gap-1 rounded-xl
                    border border-[var(--border)] p-1">

      {themes.map(({ value, label, icon: Icon }) => (
        <button
          key={value}
          title={label}
          aria-label={`${label} theme`}
          aria-pressed={theme === value}
          onClick={() => setTheme(value as Theme)}
          className="flex items-center gap-2
                     rounded-lg px-3 py-2 text-sm"
          style={{
            background:
              theme === value
                ? 'var(--primary-soft)'
                : 'transparent',

            color:
              theme === value
                ? 'var(--primary-text)'
                : 'var(--muted)',
          }}
        >
          <Icon size={16} />
          <span>{label}</span>
        </button>
      ))}
    </div>
  )
}
