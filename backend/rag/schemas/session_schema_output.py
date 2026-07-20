from pydantic import BaseModel

class SessionSchemaOutput(BaseModel):
    id: str
    name: str
    description: str
    created_at: str