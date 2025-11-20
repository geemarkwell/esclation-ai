from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from prisma import Prisma

from app.shared.database import get_database
from app.teams.service import TeamService
from app.teams.schemas import (
    TeamCreate,
    TeamUpdate,
    TeamResponse
)


router = APIRouter(prefix="/teams", tags=["teams"])


def get_team_service(db: Prisma = Depends(get_database)) -> TeamService:
    """Dependency injection for TeamService."""
    return TeamService(db)


@router.post("/", response_model=TeamResponse)
async def create_team(
    team_data: TeamCreate,
    service: TeamService = Depends(get_team_service)
) -> TeamResponse:
    """Create a new team."""
    return await service.create_team(team_data)


@router.get("/{team_id}", response_model=TeamResponse)
async def get_team(
    team_id: str,
    service: TeamService = Depends(get_team_service)
) -> TeamResponse:
    """Get a team by ID."""
    team = await service.get_team(team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return team


@router.get("/", response_model=List[TeamResponse])
async def get_teams(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    active_only: bool = Query(True),
    service: TeamService = Depends(get_team_service)
) -> List[TeamResponse]:
    """Get all teams with optional filtering."""
    return await service.get_teams(
        skip=skip,
        limit=limit,
        active_only=active_only
    )


@router.get("/name/{team_name}", response_model=TeamResponse)
async def get_team_by_name(
    team_name: str,
    service: TeamService = Depends(get_team_service)
) -> TeamResponse:
    """Get a team by name."""
    team = await service.get_team_by_name(team_name)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return team


@router.put("/{team_id}", response_model=TeamResponse)
async def update_team(
    team_id: str,
    team_data: TeamUpdate,
    service: TeamService = Depends(get_team_service)
) -> TeamResponse:
    """Update a team."""
    team = await service.update_team(team_id, team_data)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return team


@router.delete("/{team_id}")
async def delete_team(
    team_id: str,
    service: TeamService = Depends(get_team_service)
) -> dict:
    """Delete a team."""
    success = await service.delete_team(team_id)
    if not success:
        raise HTTPException(status_code=404, detail="Team not found")
    return {"message": "Team deleted successfully"}