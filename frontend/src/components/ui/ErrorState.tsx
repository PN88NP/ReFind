
import { AlertCircle, RefreshCw } from 'lucide-react'

export default function ErrorState({
  message,
  onRetry,
}: {
  message: string
  onRetry?: () => void
}) {
  return (
    <div className="card text-center py-12">
      <AlertCircle
        size={35}
        className="mx-auto text-[var(--danger)] mb-4"
      />

      <h2 className="font-semibold">
        Something went wrong
      </h2>

      <p className="muted text-sm mt-2 mb-5">
        {message}
      </p>

      {onRetry && (
        <button
          className="btn btn-secondary"
          onClick={onRetry}
        >
          <RefreshCw size={16} />
          Try again
        </button>
      )}
    </div>
  )
}
