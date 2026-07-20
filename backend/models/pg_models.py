from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import UUID, String, TIMESTAMP, ForeignKey, UniqueConstraint, BOOLEAN
import uuid
from datetime import datetime
from db.engine import ENGINE
# from ..db.engine import ENGINE

class Base(DeclarativeBase):
    pass

class Session(Base):
    """
    Session class representation.

    Represents an user session.

    Args:
        Base (_type_): _description_
    """
    __tablename__ = "sessions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), default=uuid.uuid4, primary_key=True)
    name: Mapped[str] = mapped_column(String(),nullable=False)
    description: Mapped[str] = mapped_column(String(),nullable=False)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(True),nullable=False)
    deleted_at: Mapped[datetime] = mapped_column(TIMESTAMP(True),nullable=True,default=None)

class Document(Base):
    """
    Document class representation

    Represents an user document.

    Args:
        Base (_type_): _description_
    """
    __tablename__ = "documents"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    path: Mapped[str] = mapped_column(String(),nullable=False)
    session_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("sessions.id"))
    available: Mapped[bool] = mapped_column(BOOLEAN(),nullable=False,default=True)

    __table_args__ = (
        UniqueConstraint("path","session_id",name="document_session_uk"),
    )

if __name__ == "__main__":
    Base.metadata.create_all(ENGINE)