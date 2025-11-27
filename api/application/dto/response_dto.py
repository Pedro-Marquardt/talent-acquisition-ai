from typing import Optional, List, Dict
from pydantic import BaseModel
from api.application.dto.request_dto import RequestDTO


class ProcessedRequestDTO(BaseModel):
    """DTO para resposta de requisição processada"""

    user_id: str
    request_id: str
    query: Optional[str] = None
    summaries: Optional[List[Dict[str, str]]] = None
    comparison: Optional[str] = None

    @classmethod
    def from_request(cls, request: RequestDTO) -> "ProcessedRequestDTO":
        """Cria ProcessedRequestDTO a partir de RequestDTO"""
        return cls(
            user_id=request.user_id, request_id=request.request_id, query=request.query
        )
