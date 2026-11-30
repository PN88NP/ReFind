
import { LoaderCircle } from 'lucide-react'

export default function Loading({
  message = 'Loading...',
}: {
  message?: string
}) {
  return (
    <div className="min-h-[250px] flex flex-col
                    items-center justify-center gap-3">
      <LoaderCircle
        size={30}
        className="animate-spin text-[var(--primary)]"
      />

      <p className="muted text-sm">{message}</p>
    </div>
  )
}
