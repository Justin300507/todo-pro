from fastapi import APIRouter, Depends, HTTPException, Query, Path, status
from sqlalchemy.orm import Session, selectinload
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict

from app.database import get_db
from app.utils.auth import get_current_user, oauth2_scheme

# Lazy import of models to avoid circular imports at module load time
# (models are imported elsewhere in the project, e.g., main.py)

membership_router = APIRouter()

# ---------- Pydantic Schemas ----------

class MembershipCreate(BaseModel):
    team_id: int
    role: str = Field(min_length=1)

    model_config = ConfigDict(from_attributes=True)

class MembershipUpdate(BaseModel):
    role: Optional[str] = Field(default=None, min_length=1)

    model_config = ConfigDict(from_attributes=True)

class MembershipResponse(BaseModel):
    id: int
    user_id: int
    team_id: int
    role: str

    model_config = ConfigDict(from_attributes=True)

# ---------- Helper Functions ----------

def _get_models():
    """Import SQLAlchemy models at call time to keep the top‑level import list tidy."""
    from app.models.memberships import Memberships
    from app.models.team import Team  # assuming the file is named team.py
    from app.models.user import User
    return Memberships, Team, User

# ---------- Endpoints ----------

@membership_router.get("/memberships", response_model=dict)
def list_memberships(
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: "User" = Depends(get_current_user),
):
    Memberships, _, _ = _get_models()
    total = db.query(Memberships).filter(Memberships.user_id == current_user.id).count()
    records = (
        db.query(Memberships)
        .filter(Memberships.user_id == current_user.id)
        .offset(offset)
        .limit(limit)
        .all()
    )
    items: List[MembershipResponse] = [MembershipResponse.model_validate(m, from_attributes=True) for m in records]
    return {"items": items, "total": total}

@membership_router.get("/memberships/{membership_id}", response_model=MembershipResponse)
def get_membership(
    membership_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: "User" = Depends(get_current_user),
):
    Memberships, _, _ = _get_models()
    membership = (
        db.query(Memberships)
        .filter(Memberships.id == membership_id)
        .first()
    )
    if not membership:
        raise HTTPException(status_code=404, detail="Not found")
    if membership.user_id != current_user.id and getattr(current_user, "role", None) != "admin":
        raise HTTPException(status_code=403, detail="Forbidden")
    return MembershipResponse.model_validate(membership, from_attributes=True)

@membership_router.post("/memberships", response_model=MembershipResponse, status_code=status.HTTP_201_CREATED)
def create_membership(
    payload: MembershipCreate,
    db: Session = Depends(get_db),
    current_user: "User" = Depends(get_current_user),
):
    Memberships, _, _ = _get_models()
    # Ensure the team exists
    from app.models.team import Team  # noqa: E501
    team = db.query(Team).filter(Team.id == payload.team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    # Prevent duplicate membership
    existing = (
        db.query(Memberships)
        .filter(Memberships.user_id == current_user.id, Memberships.team_id == payload.team_id)
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Membership already exists")
    new_membership = Memberships(
        user_id=current_user.id,
        team_id=payload.team_id,
        role=payload.role,
    )
    db.add(new_membership)
    db.commit()
    db.refresh(new_membership)
    return MembershipResponse.model_validate(new_membership, from_attributes=True)

@membership_router.put("/memberships/{membership_id}", response_model=MembershipResponse)
def update_membership(
    payload: MembershipUpdate,
    membership_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: "User" = Depends(get_current_user),
):
    Memberships, _, _ = _get_models()
    membership = db.query(Memberships).filter(Memberships.id == membership_id).first()
    if not membership:
        raise HTTPException(status_code=404, detail="Not found")
    if membership.user_id != current_user.id and getattr(current_user, "role", None) != "admin":
        raise HTTPException(status_code=403, detail="Forbidden")
    if payload.role is not None:
        membership.role = payload.role
    db.commit()
    db.refresh(membership)
    return MembershipResponse.model_validate(membership, from_attributes=True)

@membership_router.delete("/memberships/{membership_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_membership(
    membership_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: "User" = Depends(get_current_user),
):
    Memberships, _, _ = _get_models()
    membership = db.query(Memberships).filter(Memberships.id == membership_id).first()
    if not membership:
        raise HTTPException(status_code=404, detail="Not found")
    if membership.user_id != current_user.id and getattr(current_user, "role", None) != "admin":
        raise HTTPException(status_code=403, detail="Forbidden")
    db.delete(membership)
    db.commit()
    return None

@membership_router.put("/teams/{team_id}/members/{user_id}", response_model=MembershipResponse)
def change_member_role(
    payload: MembershipUpdate,
    team_id: int = Path(..., gt=0),
    user_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: "User" = Depends(get_current_user),
):
    # Only admins can change other users' roles
    if getattr(current_user, "role", None) != "admin":
        raise HTTPException(status_code=403, detail="Admin privileges required")
    Memberships, _, _ = _get_models()
    membership = (
        db.query(Memberships)
        .filter(Memberships.team_id == team_id, Memberships.user_id == user_id)
        .first()
    )
    if not membership:
        raise HTTPException(status_code=404, detail="Membership not found")
    if payload.role is None:
        raise HTTPException(status_code=400, detail="Role field is required")
    membership.role = payload.role
    db.commit()
    db.refresh(membership)
    return MembershipResponse.model_validate(membership, from_attributes=True)
