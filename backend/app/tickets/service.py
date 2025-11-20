from typing import List, Optional, Dict, Any
from dataclasses import asdict
import asyncio
import logging
from prisma import Prisma

from app.tickets.schemas import (
    TicketCreate,
    TicketUpdate,
    TicketResponse,
    TicketStatus,
    Priority,
    Team,
    BoardResponse,
    BulkTicketRequest,
    BulkTicketResult,
    TicketTemplate
)
from app.tickets.repository import (
    TicketRepository
)


class TicketService:
    def __init__(self, db: Prisma):
        self.db = db
        self.ticket_repo = TicketRepository(db)

    def _to_ticket_response(self, ticket: Any) -> TicketResponse:
        """Convert Prisma Ticket to TicketResponse dataclass."""
        return TicketResponse(
            id=ticket.id,
            title=ticket.title,
            description=ticket.description,
            status=TicketStatus(ticket.status),
            priority=Priority(ticket.priority),
            category=ticket.category,
            team=ticket.team,
            assigned=ticket.assigned,
            created_at=ticket.createdAt,
            updated_at=ticket.updatedAt
        )

    def _apply_business_rules(self, ticket_data: TicketCreate) -> TicketCreate:
        """Apply business rules to ticket data before creation."""
        # Business Rule: HIGH priority tickets for Manchester City or Chelsea should be URGENT
        if (ticket_data.priority == Priority.HIGH and
            ticket_data.team in [Team.MANCHESTER_CITY, Team.CHELSEA]):
            # Create a new TicketCreate object with URGENT priority
            return TicketCreate(
                title=ticket_data.title,
                description=ticket_data.description,
                category=ticket_data.category,
                team=ticket_data.team,
                priority=Priority.URGENT,
                assigned=ticket_data.assigned
            )

        return ticket_data

    def _apply_update_business_rules(self, ticket_data: TicketUpdate, current_team: Team = None, current_priority: Priority = None) -> TicketUpdate:
        """Apply business rules to ticket update data."""
        # IMPORTANT: If status is being explicitly set to DESCALATED, preserve it!
        # This is used by the escalation system for Chelsea/Manchester City tickets
        if ticket_data.status == TicketStatus.DESCALATED:
            return ticket_data

        # Determine the effective team (new team if being updated, otherwise current team)
        effective_team = ticket_data.team if ticket_data.team is not None else current_team

        # Determine the effective priority (new priority if being updated, otherwise current priority)
        effective_priority = ticket_data.priority if ticket_data.priority is not None else current_priority

        # Business Rule 1: If we're updating priority to HIGH and team is Manchester City or Chelsea
        # OR if we're updating team to Manchester City/Chelsea and priority is HIGH
        # then set priority to URGENT
        if (effective_priority == Priority.HIGH and
            effective_team in [Team.MANCHESTER_CITY, Team.CHELSEA]):
            # Create a new TicketUpdate object with URGENT priority
            return TicketUpdate(
                title=ticket_data.title,
                description=ticket_data.description,
                status=ticket_data.status,
                priority=Priority.URGENT,
                category=ticket_data.category,
                team=ticket_data.team,
                assigned=ticket_data.assigned
            )

        # Business Rule 2: De-escalation logic for Chelsea and Manchester City tickets
        # If ticket is being assigned (assigned=True) and it's for Chelsea or Manchester City
        # and current priority is HIGH, then downgrade to LOW priority
        if (ticket_data.assigned is True and
            effective_team in [Team.MANCHESTER_CITY, Team.CHELSEA] and
            effective_priority == Priority.HIGH):
            # Create a new TicketUpdate object with LOW priority
            return TicketUpdate(
                title=ticket_data.title,
                description=ticket_data.description,
                status=ticket_data.status,
                priority=Priority.LOW,
                category=ticket_data.category,
                team=ticket_data.team,
                assigned=ticket_data.assigned
            )

        return ticket_data


    async def create_ticket(self, ticket_data: TicketCreate) -> TicketResponse:
        """Create a new ticket."""
        # Apply business rules before creating the ticket
        processed_ticket_data = self._apply_business_rules(ticket_data)

        # Create the ticket
        ticket = await self.ticket_repo.create_ticket(processed_ticket_data)

        # Return the created ticket
        return self._to_ticket_response(ticket)

    async def get_ticket(self, ticket_id: str) -> Optional[TicketResponse]:
        """Get a ticket by ID."""
        ticket = await self.ticket_repo.get_ticket_by_id(ticket_id)
        if not ticket:
            return None

        return self._to_ticket_response(ticket)

    async def get_tickets(
        self,
        skip: int = 0,
        limit: int = 100,
        status: Optional[TicketStatus] = None,
        priority: Optional[Priority] = None,
        category: Optional[str] = None,
        team: Optional[str] = None
    ) -> List[TicketResponse]:
        """Get all tickets with optional filtering."""
        tickets = await self.ticket_repo.get_all_tickets(
            skip=skip,
            limit=limit,
            status=status,
            priority=priority,
            category=category,
            team=team
        )

        return [self._to_ticket_response(ticket) for ticket in tickets]

    async def update_ticket(self, ticket_id: str, ticket_data: TicketUpdate) -> Optional[TicketResponse]:
        """Update a ticket."""
        # Check if ticket exists
        existing_ticket = await self.ticket_repo.get_ticket_by_id(ticket_id)
        if not existing_ticket:
            return None

        # Apply business rules before updating the ticket
        processed_ticket_data = self._apply_update_business_rules(
            ticket_data,
            current_team=Team(existing_ticket.team),
            current_priority=Priority(existing_ticket.priority)
        )

        # Update the ticket
        updated_ticket = await self.ticket_repo.update_ticket(ticket_id, processed_ticket_data)
        if not updated_ticket:
            return None

        return self._to_ticket_response(updated_ticket)

    async def delete_ticket(self, ticket_id: str) -> bool:
        """Delete a ticket."""
        return await self.ticket_repo.delete_ticket(ticket_id)

    async def get_board_view(self) -> BoardResponse:
        """Get the complete board view with stats and tickets."""
        # Get board statistics
        stats = await self.ticket_repo.get_board_stats()

        # Get all tickets for the board (limit to recent tickets for performance)
        tickets = await self.ticket_repo.get_all_tickets(limit=200)

        return BoardResponse(
            **stats,
            tickets=[self._to_ticket_response(ticket) for ticket in tickets]
        )



    # Analytics and Reporting
    async def get_ticket_analytics(self) -> Dict[str, Any]:
        """Get comprehensive ticket analytics."""
        # Basic stats
        board_stats = await self.ticket_repo.get_board_stats()


        # Recent activity (simplified)
        recent_tickets = await self.ticket_repo.get_all_tickets(limit=10)

        return {
            "board_stats": board_stats,
            "recent_activity": {
                "recent_tickets_count": len(recent_tickets),
                "latest_ticket_created": recent_tickets[0].createdAt.isoformat() if recent_tickets else None
            }
        }

    async def get_ticket_history(self, ticket_id: str) -> Dict[str, Any]:
        """Get complete history for a specific ticket."""
        ticket = await self.ticket_repo.get_ticket_by_id(ticket_id)
        if not ticket:
            return {}

        return {
            "ticket": asdict(self._to_ticket_response(ticket)),
            "timeline": self._build_timeline(ticket)
        }

    def _build_timeline(self, ticket: Any) -> List[Dict[str, Any]]:
        """Build a chronological timeline of ticket events."""
        timeline = []

        # Add ticket creation
        timeline.append({
            "timestamp": ticket.createdAt,
            "type": "ticket_created",
            "description": f"Ticket created: {ticket.title}",
            "status": ticket.status,
            "priority": ticket.priority
        })

        return timeline

    async def create_tickets_bulk(self, bulk_request: BulkTicketRequest) -> BulkTicketResult:
        """Create multiple tickets from bulk request."""
        logging.info(f"Starting bulk ticket creation with batch size: {bulk_request.batch_size}")

        tickets_to_create = []

        if bulk_request.template:
            tickets_to_create = self._generate_tickets_from_template(bulk_request.template)

        if bulk_request.tickets:
            tickets_to_create.extend(bulk_request.tickets)

        created_tickets = []
        failed_tickets = []

        # Process tickets in batches
        for i in range(0, len(tickets_to_create), bulk_request.batch_size):
            batch = tickets_to_create[i:i + bulk_request.batch_size]
            batch_results = await self._process_ticket_batch(batch)

            created_tickets.extend(batch_results["created"])
            failed_tickets.extend(batch_results["failed"])

        logging.info(f"Bulk creation completed. Created: {len(created_tickets)}, Failed: {len(failed_tickets)}")

        return BulkTicketResult(
            created_tickets=created_tickets,
            failed_tickets=failed_tickets,
            total_requested=len(tickets_to_create),
            total_created=len(created_tickets),
            total_failed=len(failed_tickets)
        )

    def _generate_tickets_from_template(self, template: TicketTemplate) -> List[TicketCreate]:
        """Generate tickets from template with variations."""
        tickets = []

        if not template.variations:
            # Create single ticket from template
            tickets.append(TicketCreate(
                title=template.base_title,
                description=template.base_description,
                category=template.category,
                team=template.team,
                priority=template.priority
            ))
        else:
            # Create tickets with variations
            for i, variation in enumerate(template.variations, 1):
                title = template.base_title.format(**variation, index=i)
                description = template.base_description.format(**variation, index=i)

                ticket_data = {
                    "title": title,
                    "description": description,
                    "category": template.category,
                    "team": template.team,
                    "priority": template.priority
                }

                # Override with variation values if provided
                ticket_data.update({k: v for k, v in variation.items()
                                  if k in ["category", "team", "priority"]})

                tickets.append(TicketCreate(**ticket_data))

        return tickets

    async def _process_ticket_batch(self, tickets: List[TicketCreate]) -> Dict[str, List]:
        """Process a batch of tickets concurrently."""
        tasks = [self._create_single_ticket_safe(ticket) for ticket in tickets]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        created = []
        failed = []

        for i, result in enumerate(results):
            if isinstance(result, Exception):
                failed.append({
                    "ticket_data": asdict(tickets[i]),
                    "error": str(result)
                })
            else:
                created.append(result)

        return {"created": created, "failed": failed}

    async def _create_single_ticket_safe(self, ticket_data: TicketCreate) -> TicketResponse:
        """Safely create a single ticket with error handling."""
        try:
            return await self.create_ticket(ticket_data)
        except Exception as e:
            logging.error(f"Failed to create ticket: {ticket_data.title}, Error: {str(e)}")
            raise e