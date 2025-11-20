from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta, timezone
import logging
from prisma import Prisma
from prisma.models import Ticket

from app.tickets.schemas import TicketStatus, Priority, TicketUpdate, Team
from app.tickets.repository import TicketRepository
from app.teams.service import TeamService
from app.teams.schemas import EscalationCondition, EscalationResponse
from app.bot.schemas import (
    TicketStatusResponse,
    StatusSummaryResponse,
    BotStatusRequest
)
from app.ai.cost_detection_service import CostDetectionService


class BotService:
    """Bot service for reading and returning ticket status information."""

    def __init__(self, db: Prisma):
        self.db = db
        self.ticket_repo = TicketRepository(db)
        self.team_service = TeamService(db)
        self._cost_detection_service = None

    @property
    def cost_detection_service(self):
        """Lazy initialization of cost detection service to avoid startup errors."""
        if self._cost_detection_service is None:
            self._cost_detection_service = CostDetectionService()
        return self._cost_detection_service

    def _to_ticket_status_response(self, ticket: Ticket) -> TicketStatusResponse:
        """Convert Prisma Ticket to TicketStatusResponse."""
        return TicketStatusResponse(
            ticket_id=ticket.id,
            status=TicketStatus(ticket.status),
            title=ticket.title,
            priority=ticket.priority,
            category=ticket.category,
            created_at=ticket.createdAt,
            updated_at=ticket.updatedAt
        )

    async def get_ticket_status(self, ticket_id: str) -> Optional[TicketStatusResponse]:
        """Get the status of a specific ticket."""
        ticket = await self.ticket_repo.get_ticket_by_id(ticket_id)
        if not ticket:
            return None

        return self._to_ticket_status_response(ticket)

    async def get_all_ticket_statuses(
        self,
        status_filter: Optional[TicketStatus] = None
    ) -> List[TicketStatusResponse]:
        """Get status information for all tickets, optionally filtered by status."""
        tickets = await self.ticket_repo.get_all_tickets(
            status=status_filter,
            limit=1000
        )

        return [self._to_ticket_status_response(ticket) for ticket in tickets]

    async def get_status_summary(self) -> StatusSummaryResponse:
        """Get a comprehensive summary of all ticket statuses."""
        # Get all tickets
        all_tickets = await self.ticket_repo.get_all_tickets(limit=1000)

        # Build status breakdown
        status_breakdown = {}
        tickets_by_status = {}

        for status in TicketStatus:
            status_breakdown[status.value] = 0
            tickets_by_status[status.value] = []

        for ticket in all_tickets:
            status_value = ticket.status
            status_breakdown[status_value] += 1
            tickets_by_status[status_value].append(
                self._to_ticket_status_response(ticket)
            )

        return StatusSummaryResponse(
            total_tickets=len(all_tickets),
            status_breakdown=status_breakdown,
            tickets_by_status=tickets_by_status
        )

    async def process_bot_request(self, request: BotStatusRequest) -> Dict[str, Any]:
        """Process a bot status request and return appropriate response."""
        response_data = {}

        # Handle specific ticket request
        if request.ticket_id:
            ticket_status = await self.get_ticket_status(request.ticket_id)
            response_data["ticket_status"] = ticket_status

        # Handle status filter request
        elif request.status_filter:
            filtered_tickets = await self.get_all_ticket_statuses(request.status_filter)
            response_data["filtered_tickets"] = filtered_tickets
            response_data["count"] = len(filtered_tickets)

        # Include summary if requested
        if request.include_summary:
            summary = await self.get_status_summary()
            response_data["summary"] = summary

        # Default: return all ticket statuses
        if not request.ticket_id and not request.status_filter and not request.include_summary:
            all_statuses = await self.get_all_ticket_statuses()
            response_data["all_tickets"] = all_statuses
            response_data["count"] = len(all_statuses)

        return response_data

    async def escalate_ticket_by_team(self, ticket_id: str, team_name: str, reason: Optional[str] = None) -> EscalationResponse:
        """Escalate a ticket based on team rules."""
        ticket = await self.ticket_repo.get_ticket_by_id(ticket_id)
        if not ticket:
            raise ValueError(f"Ticket {ticket_id} not found")

        # Validate team exists
        team_exists = await self.team_service.validate_team_exists(team_name)
        if not team_exists:
            raise ValueError(f"Team {team_name} not found or inactive")

        # Get team escalation rules
        escalation_rules = await self.team_service.get_escalation_rules_for_team(team_name)
        if not escalation_rules:
            raise ValueError(f"No escalation rules found for team {team_name}")

        # Apply first matching escalation rule
        escalation_applied = False
        from_status = ticket.status
        to_status = ticket.status

        for rule in escalation_rules:
            if await self._should_escalate_ticket(ticket, rule):
                to_status = rule.to_status
                escalation_applied = True
                break

        if not escalation_applied:
            return EscalationResponse(
                ticket_id=ticket_id,
                team_name=team_name,
                from_status=from_status,
                to_status=to_status,
                reason=reason or "No escalation rules matched",
                escalated_at=datetime.now(timezone.utc),
                success=False
            )

        # Update ticket status and priority
        new_priority = self._get_escalated_priority(ticket.priority)
        ticket_update = TicketUpdate(
            status=TicketStatus(to_status),
            priority=new_priority
        )
        updated_ticket = await self.ticket_repo.update_ticket(ticket_id, ticket_update)

        return EscalationResponse(
            ticket_id=ticket_id,
            team_name=team_name,
            from_status=from_status,
            to_status=to_status,
            reason=reason or f"Escalated by team {team_name} rules",
            escalated_at=datetime.now(timezone.utc),
            success=True
        )

    async def _should_escalate_ticket(self, ticket: Ticket, rule) -> bool:
        """Check if a ticket should be escalated based on a specific rule."""
        current_time = datetime.now(timezone.utc)

        if rule.condition == EscalationCondition.TIME_THRESHOLD:
            if rule.threshold_minutes and rule.from_status:
                # Check if ticket has been in the specified status for the threshold time
                if ticket.status == rule.from_status:
                    time_in_status = current_time - ticket.updatedAt
                    return time_in_status.total_seconds() >= (rule.threshold_minutes * 60)

        elif rule.condition == EscalationCondition.STATUS_CHANGE:
            if rule.from_status:
                # Check if ticket is in the specified status
                return ticket.status == rule.from_status

        elif rule.condition == EscalationCondition.PRIORITY_LEVEL:
            if rule.priority_trigger:
                # Check if ticket priority matches the trigger
                return ticket.priority == rule.priority_trigger

        return False

    async def check_and_escalate_tickets_by_team(self, team_name: str) -> List[EscalationResponse]:
        """Check all tickets for a team and escalate as needed."""
        # Get all tickets for the team
        tickets = await self.ticket_repo.get_all_tickets(team=team_name, limit=1000)

        escalation_results = []

        for ticket in tickets:
            try:
                result = await self.escalate_ticket_by_team(
                    ticket.id,
                    team_name,
                    "Automatic escalation check"
                )
                if result.success:
                    escalation_results.append(result)
            except ValueError:
                # Skip tickets that can't be escalated
                continue

        return escalation_results

    async def get_escalation_candidates(self, team_name: str) -> List[TicketStatusResponse]:
        """Get tickets that are candidates for escalation based on team rules."""
        # Validate team exists
        team_exists = await self.team_service.validate_team_exists(team_name)
        if not team_exists:
            raise ValueError(f"Team {team_name} not found or inactive")

        # Get team escalation rules
        escalation_rules = await self.team_service.get_escalation_rules_for_team(team_name)
        if not escalation_rules:
            return []

        # Get all tickets for the team
        tickets = await self.ticket_repo.get_all_tickets(team=team_name, limit=1000)

        candidates = []
        for ticket in tickets:
            for rule in escalation_rules:
                if await self._should_escalate_ticket(ticket, rule):
                    candidates.append(self._to_ticket_status_response(ticket))
                    break  # Only add once per ticket

        return candidates

    async def check_and_escalate_chelsea_and_manchester_city(self) -> Dict[str, Any]:
        """Check tickets for Chelsea and Manchester City teams, assign them and descale."""
        results = {
            "chelsea_assignments": [],
            "manchester_city_assignments": [],
            "total_assigned": 0
        }

        # NOTE: Chelsea/Man City assignment and descalation is now handled
        # by escalate_tickets_by_time() method to avoid duplicate processing.
        # This method now just returns empty results for backward compatibility.

        return results

    def _get_escalated_priority(self, current_priority: str) -> Priority:
        """Determine the escalated priority based on current priority (one level up)."""
        priority_escalation = {
            Priority.LOW.value: Priority.MEDIUM,
            Priority.MEDIUM.value: Priority.HIGH,
            Priority.HIGH.value: Priority.URGENT,  # Now can escalate to URGENT
            Priority.URGENT.value: Priority.URGENT  # Already at highest priority
        }

        return priority_escalation.get(current_priority, Priority.MEDIUM)

    def _get_descalated_priority(self, current_priority: str) -> Priority:
        """Determine the descalated priority for assigned tickets - always set to LOW for visibility."""
        # Always descalate assigned tickets to LOW priority for clear visibility
        return Priority.LOW

    def _get_descalated_status(self, current_status: str) -> TicketStatus:
        """Determine the descalated status for assigned Chelsea/Man City tickets."""
        # When Chelsea/Man City tickets are assigned, they should be marked as DESCALATED
        # regardless of their current status (except for already resolved/closed tickets)
        if current_status in [TicketStatus.RESOLVED.value, TicketStatus.CLOSED.value]:
            # Don't change resolved or closed tickets
            return TicketStatus(current_status)

        # All other statuses get descalated to DESCALATED when assigned
        return TicketStatus.DESCALATED

    async def update_escalated_tickets_priority(self) -> Dict[str, Any]:
        """Update priority for all tickets with ESCALATED status that might need priority adjustment."""
        results = {
            "updated_tickets": [],
            "total_updated": 0
        }

        # Get all escalated tickets
        escalated_tickets = await self.ticket_repo.get_all_tickets(
            status=TicketStatus.ESCALATED,
            limit=1000
        )

        updated_tickets = []

        for ticket in escalated_tickets:
            # Check if priority can be escalated further
            current_priority = ticket.priority
            new_priority = self._get_escalated_priority(current_priority)

            # Only update if priority changed (not already at maximum)
            if new_priority.value != current_priority:
                try:
                    ticket_update = TicketUpdate(priority=new_priority)
                    updated_ticket = await self.ticket_repo.update_ticket(ticket.id, ticket_update)

                    if updated_ticket:
                        updated_tickets.append({
                            "ticket_id": ticket.id,
                            "title": ticket.title,
                            "team": ticket.team,
                            "previous_priority": current_priority,
                            "new_priority": new_priority.value,
                            "updated_at": datetime.now(timezone.utc).isoformat()
                        })
                except Exception:
                    # Skip tickets that can't be updated
                    continue

        results["updated_tickets"] = updated_tickets
        results["total_updated"] = len(updated_tickets)

        return results

    async def escalate_tickets_by_time(self) -> Dict[str, Any]:
        """Escalate tickets that have been in their current priority for more than 5 seconds."""
        results = {
            "time_escalated_tickets": [],
            "total_escalated": 0
        }

        current_time = datetime.now(timezone.utc)
        threshold_seconds = 5

        # Get all non-assigned tickets (don't escalate Chelsea/Man City assigned tickets)
        all_tickets = await self.ticket_repo.get_all_tickets(limit=1000)

        escalated_tickets = []

        for ticket in all_tickets:
            # Skip tickets that are assigned (Chelsea/Man City)
            if ticket.assigned:
                continue

            # Skip tickets that are already resolved or closed
            if ticket.status in [TicketStatus.RESOLVED.value, TicketStatus.CLOSED.value]:
                continue

            # Check if ticket has been in current priority for more than 5 seconds
            time_since_update = current_time - ticket.updatedAt

            if time_since_update.total_seconds() > threshold_seconds:
                current_priority = ticket.priority

                # Special handling for Chelsea/Man City teams at HIGH priority
                if (ticket.team in [Team.CHELSEA.value, Team.MANCHESTER_CITY.value] and
                    current_priority == Priority.HIGH.value):

                    # Use AI to check for cost-related content
                    try:
                        ai_decision = await self.cost_detection_service.detect_cost_in_description(ticket.description)

                        # Log AI decision for monitoring
                        logging.info(f"AI Cost Decision - Ticket ID: {ticket.id}, Description: '{ticket.description[:100]}...', Decision: {ai_decision}")

                        if ai_decision == 2:
                            # AI detected cost - escalate to URGENT with assigned=False
                            new_priority = Priority.URGENT

                            ticket_update = TicketUpdate(
                                assigned=False,
                                priority=new_priority
                            )
                            updated_ticket = await self.ticket_repo.update_ticket(ticket.id, ticket_update)

                            if updated_ticket:
                                escalated_tickets.append({
                                    "ticket_id": ticket.id,
                                    "title": ticket.title,
                                    "team": ticket.team,
                                    "previous_priority": current_priority,
                                    "new_priority": new_priority.value,
                                    "assigned": False,
                                    "time_in_priority": time_since_update.total_seconds(),
                                    "escalation_type": "ai_cost_escalation",
                                    "escalated_at": datetime.now(timezone.utc).isoformat()
                                })
                        else:
                            # AI returned 1 - proceed with normal assignment/descalation
                            new_priority = self._get_descalated_priority(current_priority)
                            new_status = self._get_descalated_status(ticket.status)

                            ticket_update = TicketUpdate(
                                assigned=True,
                                priority=new_priority,
                                status=new_status
                            )
                            updated_ticket = await self.ticket_repo.update_ticket(ticket.id, ticket_update)

                            if updated_ticket:
                                escalated_tickets.append({
                                    "ticket_id": ticket.id,
                                    "title": ticket.title,
                                    "team": ticket.team,
                                    "previous_priority": current_priority,
                                    "new_priority": new_priority.value,
                                    "previous_status": ticket.status,
                                    "new_status": new_status.value,
                                    "assigned": True,
                                    "time_in_priority": time_since_update.total_seconds(),
                                    "escalation_type": "assignment_descalation",
                                    "escalated_at": datetime.now(timezone.utc).isoformat()
                                })
                    except Exception as e:
                        logging.error(f"Error in AI cost detection for ticket {ticket.id}: {str(e)}")
                        # Fall back to normal assignment/descalation if AI fails
                        new_priority = self._get_descalated_priority(current_priority)
                        new_status = self._get_descalated_status(ticket.status)

                        ticket_update = TicketUpdate(
                            assigned=True,
                            priority=new_priority,
                            status=new_status
                        )
                        updated_ticket = await self.ticket_repo.update_ticket(ticket.id, ticket_update)

                        if updated_ticket:
                            escalated_tickets.append({
                                "ticket_id": ticket.id,
                                "title": ticket.title,
                                "team": ticket.team,
                                "previous_priority": current_priority,
                                "new_priority": new_priority.value,
                                "previous_status": ticket.status,
                                "new_status": new_status.value,
                                "assigned": True,
                                "time_in_priority": time_since_update.total_seconds(),
                                "escalation_type": "assignment_descalation_fallback",
                                "escalated_at": datetime.now(timezone.utc).isoformat()
                            })

                else:
                    # Normal escalation for all other cases: LOW -> MEDIUM -> HIGH -> URGENT
                    new_priority = self._get_escalated_priority(current_priority)

                    # Only escalate if priority can be increased
                    if new_priority.value != current_priority:
                        try:
                            # Special handling for non-Chelsea/Man City teams at HIGH priority
                            if (ticket.team not in [Team.CHELSEA.value, Team.MANCHESTER_CITY.value] and
                                current_priority == Priority.HIGH.value):
                                # Move directly to URGENT for other teams at HIGH priority
                                new_priority = Priority.URGENT
                                escalation_type = "urgent_escalation"
                            else:
                                # Normal escalation progression
                                escalation_type = "normal_escalation"

                            ticket_update = TicketUpdate(priority=new_priority)
                            updated_ticket = await self.ticket_repo.update_ticket(ticket.id, ticket_update)

                            if updated_ticket:
                                escalated_tickets.append({
                                    "ticket_id": ticket.id,
                                    "title": ticket.title,
                                    "team": ticket.team,
                                    "previous_priority": current_priority,
                                    "new_priority": new_priority.value,
                                    "time_in_priority": time_since_update.total_seconds(),
                                    "escalation_type": escalation_type,
                                    "escalated_at": datetime.now(timezone.utc).isoformat()
                                })
                        except Exception:
                            # Skip tickets that can't be updated
                            continue

        results["time_escalated_tickets"] = escalated_tickets
        results["total_escalated"] = len(escalated_tickets)

        return results