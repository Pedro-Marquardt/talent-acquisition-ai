import os
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from api.application.database.mongodb.connection import MongoDBConnectionInterface


class MongoDBConnection(MongoDBConnectionInterface):

    def __init__(self):
        mongodb_url = os.getenv("MONGODB_URL")
        mongodb_db = os.getenv("MONGODB_DB")

        if not mongodb_url:
            raise ValueError("MONGODB_URL environment variable is required")
        if not mongodb_db:
            raise ValueError("MONGODB_DB environment variable is required")

        self._mongodb_url = mongodb_url
        self._mongodb_db = mongodb_db
        self._client: AsyncIOMotorClient | None = None
        self._database: AsyncIOMotorDatabase | None = None
        self._connected: bool = False

    async def connect(self) -> None:
        if self._connected:
            return

        self._client = AsyncIOMotorClient(self._mongodb_url)
        self._database = self._client[self._mongodb_db]

        await self._client.admin.command("ping")
        self._connected = True
        print(f"✓ Conectado ao MongoDB: {self._mongodb_db}")

    async def disconnect(self) -> None:
        if self._client:
            self._client.close()
            self._client = None
            self._database = None
            self._connected = False
            print("Conexão com MongoDB fechada")

    async def get_database(self) -> AsyncIOMotorDatabase:
        if not self._connected or self._database is None:
            await self.connect()
        return self._database

    async def ping(self) -> bool:
        if self._client is None:
            return False
        try:
            await self._client.admin.command("ping")
            return True
        except Exception:
            return False
