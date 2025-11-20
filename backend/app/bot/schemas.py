from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from datetime import datetime

from app.tickets.schemas import TicketStatus


@dataclass
class TicketStatusResponse:
    """Response model for ticket status information."""
    ticket_id: str
    status: TicketStatus
    title: str
    priority: str
    category: str
    created_at: datetime
    updated_at: datetime


@dataclass
class StatusSummaryResponse:
    """Response model for status summary across all tickets."""
    total_tickets: int
    status_breakdown: Dict[str, int]
    tickets_by_status: Dict[str, List[TicketStatusResponse]]


@dataclass
class BotStatusRequest:
    """Request model for bot status queries."""
    ticket_id: Optional[str] = None
    status_filter: Optional[TicketStatus] = None
    include_summary: bool = True