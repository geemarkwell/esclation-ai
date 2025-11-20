export type Priority = 'LOW' | 'MEDIUM' | 'HIGH' | 'URGENT'

export type TicketStatus =
  | 'OPEN'
  | 'HIGH'
  | 'CRITICAL'
  | 'RESOLVED'
  | 'ESCALATED'
  | 'DESCALATED'
  | 'CLOSED'

export type Team =
  | 'Manchester City'
  | 'Arsenal'
  | 'Liverpool'
  | 'Aston Villa'
  | 'Tottenham Hotspur'
  | 'Chelsea'
  | 'Newcastle United'
  | 'Manchester United'
  | 'West Ham United'
  | 'Brighton & Hove Albion'

export interface Ticket {
  id: string
  title: string
  description: string
  status: TicketStatus
  priority: Priority
  category: string
  team: Team
  assigned: boolean
  created_at: string
  updated_at: string
}

export interface TicketCreate {
  title: string
  description: string
  category: string
  team: Team
  priority?: Priority
  assigned?: boolean
}

export interface TicketUpdate {
  title?: string
  description?: string
  status?: TicketStatus
  priority?: Priority
  category?: string
  team?: Team
  assigned?: boolean
}


export interface BoardResponse {
  total_tickets: number
  open_tickets: number
  high_priority_tickets: number
  critical_tickets: number
  escalated_tickets: number
  resolved_tickets: number
  tickets: Ticket[]
}

export interface UrgencyBoardState {
  tickets: Ticket[]
  boardData: BoardResponse | null
}