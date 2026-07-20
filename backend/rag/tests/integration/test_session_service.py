import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models.pg_models import Base, Session
from sqlalchemy import Engine
from typing import Generator
from ...session_service import SessionService, Document
from sqlalchemy.orm import Session as Sessi
from sqlalchemy.sql import select, insert
from datetime import datetime
import pytz

class TestSessionService:
    @pytest.fixture(scope="session")
    def engine(self) -> Generator[Engine]:
        """Motor SQLite en memoria, compartido por toda la sesión de tests."""
        _engine = create_engine("sqlite:///:memory:", echo=True)
        Base.metadata.create_all(_engine)
        yield _engine
        Base.metadata.drop_all(_engine)
        _engine.dispose()

    @pytest.fixture(scope="session")
    def service(self, engine: Engine) -> SessionService:
        return SessionService(engine)

    @pytest.fixture(scope="function")
    def db_session(self, engine: Engine):
        """
        Sesión con rollback automático al finalizar cada test.
        Garantiza aislamiento total entre tests.
        """
        connection = engine.connect()
        transaction = connection.begin()

        Sess = sessionmaker(bind=connection)
        session = Sess()

        yield session

        session.close()
        transaction.rollback()
        connection.close()

    def test_session_creation(self, db_session: Sessi, service: SessionService) -> None:
        """
        Session creation test

        Tests the session creation method.

        Args:
            db_session (Sessi): A Session instance
            service (SessionService): A SessionService instance.
        """
        session = service.create_session("test session","some session")

        assert session is not None
        assert isinstance(session, Session) is True
        assert db_session.execute(select(Session).where(Session.id == session.id)).scalar() is not None

    def test_get_session(self, db_session: Sessi, service: SessionService) -> None:
        """
        Session Retriver Test

        Tests the session retriver method.

        Args:
            db_session (Sessi): A Session instance
            service (SessionService): A SessionService instance.
        """
        new_session = Session(
            name="some session",
            description="some description",
            created_at=datetime.now(pytz.utc)
        )

        db_session.add(new_session)
        db_session.commit()
        db_session.refresh(new_session)

        session = service.get_session(new_session.id)

        assert session is not None
        assert isinstance(session, Session) is True

    def test_list_sessions(self, db_session: Sessi, service: SessionService) -> None:
        
        new_session = Session(
            name="some session",
            description="some description",
            created_at=datetime.now(pytz.utc)
        )

        db_session.add(new_session)
        db_session.commit()
        db_session.refresh(new_session)

        sessions = service.list_sessions()

        assert sessions != []
        assert isinstance(sessions[0], Session) is True

    def test_get_session_docs(self, db_session: Sessi, service: SessionService) -> None:
        """
        Session document adder test

        Tests the document session adder.

        Args:
            db_session (Sessi): A Session instance
            service (SessionService): A SessionService instance.
        """
        new_session = Session(
            name="some session",
            description="some description",
            created_at=datetime.now(pytz.utc)
        )

        db_session.add(new_session)
        db_session.commit()
        db_session.refresh(new_session)

        doc_paths = [
            r"C:\Users\block\OneDrive\Documentos\lockeglassdev\Projects\recallai\backend\rag\message_service.py",
            r"C:\Users\block\OneDrive\Documentos\lockeglassdev\Projects\recallai\backend\rag\session_service.py"
        ]

        docs = [{
            "path":x,
            "session_id":new_session.id
        } for x in doc_paths]

        db_session.execute(insert(Document), docs)

        docs = service.get_session_documents(new_session.id)

        assert docs is not None
        for doc in docs:
            assert isinstance(doc, Document) is True