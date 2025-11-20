from datetime import datetime
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum


class EscalationCondition(str, Enum):
    """Conditions that can trigger escalation."""
    TIME_THRESHOLD = "TIME_THRESHOLD"
    STATUS_CHANGE = "STATUS_CHANGE"
    PRIORITY_LEVEL = "PRIORITY_LEVEL"


@dataclass
class EscalationRule:
    """Individual escalation rule within a team."""
    condition: EscalationCondition
    threshold_minutes: Optional[int] = None
    from_status: Optional[str] = None
    to_status: str = "ESCALATED"
    priority_trigger: Optional[str] = None


@dataclass
class TeamCreate:
    """Schema for creating a new team."""
    name: str
    escalation_rules: List[EscalationRule]
    is_active: bool = True

    def __post_init__(self):
        if not (1 <= len(self.name) <= 100):
            raise ValueError("Team name must be between 1-100 characters")


@dataclass
class TeamUpdate:
    """Schema for updating a team."""
    name: Optional[str] = None
    escalation_rules: Optional[List[EscalationRule]] = None
    is_active: Optional[bool] = None

    def __post_init__(self):
        if self.name is not None and not (1 <= len(self.name) <= 100):
            raise ValueError("Team name must be between 1-100 characters")


@dataclass
class TeamResponse:
    """Response schema for team data."""
    id: str
    name: str
    escalation_rules: List[EscalationRule]
    is_active: bool
    created_at: datetime
    updated_at: datetime


@dataclass
class EscalationRequest:
    """Request schema for ticket escalation."""
    ticket_id: str
    team_name: str
    reason: Optional[str] = None


@dataclass
class EscalationResponse:
    """Response schema for escalation results."""
    ticket_id: str
    team_name: str
    from_status: str
    to_status: str
    reason: str
    escalated_at: datetime
    success: bool