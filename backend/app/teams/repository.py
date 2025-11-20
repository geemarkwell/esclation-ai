from typing import List, Optional
import json
from prisma import Prisma
from prisma.models import Team

from app.teams.schemas import (
    TeamCreate,
    TeamUpdate,
    EscalationRule
)


class TeamRepository:
    """Repository for team data access operations."""

    def __init__(self, db: Prisma):
        self.db = db

    def _serialize_escalation_rules(self, rules: List[EscalationRule]) -> str:
        """Convert escalation rules to JSON string for database storage."""
        rules_dict = []
        for rule in rules:
            rule_dict = {
                "condition": rule.condition.value,
                "threshold_minutes": rule.threshold_minutes,
                "from_status": rule.from_status,
                "to_status": rule.to_status,
                "priority_trigger": rule.priority_trigger
            }
            rules_dict.append(rule_dict)
        return json.dumps(rules_dict)

    def _deserialize_escalation_rules(self, rules_json: str) -> List[EscalationRule]:
        """Convert JSON string to escalation rules list."""
        try:
            rules_data = json.loads(rules_json)
            rules = []
            for rule_data in rules_data:
                rule = EscalationRule(
                    condition=rule_data["condition"],
                    threshold_minutes=rule_data.get("threshold_minutes"),
                    from_status=rule_data.get("from_status"),
                    to_status=rule_data["to_status"],
                    priority_trigger=rule_data.get("priority_trigger")
                )
                rules.append(rule)
            return rules
        except (json.JSONDecodeError, KeyError) as e:
            # Return empty list if JSON is invalid
            return []

    async def create_team(self, team_data: TeamCreate) -> Team:
        """Create a new team."""
        escalation_rules_json = self._serialize_escalation_rules(team_data.escalation_rules)

        team = await self.db.team.create(
            data={
                "name": team_data.name,
                "escalationRules": escalation_rules_json,
                "isActive": team_data.is_active
            }
        )
        return team

    async def get_team_by_id(self, team_id: str) -> Optional[Team]:
        """Get a team by ID."""
        return await self.db.team.find_unique(
            where={"id": team_id}
        )

    async def get_team_by_name(self, name: str) -> Optional[Team]:
        """Get a team by name."""
        return await self.db.team.find_unique(
            where={"name": name}
        )

    async def get_all_teams(
        self,
        skip: int = 0,
        limit: int = 100,
        active_only: bool = True
    ) -> List[Team]:
        """Get all teams with optional filtering."""
        where_clause = {}
        if active_only:
            where_clause["isActive"] = True

        teams = await self.db.team.find_many(
            where=where_clause,
            skip=skip,
            take=limit,
            order={"createdAt": "desc"}
        )
        return teams

    async def update_team(self, team_id: str, team_data: TeamUpdate) -> Optional[Team]:
        """Update a team."""
        update_data = {}

        if team_data.name is not None:
            update_data["name"] = team_data.name
        if team_data.is_active is not None:
            update_data["isActive"] = team_data.is_active
        if team_data.escalation_rules is not None:
            update_data["escalationRules"] = self._serialize_escalation_rules(team_data.escalation_rules)

        if not update_data:
            return None

        team = await self.db.team.update(
            where={"id": team_id},
            data=update_data
        )
        return team

    async def delete_team(self, team_id: str) -> bool:
        """Delete a team."""
        try:
            await self.db.team.delete(
                where={"id": team_id}
            )
            return True
        except Exception:
            return False

    def get_escalation_rules(self, team: Team) -> List[EscalationRule]:
        """Get escalation rules from team object."""
        return self._deserialize_escalation_rules(team.escalationRules)