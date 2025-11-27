from abc import ABC, abstractmethod
from api.application.dto.request_dto import RequestDTO
from api.application.dto.response_dto import ProcessedRequestDTO
from typing import List
from fastapi import UploadFile


class RequestServiceInterface(ABC):

    @abstractmethod
    async def process_request(
        self, request: RequestDTO, files: List[UploadFile]
    ) -> ProcessedRequestDTO:
        pass
