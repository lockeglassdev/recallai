from main import app
import pytest
import asyncio
from sqlalchemy import create_engine, Engine
from sqlalchemy.orm import sessionmaker, Session
from models.pg_models import Base, Session as Sess, Document
from chromadb import EphemeralClient
from starlette.testclient import TestClient
from rag.session_service import get_session_service, get_test_session_service
from rag.vector_store_service import get_vector_store_service, get_test_vector_store_service
from rag.message_service import get_message_service, get_test_message_service
from rag.session_service import SessionService
from typing import Generator
from chromadb.api import ClientAPI
from sqlalchemy.sql import select, and_
from uuid import UUID
from sqlalchemy.pool import StaticPool
from datetime import datetime
import pytz
from dotenv import load_dotenv
from pathlib import Path
import os
import pytest_asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from typing import AsyncGenerator

ENV_PATH = Path(__file__).resolve().parent.parent.parent.parent / ".env"

load_dotenv(ENV_PATH)

MONGO_TEST_DB = os.getenv("MONGO_TEST_DB_NAME","")
MONGO_URI = os.getenv("MONGO_URI","")
CHROMA_COLLECTION = os.getenv("CHROMA_COLLECTION_NAME","")

class TestRoutes:
    """_summary_
    """ 
    @pytest.fixture(scope="module")
    def chroma_client(self) -> Generator[ClientAPI]:
        """Cliente temporal de ChromaDB."""
        client = EphemeralClient()

        yield client

    @pytest.fixture(scope="session")
    def engine(self) -> Engine:
        new_engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )

        return new_engine
    
    @pytest.fixture(scope="function")
    def db_session(self, engine: Engine) -> Generator[Session]:
        Base.metadata.create_all(engine)

        test_session = sessionmaker(bind=engine)
        session = test_session()

        yield session

        session.close()
        Base.metadata.drop_all(engine)

    @pytest_asyncio.fixture(scope="session")
    async def motor_client(self) -> AsyncGenerator[AsyncIOMotorClient]:
        """Cliente Motor compartido por toda la sesión de tests."""
        client = AsyncIOMotorClient(MONGO_URI)
        yield client
        client.close()

    @pytest.fixture(scope="function")
    def sess_svc(self, engine: Engine) -> SessionService:
        return SessionService(engine)

    # @pytest.fixture(scope="session")
    # def msg_service(self, motor_client: AsyncIOMotorClient) -> MessageService:
    #     return MessageService(motor_client, MONGO_TEST_DB)

    @pytest.fixture(scope="function")
    def api_client(self, engine: Engine, 
                   chroma_client: ClientAPI,
                   motor_client: AsyncIOMotorClient) -> Generator[TestClient]:
        test_sess_svc = get_test_session_service(engine)
        test_chroma_client = get_test_vector_store_service(chroma_client)
        test_message_svc = get_test_message_service(motor_client, MONGO_TEST_DB)

        def override_session_svc():
            return test_sess_svc
        
        def overiide_vector_svc():
            return test_chroma_client
        
        def override_message_svc():
            return test_message_svc

        app.dependency_overrides[get_session_service] = override_session_svc
        app.dependency_overrides[get_vector_store_service] = overiide_vector_svc
        app.dependency_overrides[get_message_service] = override_message_svc

        with TestClient(app) as client:
            yield client

        app.dependency_overrides.clear()

    def test_create_session(self, db_session: Session, api_client: TestClient, chroma_client: ClientAPI) -> None:
        new_session = {
            "name":"simple session",
            "description":"session description"
        }

        response = api_client.post("/rag/session/create",json=new_session)
        new_sess = response.json()

        print(new_sess)

        assert response.status_code == 201

        assert db_session.execute(select(Sess).where(Sess.id == UUID(new_sess["id"]))).scalar() is not None

    def test_add_documents(self, db_session: Session, api_client: TestClient, chroma_client: ClientAPI) -> None:
        new_session = Sess(
            name="Simple session",
            description="Simple description",
            created_at=datetime.now(tz=pytz.utc)
        )

        db_session.add(new_session)
        db_session.commit()
        db_session.refresh(new_session)

        sess_id = str(new_session.id)

        docs = [
            "C:/Users/block/OneDrive/Documentos/lockeglassdev/Projects/recallai/backend/rag/tests/integration/test_docs/ai.docx",
            "C:/Users/block/OneDrive/Documentos/lockeglassdev/Projects/recallai/backend/docs/test_session_docs/Salary.csv",
            "C:/Users/block/OneDrive/Documentos/lockeglassdev/Projects/recallai/backend/rag/tests/integration/test_docs/NIPS-2017-attention-is-all-you-need-Paper.pdf"
        ]

        input_req = {
            "paths":docs
        }

        response = api_client.post(f"/rag/session/{sess_id}/documents/add",json=input_req)
        resp_json = response.json()

        print(resp_json)

        assert resp_json["error_files"] == []

        collection = chroma_client.get_collection(CHROMA_COLLECTION)
        docs = collection.query(query_texts=["What is the salary of a person that haves 5 years of experience?"],
                                where={
                                    "file":{
                                        "$in":docs
                                    }
                                })

        print(docs)
        assert docs is not None
        assert docs["documents"] is not None

    def test_list_sessions(self, db_session: Session, api_client: TestClient) -> None:
        new_session = Sess(
            name="Simple session",
            description="Simple description",
            created_at=datetime.now(tz=pytz.utc)
        )

        db_session.add(new_session)
        db_session.commit()
        db_session.refresh(new_session)

        response = api_client.get("/rag/session/list")
        resp_json: dict = response.json()

        print(resp_json)

        assert response.status_code == 200
        assert resp_json.get("sessions") is not None
        assert resp_json["sessions"] != []
        assert isinstance(resp_json["sessions"][0], dict)

    def test_get_documents(self, db_session: Session, api_client: TestClient) -> None:
        new_session = Sess(
            name="Simple session",
            description="Simple description",
            created_at=datetime.now(tz=pytz.utc)
        )

        db_session.add(new_session)
        db_session.commit()
        db_session.refresh(new_session)

        new_doc = Document(
            path="simpleFile.txt",
            session_id=new_session.id
        )

        db_session.add(new_doc)
        db_session.commit()

        response = api_client.get(f"/rag/session/{new_session.id}/documents")
        resp_json: dict = response.json()

        print(resp_json)

        assert response.status_code == 200
        assert resp_json.get("docs") is not None
        assert resp_json["docs"] != []
        assert isinstance(resp_json["docs"][0],dict)

    def test_delete_session(self, db_session: Session, api_client: TestClient) -> None:
        new_session = Sess(
            name="simple session",
            description="simple description",
            created_at=datetime.now(pytz.utc)
        )

        db_session.add(new_session)
        db_session.commit()
        db_session.refresh(new_session)

        response = api_client.delete(f"/rag/session/delete/{new_session.id}")
        
        assert response.status_code == 204

        subq = select(Sess).where(and_(Sess.id == new_session.id,Sess.deleted_at != None)).exists()
        stmt = select(subq)

        sess = db_session.execute(stmt).scalar()

        assert sess