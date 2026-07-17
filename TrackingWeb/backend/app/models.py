from pydantic import BaseModel
from datetime import datetime
from typing import Literal


class TrackingItem(BaseModel):
    id: str
    name: str
    status: Literal["pending", "in-progress", "completed"]
    createdAt: str
    updatedAt: str


class ApiResponse(BaseModel):
    code: int
    message: str
    data: any = None
