from mongo.mongo_db import mongo_client, MONGO_DB_NAME
from motor.motor_asyncio import AsyncIOMotorClient
from rag.schemas.message_schema import MessageSchema
from datetime import datetime
import pytz
from typing import Literal
import os
from dotenv import load_dotenv
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parent.parent / ".env"

load_dotenv(ENV_FILE)

CHROMA_COLLECTION = os.getenv("CHORMA_COLLECTION_NAME","MESSAGES")

class MessageService:
    """Service for handling session message operations."""

    def __init__(self, client: AsyncIOMotorClient, db: str) -> None:
        """Initializes the MessageService with a MongoDB client.

        Args:
            client (AsyncIOMotorClient): The async MongoDB client instance.
            db (str): The database name to use.
        """
        self.__client = client
        self._db = self.__client[db]
        self._collection = CHROMA_COLLECTION

    async def add_messages(self, messages: list[MessageSchema]) -> None:
        """Adds multiple messages to the MongoDB collection.

        Args:
            messages (list[MessageSchema]): List of message schemas to insert.
        """
        dict_messages = [mess.model_dump() for mess in messages]
        await self._db[self._collection].insert_many(dict_messages)

    async def get_messages(self, sess_id: str) -> list[MessageSchema]:
        """Retrieves all messages related to a session.

        Args:
            sess_id (str): The session ID to retrieve messages for.

        Returns:
            list[MessageSchema]: A list of all messages for the session.
        """
        result = await self._db[self._collection].find({"session_id":sess_id}).to_list(length=None)

        messages = [MessageSchema(role=m["role"],message=m["message"],created_at=m["created_at"],session_id=m["session_id"])
                    for m in result]
        
        return messages
    
    async def delete_session_messages(self, sess_id: str) -> None:
        """Deletes all messages associated with a session.

        Args:
            sess_id (str): The session ID whose messages should be deleted.
        """
        await self._db[self._collection].delete_many({"session_id":sess_id})
    
def get_message_service() -> MessageService:
    """Factory function to create a MessageService instance.

    Returns:
        MessageService: A new MessageService with the default MongoDB client.
    """
    return MessageService(mongo_client, MONGO_DB_NAME)

def get_test_message_service(client: AsyncIOMotorClient, db: str) -> MessageService:
    """Factory function to create a MessageService for testing.

    Args:
        client (AsyncIOMotorClient): The async MongoDB client for testing.
        db (str): The database name for testing.

    Returns:
        MessageService: A new MessageService with the provided client.
    """
    return MessageService(client, db)