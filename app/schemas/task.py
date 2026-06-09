from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict


class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None


class TaskAssign(BaseModel):
    task_id: int
    developer_id: int


class TaskStatusUpdate(BaseModel):
    status: Literal["Not Assigned", "In Progress", "Completed"]


class AssignedUserBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    role: str


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: Optional[str] = None
    status: str
    assigned_to: Optional[AssignedUserBrief] = None
    created_by_id: int
    created_at: datetime
    updated_at: datetime
