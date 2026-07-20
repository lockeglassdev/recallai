from pydantic import BaseModel

class DocumentOutput(BaseModel):
    id: str
    path: str
    session_id: str

class SessionDocumentsOutput(BaseModel):
    docs: list[DocumentOutput]
