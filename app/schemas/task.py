import datetime
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class _TaskCreate(BaseModel):
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    due_date: Optional[datetime.datetime] = None
    priority: Optional[int] = None
    completed: Optional[bool] = None


class _TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1)
    description: Optional[str] = Field(default=None, min_length=1)
    due_date: Optional[datetime.datetime] = None
    priority: Optional[int] = None
    completed: Optional[bool] = None


class _TaskResponse(BaseModel):
    id: int
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[datetime.datetime] = None
    priority: Optional[int] = None
    completed: Optional[bool] = None

    model_config = ConfigDict(from_attributes=True)

# Export public aliases matching original schema names
TaskCreate = _TaskCreate
TaskUpdate = _TaskUpdate
TaskResponse = _TaskResponse

__all__ = ["TaskCreate", "TaskUpdate", "TaskResponse"]
