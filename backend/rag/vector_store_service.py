from chromadb.api import ClientAPI
from chromadb import PersistentClient
from uuid import uuid4
from pathlib import Path
from dotenv import load_dotenv
import os

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"

load_dotenv(ENV_PATH)

CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH","")
CHROMA_COLLECTION = os.getenv("CHROMA_COLLECTION_NAME","")

class VectorStoreService:
    """Service for managing ChromaDB vector store operations."""

    def __init__(self, client: ClientAPI) -> None:
        """Initializes the VectorStoreService with a ChromaDB client.

        Args:
            client (ClientAPI): The ChromaDB client instance.
        """
        self.client = client

    def add_documents(self, docs: list[str], 
                      metadatas: list[dict]) -> None:
        """Adds documents with metadata to the ChromaDB collection.

        Args:
            docs (list[str]): List of document text chunks to add.
            metadatas (list[dict]): List of metadata dictionaries for each document.
        """
        col = self.client.get_or_create_collection(CHROMA_COLLECTION)
        col.add(
            ids=[str(uuid4()) for _ in range(len(docs))],
            documents=docs,
            metadatas=metadatas
        )

    def get_relevant_chunks(self, querys: list[str], docs: list[str]) -> list[str]:
        """Retrieves relevant document chunks based on query similarity.

        Args:
            querys (list[str]): List of query strings to search for.
            docs (list[str]): List of document file paths to filter results by.

        Returns:
            list[str]: List of relevant document chunks, or empty list if none found.
        """
        col = self.client.get_collection(CHROMA_COLLECTION)

        result = col.query(
            query_texts=querys,
            n_results=10,
            where={
                "file":{
                    "$in": docs
                }
            }
        )

        if result:
            return result["documents"][0]
        
        return []
    
    def delete_documents(self, path: str) -> None:
        """Deletes all documents matching the specified file path.

        Args:
            path (str): The file path of documents to delete.
        """
        col = self.client.get_collection(CHROMA_COLLECTION)

        col.delete(where={"file":path})

    def document_exists(self, filepath: str) -> bool:
        """Checks if a document with the given filepath exists in the collection.

        Args:
            filepath (str): The file path to check for existence.

        Returns:
            bool: True if the document exists, False otherwise.
        """
        col = self.client.get_or_create_collection(CHROMA_COLLECTION)
        docs = col.get(where={"file":filepath})

        return bool(docs["ids"]) 
    
def get_vector_store_service() -> VectorStoreService:
    """Factory function to create a VectorStoreService instance.

    Returns:
        VectorStoreService: A new VectorStoreService with a PersistentClient.
    """
    client = PersistentClient(CHROMA_DB_PATH)

    return VectorStoreService(client)

def get_test_vector_store_service(client: ClientAPI) -> VectorStoreService:
    """Factory function to create a VectorStoreService for testing.

    Args:
        client (ClientAPI): The ChromaDB client instance for testing.

    Returns:
        VectorStoreService: A new VectorStoreService with the provided client.
    """
    return VectorStoreService(client)