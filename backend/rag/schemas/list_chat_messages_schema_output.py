from pydantic import BaseModel
from .message_schema import MessageSchema

class ListChatMessagesOutput(BaseModel):
    messages: list[MessageSchema]
