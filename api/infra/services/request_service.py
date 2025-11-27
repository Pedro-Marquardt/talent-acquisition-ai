from typing import List
from datetime import datetime
from fastapi import UploadFile
from api.application.dto.request_dto import RequestDTO
from api.application.dto.response_dto import ProcessedRequestDTO
from api.application.services.request_service import RequestServiceInterface
from api.application.services.ocr_service import OCRServiceInterface
from api.application.services.llm_service import LLMServiceInterface
from api.application.database.mongodb.collection_repository import (
    CollectionRepositoryInterface,
)


class RequestService(RequestServiceInterface):

    def __init__(
        self,
        ocr_service: OCRServiceInterface,
        llm_service: LLMServiceInterface,
        collection_repository: CollectionRepositoryInterface,
    ):
        self._ocr_service = ocr_service
        self._llm_service = llm_service
        self._collection_repository = collection_repository

    async def process_request(
        self, request: RequestDTO, files: List[UploadFile]
    ) -> ProcessedRequestDTO:
        extracted_texts = []
        file_names = []

        # Extrai texto de cada arquivo
        for file in files:
            text = await self._ocr_service.extract_text_from_bytes(
                await file.read(), file.filename
            )
            await file.seek(0)
            extracted_texts.append(text)
            file_names.append(file.filename or f"arquivo_{len(file_names) + 1}")
            print(f"Texto extraído de {file.filename}: {len(text)} caracteres")

        response = ProcessedRequestDTO.from_request(request)

        has_query = request.query and request.query.strip()

        if not has_query:
            summaries_list = []

            for i, text in enumerate(extracted_texts):
                if text and text.strip():
                    print(f"Sumarizando texto {i+1}...")
                    summary = await self._llm_service.summarize(text)
                    summaries_list.append({"name": file_names[i], "summary": summary})
                    print(f"Resumo {i+1} gerado: {len(summary)} caracteres")

            response.summaries = summaries_list
            response.comparison = None

        else:
            summaries = []

            for i, text in enumerate(extracted_texts):
                if text and text.strip():
                    print(f"Sumarizando texto {i+1} com query '{request.query}'...")
                    summary = await self._llm_service.summarize(text, request.query)
                    summaries.append(summary)
                    print(f"Resumo {i+1} gerado: {len(summary)} caracteres")

            comparison = None
            if len(summaries) > 1:
                print(f"Comparando resumos com query '{request.query}'...")
                comparison = await self._llm_service.compare_multiple_summaries(
                    summaries, request.query
                )
                print(f"Comparação gerada: {len(comparison)} caracteres")

            summaries_list = [
                {"name": file_names[i], "summary": summary}
                for i, summary in enumerate(summaries)
            ]

            response.summaries = summaries_list
            response.comparison = comparison

        await self._save_log(request, response)

        return response

    async def _save_log(
        self, request: RequestDTO, response: ProcessedRequestDTO
    ) -> None:
        """Salva log da requisição no MongoDB"""
        try:
            resultado = {
                "summaries": response.summaries,
            }
            if response.comparison:
                resultado["comparison"] = response.comparison

            log_document = {
                "request_id": request.request_id,
                "user_id": request.user_id,
                "timestamp": datetime.utcnow(),
                "query": request.query,
                "resultado": resultado,
            }

            await self._collection_repository.insert_one("logs", log_document)
        except Exception as e:
            print(f"Erro ao salvar log: {e}")
