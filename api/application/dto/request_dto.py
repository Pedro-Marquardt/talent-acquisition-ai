from typing import Optional
from pydantic import BaseModel, Field
from uuid import uuid4


class RequestDTO(BaseModel):
    query: Optional[str] = None
    request_id: str = Field(default_factory=lambda: str(uuid4()))
    user_id: str
