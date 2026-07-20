import pytest
from chromadb import EphemeralClient
from chromadb.api import ClientAPI
from typing import Generator
import uuid
from rag.vector_store_service import VectorStoreService
from datetime import datetime
import pytz

class TestVectorStoreService:
    
    @pytest.fixture(scope="function")
    def chroma_client(self) -> Generator[ClientAPI]:
        client = EphemeralClient()

        yield client

    @pytest.fixture(scope="function")
    def service(self, chroma_client: ClientAPI) ->  VectorStoreService:
        return VectorStoreService(chroma_client)

    def test_add_document(self, service: VectorStoreService,
                          chroma_client: ClientAPI) -> None:
        
        sess_id = str(uuid.uuid4())

        doc_content = ["the water if from humans"]

        service.add_documents(doc_content, [{"file":"simplefile.txt","session_id":sess_id} for _ in enumerate(doc_content)])

        assert service.get_relevant_chunks(["for who the water is?"],docs=["simplefile.txt"]) is not None

    def test_get_relevant_chunks(self, service: VectorStoreService,
                          chroma_client: ClientAPI) -> None:
        
        sess_id = str(uuid.uuid4())

        chroma_client.create_collection(sess_id)

        doc_content = ["the water if from humans"]

        service.add_documents(doc_content, [{"file":"simplefile.txt","session_id":sess_id} for _ in enumerate(doc_content)])

        chunks = service.get_relevant_chunks(["for who the water is?"], docs=["simplefile.txt"])

        print(chunks)

        assert chunks is not None