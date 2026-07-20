from pydantic import BaseModel
from .session_schema_output import SessionSchemaOutput

class ListSessionsOutput(BaseModel):
    sessions: list[SessionSchemaOutput]
