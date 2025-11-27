from typing import Any, Dict, List, Optional
from motor.motor_asyncio import AsyncIOMotorCollection
from api.application.database.mongodb.connection import MongoDBConnectionInterface
from api.application.database.mongodb.collection_repository import (
    CollectionRepositoryInterface,
)


class CollectionRepository(CollectionRepositoryInterface):

    def __init__(self, db_connection: MongoDBConnectionInterface):
        self._db_connection = db_connection

    async def insert_one(self, collection_name: str, document: Dict[str, Any]) -> str:
        collection = await self.get_or_create_collection(collection_name)
        result = await collection.insert_one(document)
        return str(result.inserted_id)

    async def get_or_create_collection(
        self, collection_name: str
    ) -> AsyncIOMotorCollection:
        db = await self._db_connection.get_database()

        collections = await db.list_collection_names()
        exists = collection_name in collections

        if not exists:
            await db.create_collection(collection_name)

        return db[collection_name]
