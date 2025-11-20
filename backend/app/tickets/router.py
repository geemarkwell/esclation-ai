from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from prisma import Prisma

from app.shared.database import get_database
from app.tickets.service import TicketService
from app.tickets.schemas import (
    TicketCreate,
    TicketUpdate,
    TicketResponse,
    TicketStatus,
    Priority,
    BoardResponse
)


router = APIRouter(prefix="/tickets", tags=["tickets"])


def get_ticket_service(db: Prisma = Depends(get_database)) -> TicketService:
    """Dependency injection for TicketService."""
    return TicketService(db)


# Ticket CRUD Operations
@router.post("/", response_model=TicketResponse)
async def create_ticket(
    ticket_data: TicketCreate,
    service: TicketService = Depends(get_ticket_service)
) -> TicketResponse:
    """Create a new ticket."""
    return await service.create_ticket(ticket_data)


@router.get("/{ticket_id}", response_model=TicketResponse)
async def get_ticket(
    ticket_id: str,
    service: TicketService = Depends(get_ticket_service)
) -> TicketResponse:
    """Get a ticket by ID."""
    ticket = await service.get_ticket(ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@router.get("/", response_model=List[TicketResponse])
async def get_tickets(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[TicketStatus] = None,
    priority: Optional[Priority] = None,
    category: Optional[str] = None,
    team: Optional[str] = None,
    service: TicketService = Depends(get_ticket_service)
) -> List[TicketResponse]:
    """Get all tickets with optional filtering."""
    return await service.get_tickets(
        skip=skip,
        limit=limit,
        status=status,
        priority=priority,
        category=category,
        team=team
    )


@router.put("/{ticket_id}", response_model=TicketResponse)
async def update_ticket(
    ticket_id: str,
    ticket_data: TicketUpdate,
    service: TicketService = Depends(get_ticket_service)
) -> TicketResponse:
    """Update a ticket."""
    ticket = await service.update_ticket(ticket_id, ticket_data)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@router.delete("/{ticket_id}")
async def delete_ticket(
    ticket_id: str,
    service: TicketService = Depends(get_ticket_service)
) -> dict:
    """Delete a ticket."""
    success = await service.delete_ticket(ticket_id)
    if not success:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return {"message": "Ticket deleted successfully"}


# Board and Analytics
@router.get("/board/view", response_model=BoardResponse)
async def get_board(
    service: TicketService = Depends(get_ticket_service)
) -> BoardResponse:
    """Get the complete urgency board view."""
    return await service.get_board_view()


@router.get("/analytics/summary")
async def get_analytics(
    service: TicketService = Depends(get_ticket_service)
) -> dict:
    """Get comprehensive ticket analytics."""
    return await service.get_ticket_analytics()


@router.get("/{ticket_id}/history")
async def get_ticket_history(
    ticket_id: str,
    service: TicketService = Depends(get_ticket_service)
) -> dict:
    """Get complete history for a specific ticket."""
    history = await service.get_ticket_history(ticket_id)
    if not history:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return history




