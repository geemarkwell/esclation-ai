import { useState, useCallback, useEffect, useMemo } from 'react'
import type { Ticket, TicketCreate, TicketUpdate, TicketStatus, Priority, BoardResponse } from '~/types/urgency-board'
import { apiClient, APIError } from '~/utils/apiClient'
import { usePolling } from './usePolling'
import { usePageVisibility } from './usePageVisibility'

interface UseTicketsReturn {
  tickets: Ticket[]
  boardData: BoardResponse | null
  isLoading: boolean
  error: string | null
  createTicket: (ticket: TicketCreate) => Promise<Ticket>
  updateTicket: (id: string, updates: TicketUpdate) => Promise<Ticket>
  deleteTicket: (id: string) => Promise<void>
  getTicketById: (id: string) => Ticket | undefined
  getTicketsByStatus: (status: TicketStatus) => Ticket[]
  getTicketsByPriority: (priority: Priority) => Ticket[]
  refetch: () => Promise<void>
  // Polling controls
  pollingEnabled: boolean
  setPollingEnabled: (enabled: boolean) => void
  pollingState: {
    isPolling: boolean
    lastPollTime: Date | null
    errorCount: number
    nextRetryIn: number | null
  }
  isRealTimeUpdatesActive: boolean
}

interface UseTicketsOptions {
  pollingInterval?: number
  enablePolling?: boolean
}

export function useTickets(options: UseTicketsOptions = {}): UseTicketsReturn {
  const {
    pollingInterval = 5000, // 5 seconds default
    enablePolling = true
  } = options

  const [tickets, setTickets] = useState<Ticket[]>([])
  const [boardData, setBoardData] = useState<BoardResponse | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [pollingEnabled, setPollingEnabled] = useState(enablePolling)

  // Track page visibility to pause polling when tab is hidden
  const isPageVisible = usePageVisibility()

  const fetchBoardData = useCallback(async (isPolling = false) => {
    try {
      // Only show loading on initial load, not during polling
      if (!isPolling) {
        setIsLoading(true)
      }
      setError(null)

      const response = await apiClient.get<BoardResponse>('/tickets/board/view')
      setBoardData(response)
      setTickets(response.tickets)
    } catch (err) {
      const errorMessage = err instanceof APIError
        ? err.message
        : 'Failed to fetch board data'
      setError(errorMessage)
      console.error('Error fetching board data:', err)

      // For polling errors, we don't want to show the error immediately
      // The polling hook will handle retry logic
      if (isPolling) {
        throw err
      }
    } finally {
      if (!isPolling) {
        setIsLoading(false)
      }
    }
  }, [])

  const refetch = useCallback(async () => {
    await fetchBoardData()
  }, [fetchBoardData])

  // Polling function for the usePolling hook
  const pollTickets = useCallback(async () => {
    await fetchBoardData(true)
  }, [fetchBoardData])

  // Determine if polling should be active
  const shouldPoll = useMemo(() => {
    return pollingEnabled && isPageVisible
  }, [pollingEnabled, isPageVisible])

  // Setup polling with the usePolling hook
  const polling = usePolling(pollTickets, {
    interval: pollingInterval,
    enabled: shouldPoll,
    immediate: false,
    maxRetries: 3,
    backoffMultiplier: 2
  })

  // Initialize data on mount
  useEffect(() => {
    fetchBoardData()
  }, [fetchBoardData])

  const createTicket = useCallback(async (ticketData: TicketCreate): Promise<Ticket> => {
    try {
      setError(null)
      const newTicket = await apiClient.post<Ticket>('/tickets/', ticketData)
      setTickets(prev => [...prev, newTicket])

      // Refetch board data to update counters
      await fetchBoardData()

      return newTicket
    } catch (err) {
      const errorMessage = err instanceof APIError
        ? err.message
        : 'Failed to create ticket'
      setError(errorMessage)
      throw err
    }
  }, [fetchBoardData])

  const updateTicket = useCallback(async (id: string, updates: TicketUpdate): Promise<Ticket> => {
    try {
      setError(null)
      const updatedTicket = await apiClient.put<Ticket>(`/tickets/${id}`, updates)

      setTickets(prev =>
        prev.map(ticket => ticket.id === id ? updatedTicket : ticket)
      )

      // Refetch board data to update counters
      await fetchBoardData()

      return updatedTicket
    } catch (err) {
      const errorMessage = err instanceof APIError
        ? err.message
        : 'Failed to update ticket'
      setError(errorMessage)
      throw err
    }
  }, [fetchBoardData])

  const deleteTicket = useCallback(async (id: string): Promise<void> => {
    try {
      setError(null)
      await apiClient.delete(`/tickets/${id}`)

      setTickets(prev => prev.filter(ticket => ticket.id !== id))

      // Refetch board data to update counters
      await fetchBoardData()
    } catch (err) {
      const errorMessage = err instanceof APIError
        ? err.message
        : 'Failed to delete ticket'
      setError(errorMessage)
      throw err
    }
  }, [fetchBoardData])


  const getTicketById = useCallback((id: string): Ticket | undefined => {
    return tickets.find(ticket => ticket.id === id)
  }, [tickets])

  const getTicketsByStatus = useCallback((status: TicketStatus): Ticket[] => {
    return tickets.filter(ticket => ticket.status === status)
  }, [tickets])

  const getTicketsByPriority = useCallback((priority: Priority): Ticket[] => {
    return tickets.filter(ticket => ticket.priority === priority)
  }, [tickets])

  // Helper to determine if real-time updates are active
  const isRealTimeUpdatesActive = useMemo(() => {
    return shouldPoll && polling.state.isPolling
  }, [shouldPoll, polling.state.isPolling])

  return {
    tickets,
    boardData,
    isLoading,
    error,
    createTicket,
    updateTicket,
    deleteTicket,
    getTicketById,
    getTicketsByStatus,
    getTicketsByPriority,
    refetch,
    // Polling controls
    pollingEnabled,
    setPollingEnabled,
    pollingState: polling.state,
    isRealTimeUpdatesActive,
  }
}