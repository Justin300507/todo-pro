from typing import Optional

from pydantic import BaseModel, Field, ConfigDict

class SeedCreate(BaseModel):
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    model_config = ConfigDict(from_attributes=True)

class SeedUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1)
    description: Optional[str] = Field(default=None, min_length=1)
    model_config = ConfigDict(from_attributes=True)

class SeedResponse(BaseModel):
    id: int
    title: Optional[str] = None
    description: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

# Auth related schemas (included here as required)

