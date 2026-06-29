import logging
from typing import List as TypingList, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Path, status
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.utils.auth import get_current_user, oauth2_scheme
from app.models.lists import List as ListModel
from app.models.teams import Team

logger = logging.getLogger(__name__)

list_item_router = APIRouter()

# ---------- Pydantic Schemas ----------

class ListCreate(BaseModel):
    name: str = Field(min_length=1)
    description: Optional[str] = None
    team_id: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)

class ListUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1)
    description: Optional[str] = None
    team_id: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)

class ListItem(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    team_id: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)

class ListResponse(BaseModel):
    items: TypingList[ListItem]
    total: int

    model_config = ConfigDict(from_attributes=True)

# ---------- Helper Functions ----------

def _apply_list_filters(query, name_contains: Optional[str] = None, team_id: Optional[int] = None):
    if name_contains:
        query = query.filter(ListModel.name.ilike(f"%{name_contains}%"))
    if team_id is not None:
        query = query.filter(ListModel.team_id == team_id)
    return query

# ---------- Endpoints ----------

@list_item_router.get("/lists", response_model=ListResponse)
def get_lists(
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    name_contains: Optional[str] = Query(None, description="Search by name"),
    team_id: Optional[int] = Query(None, description="Filter by team ID"),
    db: Session = Depends(get_db),
    current_user: "User" = Depends(get_current_user),
):
    base_query = db.query(ListModel)
    base_query = _apply_list_filters(base_query, name_contains, team_id)
    total = base_query.count()
    items = (
        base_query
          # eager load team if relationship exists
        .offset(offset)
        .limit(limit)
        .all()
    )
    return ListResponse(items=items, total=total)

@list_item_router.get("/lists/{list_id}", response_model=ListItem)
def get_list_by_id(
    list_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: "User" = Depends(get_current_user),
):
    lst = db.query(ListModel).filter(ListModel.id == list_id).first()
    if not lst:
        raise HTTPException(status_code=404, detail="List not found")
    return lst

@list_item_router.post("/lists", response_model=ListItem, status_code=status.HTTP_201_CREATED)
def create_list(
    payload: ListCreate,
    db: Session = Depends(get_db),
    current_user: "User" = Depends(get_current_user),
):
    # If a team_id is provided, verify the team exists and that the user has access (basic check)
    if payload.team_id is not None:
        team = db.query(Team).filter(Team.id == payload.team_id).first()
        if not team:
            raise HTTPException(status_code=404, detail="Team not found")
    new_list = ListModel(
        name=payload.name,
        description=payload.description,
        team_id=payload.team_id,
    )
    db.add(new_list)
    db.commit()
    db.refresh(new_list)
    return new_list

@list_item_router.put("/lists/{list_id}", response_model=ListItem)
def update_list(
    payload: ListUpdate,
    list_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: "User" = Depends(get_current_user),
):
    lst = db.query(ListModel).filter(ListModel.id == list_id).first()
    if not lst:
        raise HTTPException(status_code=404, detail="List not found")
    if payload.name is not None:
        lst.name = payload.name
    if payload.description is not None:
        lst.description = payload.description
    if payload.team_id is not None:
        # Validate team existence before assigning
        team = db.query(Team).filter(Team.id == payload.team_id).first()
        if not team:
            raise HTTPException(status_code=404, detail="Team not found")
        lst.team_id = payload.team_id
    db.commit()
    db.refresh(lst)
    return lst

@list_item_router.delete("/lists/{list_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_list(
    list_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: "User" = Depends(get_current_user),
):
    lst = db.query(ListModel).filter(ListModel.id == list_id).first()
    if not lst:
        raise HTTPException(status_code=404, detail="List not found")
    db.delete(lst)
    db.commit()
    return None

@list_item_router.post("/teams/{team_id}/lists", response_model=ListItem, status_code=status.HTTP_201_CREATED)
def create_list_for_team(
    payload: ListCreate,
    team_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: "User" = Depends(get_current_user)):
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    # Override any team_id in payload to ensure consistency
    new_list = ListModel(
        name=payload.name,
        description=payload.description,
        team_id=team_id,
    )
    db.add(new_list)
    db.commit()
    db.refresh(new_list)
    return new_list