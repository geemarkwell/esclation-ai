from typing import List, Optional, Dict, Any
from datetime import datetime
from prisma import Prisma
from prisma.models import Team

from app.teams.schemas import (
    TeamCreate,
    TeamUpdate,
    TeamResponse,
    EscalationRule
)
from app.teams.repository import TeamRepository


class TeamService:
    """Service for team business logic operations."""

    def __init__(self, db: Prisma):
        self.db = db
        self.team_repo = TeamRepository(db)

    def _to_team_response(self, team: Team) -> TeamResponse:
        """Convert Prisma Team to TeamResponse dataclass."""
        escalation_rules = self.team_repo.get_escalation_rules(team)

        return TeamResponse(
            id=team.id,
            name=team.name,
            escalation_rules=escalation_rules,
            is_active=team.isActive,
            created_at=team.createdAt,
            updated_at=team.updatedAt
        )

    async def create_team(self, team_data: TeamCreate) -> TeamResponse:
        """Create a new team."""
        team = await self.team_repo.create_team(team_data)
        return self._to_team_response(team)

    async def get_team(self, team_id: str) -> Optional[TeamResponse]:
        """Get a team by ID."""
        team = await self.team_repo.get_team_by_id(team_id)
        if not team:
            return None
        return self._to_team_response(team)

    async def get_team_by_name(self, name: str) -> Optional[TeamResponse]:
        """Get a team by name."""
        team = await self.team_repo.get_team_by_name(name)
        if not team:
            return None
        return self._to_team_response(team)

    async def get_teams(
        self,
        skip: int = 0,
        limit: int = 100,
        active_only: bool = True
    ) -> List[TeamResponse]:
        """Get all teams with optional filtering."""
        teams = await self.team_repo.get_all_teams(
            skip=skip,
            limit=limit,
            active_only=active_only
        )
        return [self._to_team_response(team) for team in teams]

    async def update_team(self, team_id: str, team_data: TeamUpdate) -> Optional[TeamResponse]:
        """Update a team."""
        existing_team = await self.team_repo.get_team_by_id(team_id)
        if not existing_team:
            return None

        updated_team = await self.team_repo.update_team(team_id, team_data)
        if not updated_team:
            return None

        return self._to_team_response(updated_team)

    async def delete_team(self, team_id: str) -> bool:
        """Delete a team."""
        return await self.team_repo.delete_team(team_id)

    async def get_escalation_rules_for_team(self, team_name: str) -> List[EscalationRule]:
        """Get escalation rules for a specific team."""
        team = await self.team_repo.get_team_by_name(team_name)
        if not team:
            return []

        return self.team_repo.get_escalation_rules(team)

    async def validate_team_exists(self, team_name: str) -> bool:
        """Check if a team exists and is active."""
        team = await self.team_repo.get_team_by_name(team_name)
        return team is not None and team.isActive