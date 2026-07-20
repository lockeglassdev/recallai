from pydantic import BaseModel
from typing import Literal

class MessageSchema(BaseModel):
    """
    Message Validator

    Validates the Message format.
    """
    role: Literal["ai","user"]
    message: str
    created_at: str
    session_id: str