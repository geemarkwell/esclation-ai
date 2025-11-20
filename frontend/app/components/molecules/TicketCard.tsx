import type { Ticket } from '~/types/urgency-board'
import { PriorityBadge } from '~/components/atoms/PriorityBadge'
import { StatusBadge } from '~/components/atoms/StatusBadge'
import { AssignedBadge } from '~/components/atoms/AssignedBadge'
import { Button } from '~/components/atoms/Button'

interface TicketCardProps {
  ticket: Ticket
  onResolve?: (ticket: Ticket) => void
  onEdit?: (ticket: Ticket) => void
  onDelete?: (ticket: Ticket) => void
  showActions?: boolean
  className?: string
}

export function TicketCard({
  ticket,
  onResolve,
  onEdit,
  onDelete,
  showActions = true,
  className = '',
}: TicketCardProps) {
  const getTicketAge = (createdAt: string) => {
    const now = new Date()
    const diffMinutes = Math.floor((now.getTime() - new Date(createdAt).getTime()) / (1000 * 60))

    if (diffMinutes < 60) {
      return `${diffMinutes}m ago`
    } else if (diffMinutes < 1440) {
      const hours = Math.floor(diffMinutes / 60)
      return `${hours}h ago`
    } else {
      const days = Math.floor(diffMinutes / 1440)
      return `${days}d ago`
    }
  }

  return (
    <div className={`bg-white rounded-lg border border-gray-200 shadow-sm p-4 hover:shadow-md transition-shadow ${className}`}>
      <div className="flex items-start justify-between mb-3 gap-3">
        <h3 className="text-sm font-medium text-gray-900 line-clamp-2 flex-1 min-w-0">
          {ticket.title}
        </h3>
        <div className="flex flex-col items-end gap-1 flex-shrink-0">
          <PriorityBadge priority={ticket.priority} />
          <StatusBadge status={ticket.status} />
          <AssignedBadge assigned={ticket.assigned} />
        </div>
      </div>

      <p className="text-sm text-gray-600 mb-4 line-clamp-3 leading-relaxed">
        {ticket.description}
      </p>

      <div className="flex items-start justify-between text-xs text-gray-500 mb-4 gap-2">
        <div className="flex flex-col gap-1 min-w-0 flex-1">
          <span className="font-medium truncate">
            <span className="text-gray-400">Category:</span> {ticket.category}
          </span>
          <span className="font-medium truncate">
            <span className="text-gray-400">Team:</span> {ticket.team}
          </span>
        </div>
        <span className="text-xs text-gray-400 whitespace-nowrap flex-shrink-0">
          {getTicketAge(ticket.created_at)}
        </span>
      </div>


      {showActions && (
        <div className="space-y-3">
          {ticket.status !== 'RESOLVED' && ticket.status !== 'CLOSED' && onResolve && (
            <div className="flex">
              <Button
                size="sm"
                variant="primary"
                onClick={() => onResolve(ticket)}
                className="w-full"
              >
                Resolve
              </Button>
            </div>
          )}

          <div className="flex gap-2 pt-3 border-t border-gray-100">
            {onEdit && (
              <Button
                size="sm"
                variant="secondary"
                onClick={() => onEdit(ticket)}
                className="flex items-center justify-center gap-1 flex-1"
              >
                <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                </svg>
                Edit
              </Button>
            )}
            {onDelete && (
              <Button
                size="sm"
                variant="danger"
                onClick={() => onDelete(ticket)}
                className="flex items-center justify-center gap-1 flex-1"
              >
                <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                </svg>
                Delete
              </Button>
            )}
          </div>
        </div>
      )}
    </div>
  )
}