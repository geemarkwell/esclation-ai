from datetime import datetime
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
from enum import Enum


class TicketStatus(str, Enum):
    OPEN = "OPEN"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"
    RESOLVED = "RESOLVED"
    ESCALATED = "ESCALATED"
    DESCALATED = "DESCALATED"
    CLOSED = "CLOSED"


class Priority(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    URGENT = "URGENT"


class Team(str, Enum):
    MANCHESTER_CITY = "Manchester City"
    ARSENAL = "Arsenal"
    LIVERPOOL = "Liverpool"
    ASTON_VILLA = "Aston Villa"
    TOTTENHAM_HOTSPUR = "Tottenham Hotspur"
    CHELSEA = "Chelsea"
    NEWCASTLE_UNITED = "Newcastle United"
    MANCHESTER_UNITED = "Manchester United"
    WEST_HAM_UNITED = "West Ham United"
    BRIGHTON_HOVE_ALBION = "Brighton & Hove Albion"



@dataclass
class TicketCreate:
    title: str
    description: str
    category: str
    team: Team
    priority: Priority = Priority.LOW
    assigned: bool = False

    def __post_init__(self):
        if not (1 <= len(self.title) <= 200):
            raise ValueError("Title must be between 1-200 characters")
        if not (1 <= len(self.description) <= 2000):
            raise ValueError("Description must be between 1-2000 characters")
        if not (1 <= len(self.category) <= 100):
            raise ValueError("Category must be between 1-100 characters")


@dataclass
class TicketUpdate:
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TicketStatus] = None
    priority: Optional[Priority] = None
    category: Optional[str] = None
    team: Optional[Team] = None
    assigned: Optional[bool] = None

    def __post_init__(self):
        if self.title is not None and not (1 <= len(self.title) <= 200):
            raise ValueError("Title must be between 1-200 characters")
        if self.description is not None and not (1 <= len(self.description) <= 2000):
            raise ValueError("Description must be between 1-2000 characters")
        if self.category is not None and not (1 <= len(self.category) <= 100):
            raise ValueError("Category must be between 1-100 characters")


@dataclass
class TicketResponse:
    id: str
    title: str
    description: str
    status: TicketStatus
    priority: Priority
    category: str
    team: Team
    assigned: bool
    created_at: datetime
    updated_at: datetime




@dataclass
class BoardResponse:
    total_tickets: int
    open_tickets: int
    high_priority_tickets: int
    critical_tickets: int
    escalated_tickets: int
    resolved_tickets: int
    tickets: List[TicketResponse]


@dataclass
class TicketTemplate:
    base_title: str
    base_description: str
    category: str
    team: Team
    priority: Priority = Priority.LOW
    variations: List[Dict[str, Any]] = field(default_factory=list)

    def __post_init__(self):
        if not (1 <= len(self.base_title) <= 200):
            raise ValueError("Base title must be between 1-200 characters")
        if not (1 <= len(self.base_description) <= 2000):
            raise ValueError("Base description must be between 1-2000 characters")
        if not (1 <= len(self.category) <= 100):
            raise ValueError("Category must be between 1-100 characters")


@dataclass
class BulkTicketRequest:
    tickets: List[TicketCreate] = field(default_factory=list)
    template: Optional[TicketTemplate] = None
    batch_size: int = 10

    def __post_init__(self):
        if self.batch_size < 1 or self.batch_size > 100:
            raise ValueError("Batch size must be between 1-100")
        if not self.tickets and not self.template:
            raise ValueError("Either tickets list or template must be provided")


@dataclass
class BulkTicketResult:
    created_tickets: List[TicketResponse]
    failed_tickets: List[Dict[str, Any]]
    total_requested: int
    total_created: int
    total_failed: int