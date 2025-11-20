import { useState, useEffect } from 'react'
import type { Ticket, TicketCreate, TicketUpdate, Priority, Team } from '~/types/urgency-board'
import { Input } from '~/components/atoms/Input'
import { Textarea } from '~/components/atoms/Textarea'
import { Select } from '~/components/atoms/Select'
import { Button } from '~/components/atoms/Button'

interface TicketFormProps {
  ticket?: Ticket
  onSubmit: (data: TicketCreate | TicketUpdate) => void
  onCancel: () => void
  isLoading?: boolean
}

const PRIORITY_OPTIONS = [
  { value: 'LOW', label: 'Low' },
  { value: 'MEDIUM', label: 'Medium' },
  { value: 'HIGH', label: 'High' },
  { value: 'URGENT', label: 'Urgent' },
]

const CATEGORY_OPTIONS = [
  { value: 'bug', label: 'Bug' },
  { value: 'feature', label: 'Feature Request' },
  { value: 'ui', label: 'UI/UX Issue' },
  { value: 'performance', label: 'Performance' },
  { value: 'security', label: 'Security' },
  { value: 'documentation', label: 'Documentation' },
  { value: 'other', label: 'Other' },
]

const TEAM_OPTIONS = [
  { value: 'Manchester City', label: 'Manchester City' },
  { value: 'Arsenal', label: 'Arsenal' },
  { value: 'Liverpool', label: 'Liverpool' },
  { value: 'Aston Villa', label: 'Aston Villa' },
  { value: 'Tottenham Hotspur', label: 'Tottenham Hotspur' },
  { value: 'Chelsea', label: 'Chelsea' },
  { value: 'Newcastle United', label: 'Newcastle United' },
  { value: 'Manchester United', label: 'Manchester United' },
  { value: 'West Ham United', label: 'West Ham United' },
  { value: 'Brighton & Hove Albion', label: 'Brighton & Hove Albion' },
]

export function TicketForm({ ticket, onSubmit, onCancel, isLoading }: TicketFormProps) {
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    category: '',
    team: '' as Team | '',
    priority: 'LOW' as Priority,
    assigned: false,
  })

  const [errors, setErrors] = useState<Record<string, string>>({})

  // Pre-populate form for editing
  useEffect(() => {
    if (ticket) {
      setFormData({
        title: ticket.title,
        description: ticket.description,
        category: ticket.category,
        team: ticket.team,
        priority: ticket.priority,
        assigned: ticket.assigned,
      })
    }
  }, [ticket])

  const validateForm = () => {
    const newErrors: Record<string, string> = {}

    if (!formData.title.trim()) {
      newErrors.title = 'Title is required'
    } else if (formData.title.length > 200) {
      newErrors.title = 'Title must be 200 characters or less'
    }

    if (!formData.description.trim()) {
      newErrors.description = 'Description is required'
    } else if (formData.description.length > 2000) {
      newErrors.description = 'Description must be 2000 characters or less'
    }

    if (!formData.category.trim()) {
      newErrors.category = 'Category is required'
    }

    if (!formData.team.trim()) {
      newErrors.team = 'Team is required'
    }

    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()

    if (!validateForm()) {
      return
    }

    if (ticket) {
      // Editing existing ticket - only send changed fields
      const updates: TicketUpdate = {}
      if (formData.title !== ticket.title) updates.title = formData.title
      if (formData.description !== ticket.description) updates.description = formData.description
      if (formData.category !== ticket.category) updates.category = formData.category
      if (formData.team !== ticket.team) updates.team = formData.team as Team
      if (formData.priority !== ticket.priority) updates.priority = formData.priority
      if (formData.assigned !== ticket.assigned) updates.assigned = formData.assigned

      onSubmit(updates)
    } else {
      // Creating new ticket
      onSubmit({
        title: formData.title,
        description: formData.description,
        category: formData.category,
        team: formData.team as Team,
        priority: formData.priority,
        assigned: formData.assigned,
      })
    }
  }

  const handleChange = (field: string, value: string) => {
    setFormData(prev => ({ ...prev, [field]: value }))
    // Clear error when user starts typing
    if (errors[field]) {
      setErrors(prev => ({ ...prev, [field]: '' }))
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <Input
        label="Title"
        value={formData.title}
        onChange={(e) => handleChange('title', e.target.value)}
        error={errors.title}
        placeholder="Brief description of the issue"
        required
      />

      <Textarea
        label="Description"
        value={formData.description}
        onChange={(e) => handleChange('description', e.target.value)}
        error={errors.description}
        placeholder="Detailed description of the issue"
        rows={4}
        required
      />

      <Select
        label="Category"
        value={formData.category}
        onChange={(e) => handleChange('category', e.target.value)}
        error={errors.category}
        options={CATEGORY_OPTIONS}
        placeholder="Select a category"
        required
      />

      <Select
        label="Team"
        value={formData.team}
        onChange={(e) => handleChange('team', e.target.value)}
        error={errors.team}
        options={TEAM_OPTIONS}
        placeholder="Select a team"
        required
      />

      <Select
        label="Priority"
        value={formData.priority}
        onChange={(e) => handleChange('priority', e.target.value as Priority)}
        error={errors.priority}
        options={PRIORITY_OPTIONS}
      />

      <div className="flex items-center gap-2">
        <input
          type="checkbox"
          id="assigned"
          checked={formData.assigned}
          onChange={(e) => setFormData(prev => ({ ...prev, assigned: e.target.checked }))}
          className="w-4 h-4 text-blue-600 bg-gray-100 border-gray-300 rounded focus:ring-blue-500 focus:ring-2"
        />
        <label htmlFor="assigned" className="text-sm font-medium text-gray-700">
          Mark as assigned
        </label>
      </div>

      <div className="flex justify-end gap-3 pt-4">
        <Button
          type="button"
          variant="secondary"
          onClick={onCancel}
          disabled={isLoading}
        >
          Cancel
        </Button>
        <Button
          type="submit"
          variant="primary"
          disabled={isLoading}
        >
          {isLoading ? 'Saving...' : ticket ? 'Update Ticket' : 'Create Ticket'}
        </Button>
      </div>
    </form>
  )
}