from dependency_injector import containers, providers
from api.infra.database.mongodb.connection import MongoDBConnection
from api.infra.database.mongodb.collection_repository import CollectionRepository
from api.infra.services.request_service import RequestService
from api.application.database.mongodb.connection import MongoDBConnectionInterface
from api.application.database.mongodb.collection_repository import (
    CollectionRepositoryInterface,
)
from api.application.services.request_service import RequestServiceInterface
from api.infra.services.ocr_service import TesseractOCRService
from api.application.services.ocr_service import OCRServiceInterface
from api.infra.services.llm_service import MistralService
from api.application.services.llm_service import LLMServiceInterface


class Container(containers.DeclarativeContainer):
    config = providers.Configuration()

    database_connection: providers.Singleton[MongoDBConnectionInterface] = (
        providers.Singleton(MongoDBConnection)
    )

    collection_repository: providers.Factory[CollectionRepositoryInterface] = (
        providers.Factory(CollectionRepository, db_connection=database_connection)
    )

    ocr_service: providers.Singleton[OCRServiceInterface] = providers.Singleton(
        TesseractOCRService, languages=["por", "eng"]
    )

    llm_service: providers.Singleton[LLMServiceInterface] = providers.Singleton(
        MistralService
    )

    request_service: providers.Factory[RequestServiceInterface] = providers.Factory(
        RequestService,
        ocr_service=ocr_service,
        llm_service=llm_service,
        collection_repository=collection_repository,
    )


container = Container()
