from pydantic import BaseModel

class AddDocumentsOutput(BaseModel):
    error_files: list[str]
