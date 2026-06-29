from fastapi import APIRouter, Depends, HTTPException, Query, Path, status
from sqlalchemy.orm import Session
from typing import Optional, List, Any

from pydantic import BaseModel, EmailStr, Field, ConfigDict

from app.database import get_db
from app.models.users import User
from app.utils.auth import get_current_user, get_password_hash

# ---------------------------------------------------------------------------
# Pydantic schemas used by this router
# ---------------------------------------------------------------------------

class UserRead(BaseModel):
    id: int
    email: EmailStr
    username: str
    display_name: Optional[str] = None
    role: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

class UserCreateSchema(BaseModel):
    email: EmailStr = Field(..., min_length=1)
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=8)
    display_name: Optional[str] = None
    role: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

class UserUpdateSchema(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = Field(default=None, min_length=1)
    password: Optional[str] = Field(default=None, min_length=8)
    display_name: Optional[str] = None
    role: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

# ---------------------------------------------------------------------------
# Router definition
# ---------------------------------------------------------------------------

user_router = APIRouter()

# ---------------------------------------------------------------------------
# Helper - admin check
# ---------------------------------------------------------------------------

def _ensure_admin(current_user: Any = Depends(get_current_user)) -> User:
    if getattr(current_user, "role", None) != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required",
        )
    return current_user

# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@user_router.get("/users", response_model=dict)
def list_users(
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    _: Any = Depends(_ensure_admin),
):
    total = db.query(User).count()
    users = (
        db.query(User)
        .offset(offset)
        .limit(limit)
        .all()
    )
    return {"items": users, "total": total}

@user_router.get("/users/{user_id}", response_model=UserRead)
def get_user(
    user_id: int = Path(..., ge=1),
    db: Session = Depends(get_db),
    _: Any = Depends(_ensure_admin),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@user_router.post("/users", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(
    user_in: UserCreateSchema,
    db: Session = Depends(get_db),
    _: Any = Depends(_ensure_admin),
):
    # Ensure email uniqueness
    existing = db.query(User).filter(User.email == user_in.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_password = get_password_hash(user_in.password)
    user = User(
        email=user_in.email,
        password=hashed_password,
        full_name=user_in.display_name,
        role=user_in.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@user_router.put("/users/{user_id}", response_model=UserRead)
def update_user(
    user_in: UserUpdateSchema,
    user_id: int = Path(..., ge=1),
    db: Session = Depends(get_db),
    _: Any = Depends(_ensure_admin),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user_in.email is not None:
        # Check for duplicate email
        duplicate = (
            db.query(User)
            .filter(User.email == user_in.email, User.id != user_id)
            .first()
        )
        if duplicate:
            raise HTTPException(status_code=400, detail="Email already in use")
        user.email = user_in.email
    if user_in.username is not None:
        user.username = user_in.username
    if user_in.password is not None:
        user.password = get_password_hash(user_in.password)
    if user_in.display_name is not None:
        user.display_name = user_in.display_name
    if user_in.role is not None:
        user.role = user_in.role

    db.add(user)
    db.commit()
    db.refresh(user)
    return user