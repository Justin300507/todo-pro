from typing import Optional
from pydantic import BaseModel, Field, ConfigDict

class StatsCreate(BaseModel):
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)

class StatsUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None

class StatsResponse(BaseModel):
    id: int
    title: Optional[str] = None
    description: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
