from pydantic import BaseModel

class PathsSchemaInput(BaseModel):
    paths: list[str]