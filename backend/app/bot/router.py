from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query
from prisma import Prisma

from app.shared.database import get_database
from app.bot.service import BotService
from app.bot.schemas import (
    TicketStatusResponse,
    StatusSummaryResponse,
    BotStatusRequest
)
from app.tickets.schemas import TicketStatus
from app.teams.schemas import EscalationRequest, EscalationResponse


router = APIRouter(prefix="/bot", tags=["bot"])


def get_bot_service(db: Prisma = Depends(get_database)) -> BotService:
    """Dependency injection for BotService."""
    return BotService(db)


@router.get("/status/{ticket_id}", response_model=TicketStatusResponse)
async def get_ticket_status(
    ticket_id: str,
    service: BotService = Depends(get_bot_service)
) -> TicketStatusResponse:
    """Get the status of a specific ticket."""
    status_info = await service.get_ticket_status(ticket_id)
    if not status_info:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return status_info


@router.get("/status", response_model=List[TicketStatusResponse])
async def get_all_ticket_statuses(
    status_filter: Optional[TicketStatus] = Query(None, description="Filter by specific status"),
    service: BotService = Depends(get_bot_service)
) -> List[TicketStatusResponse]:
    """Get status information for all tickets, optionally filtered by status."""
    return await service.get_all_ticket_statuses(status_filter)


@router.get("/summary", response_model=StatusSummaryResponse)
async def get_status_summary(
    service: BotService = Depends(get_bot_service)
) -> StatusSummaryResponse:
    """Get a comprehensive summary of all ticket statuses."""
    return await service.get_status_summary()


@router.post("/query")
async def process_bot_query(
    request: BotStatusRequest,
    service: BotService = Depends(get_bot_service)
) -> Dict[str, Any]:
    """Process a flexible bot query for ticket status information."""
    return await service.process_bot_request(request)


@router.post("/escalate", response_model=EscalationResponse)
async def escalate_ticket(
    request: EscalationRequest,
    service: BotService = Depends(get_bot_service)
) -> EscalationResponse:
    """Escalate a ticket based on team rules."""
    try:
        return await service.escalate_ticket_by_team(
            ticket_id=request.ticket_id,
            team_name=request.team_name,
            reason=request.reason
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/escalate/bulk/{team_name}", response_model=List[EscalationResponse])
async def bulk_escalate_team_tickets(
    team_name: str,
    service: BotService = Depends(get_bot_service)
) -> List[EscalationResponse]:
    """Check and escalate all tickets for a team based on team rules."""
    try:
        return await service.check_and_escalate_tickets_by_team(team_name)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/escalation-candidates/{team_name}", response_model=List[TicketStatusResponse])
async def get_escalation_candidates(
    team_name: str,
    service: BotService = Depends(get_bot_service)
) -> List[TicketStatusResponse]:
    """Get tickets that are candidates for escalation based on team rules."""
    try:
        return await service.get_escalation_candidates(team_name)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/escalate/chelsea-manchester-city")
async def escalate_chelsea_and_manchester_city_tickets(
    service: BotService = Depends(get_bot_service)
) -> Dict[str, Any]:
    """Assign and descale all tickets for Chelsea and Manchester City teams."""
    return await service.check_and_escalate_chelsea_and_manchester_city()


@router.post("/escalate/time-based")
async def escalate_tickets_by_time(
    service: BotService = Depends(get_bot_service)
) -> Dict[str, Any]:
    """Escalate tickets that have been in their current priority for more than 10 seconds."""
    return await service.escalate_tickets_by_time()


@router.get("/health")
async def bot_health_check() -> Dict[str, str]:
    """Bot module health check endpoint."""
    return {"status": "healthy", "module": "bot", "version": "1.0.0"}