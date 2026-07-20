from rag.rag_agent import llm, model
from rag.vector_store_service import VectorStoreService
from chromadb import EphemeralClient
from chromadb.api import ClientAPI
import pytest
from typing import Generator
from rag.tools import extract_csv_content
from pathlib import Path
from uuid import uuid4
import asyncio

class TestRagAgent:
    
    @pytest.fixture(scope="function")
    def chroma_client(self) -> Generator[ClientAPI]:
        client = EphemeralClient()

        yield client

    @pytest.fixture(scope="function")
    def service(self, chroma_client: ClientAPI) -> VectorStoreService:
        return VectorStoreService(chroma_client)
    
    @pytest.mark.asyncio
    async def test_llm_rag(self, service: VectorStoreService) -> None:
        path = Path("C:/Users/block/OneDrive/Documentos/lockeglassdev/Projects/recallai/backend/docs/test_session_docs/Salary.csv")
        session_id = str(uuid4())

        document = extract_csv_content(path)
        
        service.add_documents(document,[{"file":"Salary.csv","session_id":session_id} for _ in range(len(document))])
        
        user_query = "what is the salary of a person with 4.0 years of experience?"

        chunks = service.get_relevant_chunks([user_query],["Salary.csv"])

        response = await llm(user_query, [user_query], chunks)

        assert hasattr(response,"content") is not None
        assert isinstance(response.content, str)
