import { useState } from 'react'
import type { Ticket, Priority, TicketStatus } from '~/types/urgency-board'
import { TicketCard } from '~/components/molecules/TicketCard'
import { Button } from '~/components/atoms/Button'

interface UrgencyBoardProps {
  tickets: Ticket[]
  onResolveTicket?: (ticket: Ticket) => void
  onEditTicket?: (ticket: Ticket) => void
  onDeleteTicket?: (ticket: Ticket) => void
  onCreateTicket?: () => void
  isLoading?: boolean
  error?: string | null
}

type ViewMode = 'priority' | 'status'

const PRIORITY_ORDER: Priority[] = ['URGENT', 'HIGH', 'MEDIUM', 'LOW']
const STATUS_ORDER: TicketStatus[] = ['OPEN', 'HIGH', 'CRITICAL', 'ESCALATED', 'DESCALATED', 'RESOLVED', 'CLOSED']

const priorityColors = {
  URGENT: 'bg-red-50 border-red-200',
  HIGH: 'bg-orange-50 border-orange-200',
  MEDIUM: 'bg-yellow-50 border-yellow-200',
  LOW: 'bg-green-50 border-green-200',
}

const statusColors = {
  OPEN: 'bg-blue-50 border-blue-200',
  HIGH: 'bg-orange-50 border-orange-200',
  CRITICAL: 'bg-red-50 border-red-200',
  ESCALATED: 'bg-purple-50 border-purple-200',
  DESCALATED: 'bg-teal-50 border-teal-200',
  RESOLVED: 'bg-green-50 border-green-200',
  CLOSED: 'bg-gray-50 border-gray-200',
}

export function UrgencyBoard({
  tickets,
  onResolveTicket,
  onEditTicket,
  onDeleteTicket,
  onCreateTicket,
  isLoading,
  error,
}: UrgencyBoardProps) {
  const [viewMode, setViewMode] = useState<ViewMode>('priority')

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <h3 className="text-red-800 font-medium">Error loading tickets</h3>
        <p className="text-red-600 text-sm mt-1">{error}</p>
      </div>
    )
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading tickets...</div>
      </div>
    )
  }

  const groupByPriority = () => {
    return PRIORITY_ORDER.reduce((groups, priority) => {
      groups[priority] = tickets.filter(ticket => ticket.priority === priority)
      return groups
    }, {} as Record<Priority, Ticket[]>)
  }

  const groupByStatus = () => {
    return STATUS_ORDER.reduce((groups, status) => {
      groups[status] = tickets.filter(ticket => ticket.status === status)
      return groups
    }, {} as Record<TicketStatus, Ticket[]>)
  }

  const groupedTickets = viewMode === 'priority' ? groupByPriority() : groupByStatus()
  const columns = viewMode === 'priority' ? PRIORITY_ORDER : STATUS_ORDER
  const columnColors = viewMode === 'priority' ? priorityColors : statusColors

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Urgency Board</h1>
          <p className="text-gray-600 mt-1">
            {tickets.length} total tickets • View by {viewMode}
          </p>
        </div>
        <div className="flex gap-2">
          {onCreateTicket && (
            <Button
              variant="primary"
              onClick={onCreateTicket}
              className="flex items-center gap-2"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
              </svg>
              New Ticket
            </Button>
          )}
          <Button
            variant={viewMode === 'priority' ? 'primary' : 'secondary'}
            onClick={() => setViewMode('priority')}
          >
            By Priority
          </Button>
          <Button
            variant={viewMode === 'status' ? 'primary' : 'secondary'}
            onClick={() => setViewMode('status')}
          >
            By Status
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 xl:grid-cols-5 gap-6">
        {columns.map((column) => (
          <div
            key={column}
            className={`${columnColors[column as keyof typeof columnColors]} rounded-lg border p-4`}
          >
            <div className="flex items-center justify-between mb-4">
              <h2 className="font-semibold text-gray-900">{column}</h2>
              <span className="bg-white px-2 py-1 rounded-full text-xs font-medium text-gray-700">
                {groupedTickets[column as keyof typeof groupedTickets]?.length || 0}
              </span>
            </div>

            <div className="space-y-3">
              {groupedTickets[column as keyof typeof groupedTickets]?.map((ticket) => (
                <TicketCard
                  key={ticket.id}
                  ticket={ticket}
                  onResolve={onResolveTicket}
                  onEdit={onEditTicket}
                  onDelete={onDeleteTicket}
                  className="bg-white"
                />
              ))}
              {(!groupedTickets[column as keyof typeof groupedTickets] ||
                groupedTickets[column as keyof typeof groupedTickets].length === 0) && (
                <div className="text-center py-8 text-gray-500 text-sm">
                  No tickets
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}