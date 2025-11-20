import type { TicketStatus } from '~/types/urgency-board'

interface StatusBadgeProps {
  status: TicketStatus
  className?: string
}

const statusStyles: Record<TicketStatus, string> = {
  OPEN: 'bg-blue-100 text-blue-800 border-blue-200',
  HIGH: 'bg-orange-100 text-orange-800 border-orange-200',
  CRITICAL: 'bg-red-100 text-red-800 border-red-200',
  RESOLVED: 'bg-green-100 text-green-800 border-green-200',
  ESCALATED: 'bg-purple-100 text-purple-800 border-purple-200',
  DESCALATED: 'bg-teal-100 text-teal-800 border-teal-200',
  CLOSED: 'bg-gray-100 text-gray-800 border-gray-200',
}

const statusLabels: Record<TicketStatus, string> = {
  OPEN: 'Open',
  HIGH: 'High Priority',
  CRITICAL: 'Critical',
  RESOLVED: 'Resolved',
  ESCALATED: 'Escalated',
  DESCALATED: 'Descalated',
  CLOSED: 'Closed',
}

export function StatusBadge({ status, className = '' }: StatusBadgeProps) {
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${statusStyles[status]} ${className}`}
    >
      {statusLabels[status]}
    </span>
  )
}