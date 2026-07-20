from pydantic import BaseModel

class SessionSchemaInput(BaseModel):
    name: str
    description: str