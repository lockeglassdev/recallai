from pydantic import BaseModel, Field
from typing import Annotated

#  path_regex = r'^(?:[a-zA-Z]:\\|\\\\[^\\/:*?"<>|\r\n]+\\[^\\/:*?"<>|\r\n]+\\?)(?:[^\\/:*?"<>|\r\n]+\\)*[^\\/:*?"<>|\r\n]*$'

class UserQuerySchema(BaseModel):
    message: str
    documents: list[str]