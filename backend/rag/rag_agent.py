from langchain_ollama import ChatOllama
from rag.vector_store_service import VectorStoreService
from chromadb import PersistentClient
from langchain_core.messages import AIMessage

model = ChatOllama(model="qwen2.5:3b")
chroma_client = PersistentClient("C:/Users/block/OneDrive/Documentos/lockeglassdev/Projects/recallai/backend/rag/chromadb")
vs = VectorStoreService(chroma_client)
    
async def llm(query: str, cache: list[str], chunks: list[str]) -> AIMessage:
    """Invokes the LLM with a query and context to generate a response.

    Args:
        query (str): The user's query to process.
        cache (list[str]): List of previous conversation messages for context.
        chunks (list[str]): List of relevant document chunks retrieved from vector store.

    Returns:
        AIMessage: The AI's response message.
    """
    prompt = f"""
    You are an RAG agent to help user answer him questions based in the red
    knowledge that was provided to you.

    ### Current conversation
    {"\n".join(cache)}

    ### Knowledge
    {"\n".join(chunks)}

    ### Query
    {query}
    """

    response = await model.ainvoke(prompt)

    return response