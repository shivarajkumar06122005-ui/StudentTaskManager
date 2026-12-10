from pydantic import BaseModel, Field, ConfigDict, model_validator
from datetime import datetime

class SubtaskCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)

class SubtaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=100)
    completed: bool | None = None

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")

        if "title" in self.model_fields_set and self.title is None:
            raise ValueError("Title cannot be null")

        if "completed" in self.model_fields_set and self.completed is None:
            raise ValueError("Completed cannot be null")

        return self

class SubtaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    title: str
    completed: bool
    task_id: int
    created_at: datetime