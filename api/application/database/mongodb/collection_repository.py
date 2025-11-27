from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class CollectionRepositoryInterface(ABC):

    @abstractmethod
    async def insert_one(self, collection_name: str, document: Dict[str, Any]) -> str:
        pass


    @abstractmethod
    async def get_or_create_collection(self, collection_name: str) -> Any:
        pass
