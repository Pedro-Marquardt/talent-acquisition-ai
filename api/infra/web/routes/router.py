from fastapi import APIRouter, Depends, UploadFile, File, Form
from typing import List, Optional
from datetime import datetime
from uuid import uuid4
from api.application.database.mongodb.connection import MongoDBConnectionInterface
from api.application.services.request_service import RequestServiceInterface
from api.application.dto.request_dto import RequestDTO
from api.application.dto.response_dto import ProcessedRequestDTO
from api.infra.container.container import container

router = APIRouter()


def get_database_connection() -> MongoDBConnectionInterface:
    return container.database_connection()


def get_request_service() -> RequestServiceInterface:
    return container.request_service()


@router.get("/health")
async def health_check(
    db_connection: MongoDBConnectionInterface = Depends(get_database_connection),
):
    try:
        is_connected = await db_connection.ping()
        db_status = "connected" if is_connected else "disconnected"
    except Exception as e:
        db_status = f"disconnected: {str(e)}"

    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "talent-acquisition-ai",
        "database": db_status,
    }


@router.post("/request", response_model=ProcessedRequestDTO)
async def create_request(
    user_id: str = Form(..., description="ID do usuário"),
    query: Optional[str] = Form(None, description="Query opcional"),
    request_id: Optional[str] = Form(None, description="ID da requisição (opcional)"),
    files: Optional[List[UploadFile]] = File(
        None, description="Lista de arquivos para processar"
    ),
    request_service: RequestServiceInterface = Depends(get_request_service),
) -> ProcessedRequestDTO:
    request_dto = RequestDTO(
        user_id=user_id, query=query, request_id=request_id or str(uuid4())
    )

    if files:
        result = await request_service.process_request(request_dto, files)
        return result

    # Se não houver arquivos, retorna resposta básica
    return ProcessedRequestDTO.from_request(request_dto)
