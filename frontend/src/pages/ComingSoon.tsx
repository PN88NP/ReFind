
import { Construction } from 'lucide-react'
import { Link } from 'react-router-dom'

import ThemeSelector from '../components/ui/ThemeSelector'

export default function ComingSoon({
  title,
}: {
  title: string
}) {
  return (
    <div className="space-y-5">

      <h1 className="page-title">{title}</h1>

      <div className="card flex flex-col
                      items-center py-16 gap-4">

        <Construction
          size={40}
          className="text-[var(--primary-text)]"
        />

        <h2 className="font-semibold text-lg">
          Interface under development
        </h2>

        <p className="muted text-sm text-center">
          This page will be connected to the existing backend
          in the next development section.
        </p>

        <Link to="/dashboard" className="btn btn-secondary">
          Back to dashboard
        </Link>

      </div>

      {title === 'Settings' && (
        <div className="card">
          <h2 className="font-semibold mb-4">
            Appearance
          </h2>
          <ThemeSelector />
        </div>
      )}

    </div>
  )
}
