from models.pg_models import Session, Document
from db.engine import ENGINE
from sqlalchemy.orm import Session as Sess
from sqlalchemy import Engine
from sqlalchemy.sql import select, update, and_, exists
from datetime import datetime
import pytz
from uuid import UUID

class SessionService:
    """Service for session operations."""

    def __init__(self, engine: Engine):
        """Initializes the SessionService with a SQLAlchemy engine.

        Args:
            engine (Engine): The SQLAlchemy engine instance.
        """
        self._engine = engine
    
    def create_session(self, name: str, description: str) -> Session:
        """Registers a new session into the database.

        Args:
            name (str): Name of the session.
            description (str): Description of the session.

        Returns:
            Session: The newly created Session instance.
        """
        with Sess(self._engine) as sess:
            new_session = Session(name=name,
                                  description=description,
                                  created_at=datetime.now(pytz.utc))
            
            sess.add(new_session)
            sess.commit()
            sess.refresh(new_session)

            return new_session
        
    def add_document(self, session_id: UUID, path: str) -> Document:
        """Adds a document to a session in the database.

        Args:
            session_id (UUID): The session ID to add the document to.
            path (str): The file path of the document.

        Returns:
            Document: The newly created Document instance.

        Raises:
            ValueError: If the session doesn't exist or is deleted.
        """
        with Sess(self._engine) as sess:
            stmt = select(Session).where(and_(Session.id == session_id, Session.deleted_at == None)).exists()
            bool_stmt = select(stmt)

            sess_stat = sess.execute(bool_stmt).scalar()

            if not sess_stat:
                raise ValueError("Inexistent Session")

            new_document = Document(
                path=path,
                session_id=session_id
            )

            sess.add(new_document)
            sess.commit()
            sess.refresh(new_document)

            return new_document

    def get_session(self, session_id: UUID) -> Session | None:
        """Retrieves a session from the database.

        Args:
            session_id (UUID): The session ID to retrieve.

        Returns:
            Session | None: The Session instance if found, None otherwise.
        """
        with Sess(self._engine) as sess:
            stmt = select(Session).where(and_(Session.id == session_id, Session.deleted_at == None))

            return sess.execute(stmt).scalar()
        
    def list_sessions(self) -> list[Session]:
        """Lists all active (non-deleted) sessions.

        Returns:
            list[Session]: List of all active Session instances.
        """
        with Sess(self._engine) as sess:
            stmt = select(Session).where(Session.deleted_at == None)

            sessions = sess.execute(stmt).scalars().all()

            return list(sessions) if sessions else []
        
    def get_session_documents(self, session_id: UUID) -> list[Document]:
        """Retrieves all available documents in a session.

        Args:
            session_id (UUID): The session ID to retrieve documents for.

        Returns:
            list[Document]: List of available Document instances in the session.
        """
        with Sess(self._engine) as sess:
            stmt = select(Document).where(and_(Document.session_id == session_id, Document.available == True))

            docs = sess.execute(stmt).scalars().all()

            return list(docs) if docs else []

    def delete_session(self, session_id: UUID) -> None:
        """Soft-deletes a session and its documents.

        Marks documents as unavailable and sets deleted_at timestamp on session.

        Args:
            session_id (UUID): The session ID to delete.
        """
        with Sess(self._engine) as sess:
            stmt = update(Document).where(Document.session_id == session_id).values(available=False)
            stmt_2 = update(Session).where(Session.id == session_id).values(deleted_at=datetime.now(pytz.utc))

            sess.execute(stmt)
            sess.execute(stmt_2)
            sess.commit()
        
def get_session_service() -> SessionService:
    """Factory function to create a SessionService instance.

    Returns:
        SessionService: A new SessionService with the default database engine.
    """
    return  SessionService(ENGINE)

def get_test_session_service(engine: Engine) -> SessionService:
    """Factory function to create a SessionService for testing.

    Args:
        engine (Engine): The SQLAlchemy engine for testing.

    Returns:
        SessionService: A new SessionService with the provided engine.
    """
    return SessionService(engine)