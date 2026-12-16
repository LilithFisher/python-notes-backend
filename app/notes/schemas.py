from datetime import datetime
from pydantic import BaseModel, Field


class NoteCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    category_id: int | None = None


class NoteUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    content: str | None = Field(default=None, min_length=1)
    category_id: int | None = None


class NoteResponse(BaseModel):
    id: int
    title: str
    content: str
    user_id: int
    category_id: int | None
    created_at: datetime
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}
