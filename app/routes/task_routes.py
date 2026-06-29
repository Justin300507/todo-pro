from fastapi import APIRouter, Depends, Query, Path, HTTPException, status, Response
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional, List as TypedList

from app.database import get_db
from app.models.tasks import Task
from app.models.lists import List  # noqa: F401  (used for type hinting only)
from app.utils.auth import get_current_user

# Pydantic schemas
from pydantic import BaseModel, Field, ConfigDict

task_router = APIRouter()

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1)
    description: Optional[str] = None
    due_date: Optional[str] = None  # ISO formatted string
    priority: Optional[int] = Field(None, ge=1, le=5)
    list_id: int = Field(..., ge=1)
    completed: Optional[bool] = False

    model_config = ConfigDict(from_attributes=True)

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1)
    description: Optional[str] = None
    due_date: Optional[str] = None
    priority: Optional[int] = Field(None, ge=1, le=5)
    completed: Optional[bool] = None

    model_config = ConfigDict(from_attributes=True)

class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    due_date: Optional[str]
    priority: Optional[int]
    completed: bool
    list_id: int

    model_config = ConfigDict(from_attributes=True)

# ---------------------------------------------------------------------------
# List Tasks
# ---------------------------------------------------------------------------
@task_router.get("/tasks", response_model=dict)
def list_tasks(
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    search: Optional[str] = Query(None, description="Search by title or description"),
    completed: Optional[bool] = Query(None, description="Filter by completion status"),
    db: Session = Depends(get_db),
    current_user: "User" = Depends(get_current_user),
):
    query = db.query(Task)
    if search:
        like_term = f"%{search}%"
        query = query.filter((Task.title.ilike(like_term)) | (Task.description.ilike(like_term)))
    if completed is not None:
        query = query.filter(Task.completed == completed)
    total = query.with_entities(func.count()).scalar()
    items = (
        query.offset(offset).limit(limit).all()
    )
    return {"items": items, "total": total}

# ---------------------------------------------------------------------------
# Get Task by ID
# ---------------------------------------------------------------------------
@task_router.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int = Path(..., ge=1),
    db: Session = Depends(get_db),
    current_user: "User" = Depends(get_current_user),
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

# ---------------------------------------------------------------------------
# Create Task
# ---------------------------------------------------------------------------
@task_router.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    task_in: TaskCreate,
    db: Session = Depends(get_db),
    current_user: "User" = Depends(get_current_user),
):
    # Ensure the referenced list exists (optional but good practice)
    list_obj = db.query(List).filter(List.id == task_in.list_id).first()
    if not list_obj:
        raise HTTPException(status_code=404, detail="List not found")
    new_task = Task(
        title=task_in.title,
        description=task_in.description,
        due_date=task_in.due_date,
        priority=task_in.priority,
        completed=task_in.completed or False,
        list_id=task_in.list_id,
        # Assuming Task has a user_id foreign key for ownership
        # The attribute is set only if it exists on the model.
    )
    # If the model defines a user_id column, set it
    if hasattr(new_task, "user_id"):
        setattr(new_task, "user_id", getattr(current_user, "id", None))
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task

# ---------------------------------------------------------------------------
# Update Task
# ---------------------------------------------------------------------------
@task_router.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(
    task_in: TaskUpdate,
    task_id: int = Path(..., ge=1),
    db: Session = Depends(get_db),
    current_user: "User" = Depends(get_current_user),
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    update_data = task_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task

# ---------------------------------------------------------------------------
# Delete Task
# ---------------------------------------------------------------------------
@task_router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int = Path(..., ge=1),
    db: Session = Depends(get_db),
    current_user: "User" = Depends(get_current_user),
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
