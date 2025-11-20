from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from prisma import Prisma
from prisma.models import Ticket

from app.tickets.schemas import (
    TicketCreate,
    TicketUpdate,
    TicketStatus,
    Priority
)


class TicketRepository:
    def __init__(self, db: Prisma):
        self.db = db

    async def create_ticket(self, ticket_data: TicketCreate) -> Ticket:
        """Create a new ticket."""
        return await self.db.ticket.create(
            data={
                "title": ticket_data.title,
                "description": ticket_data.description,
                "priority": ticket_data.priority,
                "category": ticket_data.category,
                "team": ticket_data.team,
                "assigned": ticket_data.assigned,
                "status": TicketStatus.OPEN,
            }
        )

    async def get_ticket_by_id(self, ticket_id: str) -> Optional[Ticket]:
        """Get ticket by ID with all related data."""
        return await self.db.ticket.find_unique(
            where={"id": ticket_id}
        )

    async def get_all_tickets(
        self,
        skip: int = 0,
        limit: int = 100,
        status: Optional[TicketStatus] = None,
        priority: Optional[Priority] = None,
        category: Optional[str] = None,
        team: Optional[str] = None
    ) -> List[Ticket]:
        """Get all tickets with optional filtering."""
        where_clause = {}

        if status:
            where_clause["status"] = status
        if priority:
            where_clause["priority"] = priority
        if category:
            where_clause["category"] = category
        if team:
            where_clause["team"] = team

        return await self.db.ticket.find_many(
            where=where_clause,
            skip=skip,
            take=limit,
            order={"createdAt": "desc"}
        )

    async def update_ticket(self, ticket_id: str, ticket_data: TicketUpdate) -> Optional[Ticket]:
        """Update an existing ticket."""
        update_data = {}

        if ticket_data.title is not None:
            update_data["title"] = ticket_data.title
        if ticket_data.description is not None:
            update_data["description"] = ticket_data.description
        if ticket_data.status is not None:
            update_data["status"] = ticket_data.status
        if ticket_data.priority is not None:
            update_data["priority"] = ticket_data.priority
        if ticket_data.category is not None:
            update_data["category"] = ticket_data.category
        if ticket_data.team is not None:
            update_data["team"] = ticket_data.team
        if ticket_data.assigned is not None:
            update_data["assigned"] = ticket_data.assigned

        if not update_data:
            return await self.get_ticket_by_id(ticket_id)

        return await self.db.ticket.update(
            where={"id": ticket_id},
            data=update_data
        )

    async def delete_ticket(self, ticket_id: str) -> bool:
        """Delete a ticket."""
        try:
            await self.db.ticket.delete(where={"id": ticket_id})
            return True
        except Exception:
            return False


    async def get_board_stats(self) -> Dict[str, Any]:
        """Get board statistics."""
        total = await self.db.ticket.count()
        open_count = await self.db.ticket.count(where={"status": TicketStatus.OPEN})
        high_count = await self.db.ticket.count(where={"status": TicketStatus.HIGH})
        critical_count = await self.db.ticket.count(where={"status": TicketStatus.CRITICAL})
        escalated_count = await self.db.ticket.count(where={"status": TicketStatus.ESCALATED})
        resolved_count = await self.db.ticket.count(where={"status": TicketStatus.RESOLVED})

        return {
            "total_tickets": total,
            "open_tickets": open_count,
            "high_priority_tickets": high_count,
            "critical_tickets": critical_count,
            "escalated_tickets": escalated_count,
            "resolved_tickets": resolved_count
        }




