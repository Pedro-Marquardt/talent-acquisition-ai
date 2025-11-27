from abc import ABC, abstractmethod
from typing import Any


class MongoDBConnectionInterface(ABC):

    @abstractmethod
    async def connect(self) -> None:
        pass

    @abstractmethod
    async def disconnect(self) -> None:
        pass

    @abstractmethod
    async def get_database(self) -> Any:
        pass

    @abstractmethod
    async def ping(self) -> bool:
        pass
