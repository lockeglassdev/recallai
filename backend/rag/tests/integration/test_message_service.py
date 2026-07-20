import uuid
import pytest_asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from typing import AsyncGenerator
from motor.motor_asyncio import AsyncIOMotorClient
from rag.message_service import MessageService
from ...schemas.message_schema import MessageSchema
from rag.schemas.message_schema import MessageSchema
import pytest
from datetime import datetime
import pytz
from uuid import uuid4
import asyncio
from dotenv import load_dotenv
from pathlib import Path
import os

ENV_PATH = Path(__file__).resolve().parent.parent.parent.parent / ".env"

load_dotenv(ENV_PATH)

MONGO_TEST_DB = os.getenv("MONGO_TEST_DB_NAME","")
MONGO_URI = os.getenv("MONGO_URI","")

class TestMessageService:

    @pytest_asyncio.fixture(scope="session", loop_scope="session")
    async def motor_client(self) -> AsyncGenerator[AsyncIOMotorClient]:
        """Cliente Motor compartido por toda la sesión de tests."""
        client = AsyncIOMotorClient(MONGO_URI)
        yield client
        await client.drop_database(MONGO_TEST_DB)
        client.close()

    @pytest.fixture(scope="session")
    def service(self, motor_client: AsyncIOMotorClient) -> MessageService:
        return MessageService(motor_client, MONGO_TEST_DB)

    @pytest.mark.asyncio(loop_scope="session")
    async def test_add_and_retrive_message(self, service: MessageService) -> None:
        session_id = uuid4()
        
        new_message = MessageSchema(
            role="user",
            message="This is a message",
            created_at=datetime.now(pytz.utc).isoformat(),
            session_id=session_id.hex
        )

        await service.add_messages(messages=[new_message])

        messages = await service.get_messages(session_id.hex)

        print(messages)

        assert messages != []
        assert isinstance(messages[0], MessageSchema) is True

    @pytest.mark.asyncio(loop_scope="session")
    async def test_delete_messages(self, service: MessageService) -> None:
        session_id = uuid4()
        
        new_message = MessageSchema(
            role="user",
            message="This is a message",
            created_at=datetime.now(pytz.utc).isoformat(),
            session_id=session_id.hex
        )

        await service.add_messages(messages=[new_message])
        await service.delete_session_messages(session_id.hex)

        result = await service.get_messages(sess_id=session_id.hex)
        
        print(result)

        assert result is None or result == []