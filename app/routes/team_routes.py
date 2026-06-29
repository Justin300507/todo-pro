from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select, func

from app.database import get_db
from app.models.team import Team
from app.schemas.team import TeamCreate, TeamUpdate, TeamResponse

# Exported router following the convention {resource}_router
team_router = APIRouter(prefix="/teams", tags=["teams"])

@team_router.get("/", response_model=list[TeamResponse])
def list_teams(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """Return a paginated list of teams.
    The total number of teams is obtained via a separate COUNT query to avoid
    the SQLAlchemy warning about coercing a Subquery into a SELECT.
    """
    total = db.execute(select(func.count()).select_from(Team)).scalar()
    query = db.execute(select(Team).offset(skip).limit(limit)).scalars()
    teams = list(query)
    # The caller can compute pagination based on the length of the returned list
    # and the total count if needed. Returning only the list keeps the response
    # model simple.
    return teams

@team_router.get("/{team_id}", response_model=TeamResponse)
def get_team(team_id: int, db: Session = Depends(get_db)):
    team = db.get(Team, team_id)
    if not team:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
    return team

@team_router.post("/", response_model=TeamResponse, status_code=status.HTTP_201_CREATED)
def create_team(team_in: TeamCreate, db: Session = Depends(get_db)):
    # The schema uses 'title' while the model column is named 'name'.
    data = team_in.dict()
    if "title" in data:
        data["name"] = data.pop("title")
    new_team = Team(**data)
    db.add(new_team)
    try:
        db.commit()
        db.refresh(new_team)
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc))
    return new_team

@team_router.put("/{team_id}", response_model=TeamResponse)
def update_team(team_id: int, team_in: TeamUpdate, db: Session = Depends(get_db)):
    team = db.get(Team, team_id)
    if not team:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
    updates = team_in.dict(exclude_unset=True)
    if "title" in updates:
        updates["name"] = updates.pop("title")
    for field, value in updates.items():
        setattr(team, field, value)
    try:
        db.commit()
        db.refresh(team)
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc))
    return team

@team_router.delete("/{team_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_team(team_id: int, db: Session = Depends(get_db)):
    team = db.get(Team, team_id)
    if not team:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
    db.delete(team)
    try:
        db.commit()
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc))
    return None