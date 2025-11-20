interface AssignedBadgeProps {
  assigned: boolean
  className?: string
}

export function AssignedBadge({ assigned, className = '' }: AssignedBadgeProps) {
  if (!assigned) {
    return null
  }

  return (
    <span
      className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800 border border-green-200 ${className}`}
    >
      Assigned
    </span>
  )
}