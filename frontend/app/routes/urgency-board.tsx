import { useEffect, useCallback, useState } from 'react'
import type { Route } from './+types/urgency-board'
import { UrgencyBoard } from '~/components/organisms/UrgencyBoard'
import { useTickets } from '~/hooks/useTickets'
import { Modal } from '~/components/atoms/Modal'
import { TicketForm } from '~/components/molecules/TicketForm'
import { DeleteConfirmationModal } from '~/components/molecules/DeleteConfirmationModal'
import { RealtimeIndicator } from '~/components/atoms/RealtimeIndicator'
import type { Ticket, TicketStatus, TicketCreate, TicketUpdate } from '~/types/urgency-board'

export function meta({}: Route.MetaArgs) {
  return [
    { title: 'Urgency Board - Ticket Management' },
    { name: 'description', content: 'Simple ticket management system' },
  ]
}

export default function UrgencyBoardRoute() {
  const {
    tickets,
    isLoading: ticketsLoading,
    error: ticketsError,
    createTicket,
    updateTicket,
    deleteTicket,
    pollingEnabled,
    setPollingEnabled,
    pollingState,
    isRealTimeUpdatesActive,
  } = useTickets({
    pollingInterval: 3000, // Poll every 3 seconds
    enablePolling: true
  })

  // Modal states
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false)
  const [isEditModalOpen, setIsEditModalOpen] = useState(false)
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false)
  const [selectedTicket, setSelectedTicket] = useState<Ticket | null>(null)
  const [formLoading, setFormLoading] = useState(false)



  // Handle manual ticket resolution
  const handleResolveTicket = useCallback(async (ticket: any) => {
    try {
      await updateTicket(ticket.id, {
        status: 'RESOLVED',
      })
    } catch (error) {
      console.error('Failed to resolve ticket:', error)
    }
  }, [updateTicket])


  // CRUD Operations
  const handleCreateTicket = useCallback(() => {
    setSelectedTicket(null)
    setIsCreateModalOpen(true)
  }, [])

  const handleEditTicket = useCallback((ticket: Ticket) => {
    setSelectedTicket(ticket)
    setIsEditModalOpen(true)
  }, [])

  const handleDeleteTicket = useCallback((ticket: Ticket) => {
    setSelectedTicket(ticket)
    setIsDeleteModalOpen(true)
  }, [])

  const handleSubmitCreate = useCallback((data: TicketCreate | TicketUpdate) => {
    const createTicketAsync = async () => {
      try {
        setFormLoading(true)
        await createTicket(data as TicketCreate)
        setIsCreateModalOpen(false)
      } catch (error) {
        console.error('Failed to create ticket:', error)
      } finally {
        setFormLoading(false)
      }
    }
    createTicketAsync()
  }, [createTicket])

  const handleSubmitEdit = useCallback(async (data: TicketUpdate) => {
    if (!selectedTicket) return

    try {
      setFormLoading(true)
      await updateTicket(selectedTicket.id, data)
      setIsEditModalOpen(false)
      setSelectedTicket(null)
    } catch (error) {
      console.error('Failed to update ticket:', error)
    } finally {
      setFormLoading(false)
    }
  }, [selectedTicket, updateTicket])

  const handleConfirmDelete = useCallback(async () => {
    if (!selectedTicket) return

    try {
      setFormLoading(true)
      await deleteTicket(selectedTicket.id)
      setIsDeleteModalOpen(false)
      setSelectedTicket(null)
    } catch (error) {
      console.error('Failed to delete ticket:', error)
    } finally {
      setFormLoading(false)
    }
  }, [selectedTicket, deleteTicket])

  const handleCloseModals = useCallback(() => {
    setIsCreateModalOpen(false)
    setIsEditModalOpen(false)
    setIsDeleteModalOpen(false)
    setSelectedTicket(null)
    setFormLoading(false)
  }, [])


  const isLoading = ticketsLoading
  const error = ticketsError

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Real-time updates indicator */}
        <div className="mb-4 flex justify-end">
          <RealtimeIndicator
            isActive={isRealTimeUpdatesActive}
            pollingState={pollingState}
            onToggle={setPollingEnabled}
          />
        </div>

        <UrgencyBoard
          tickets={tickets}
          onResolveTicket={handleResolveTicket}
          onCreateTicket={handleCreateTicket}
          onEditTicket={handleEditTicket}
          onDeleteTicket={handleDeleteTicket}
          isLoading={isLoading}
          error={error}
        />

        {/* Create Ticket Modal */}
        <Modal
          isOpen={isCreateModalOpen}
          onClose={handleCloseModals}
          title="Create New Ticket"
          size="lg"
        >
          <TicketForm
            onSubmit={handleSubmitCreate}
            onCancel={handleCloseModals}
            isLoading={formLoading}
          />
        </Modal>

        {/* Edit Ticket Modal */}
        <Modal
          isOpen={isEditModalOpen}
          onClose={handleCloseModals}
          title="Edit Ticket"
          size="lg"
        >
          <TicketForm
            ticket={selectedTicket || undefined}
            onSubmit={handleSubmitEdit}
            onCancel={handleCloseModals}
            isLoading={formLoading}
          />
        </Modal>

        {/* Delete Confirmation Modal */}
        <DeleteConfirmationModal
          isOpen={isDeleteModalOpen}
          onClose={handleCloseModals}
          onConfirm={handleConfirmDelete}
          title={`Delete "${selectedTicket?.title}"`}
          message="Are you sure you want to delete this ticket? This action cannot be undone."
          isLoading={formLoading}
        />
      </div>
    </div>
  )
}