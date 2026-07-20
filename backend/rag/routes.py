from datetime import datetime
from typing import Annotated
from uuid import UUID
import pytz
from fastapi import APIRouter, Body, status, HTTPException, Depends
from fastapi.responses import JSONResponse
from fastapi.websockets import WebSocket, WebSocketDisconnect
from .session_service import SessionService, get_session_service
from .schemas.session_schema_input import SessionSchemaInput
from .schemas.paths_schema_input import PathsSchemaInput
from .schemas.session_schema_output import SessionSchemaOutput
from .schemas.message_schema import MessageSchema
from .tools import get_document_content, split_text
from .vector_store_service import VectorStoreService, get_vector_store_service
from .schemas.user_query_schema import UserQuerySchema
from .schemas.list_sessions_schema_output import ListSessionsOutput
from .schemas.add_documents_schema_output import AddDocumentsOutput
from .schemas.session_documents_schema_output import SessionDocumentsOutput
from .schemas.list_chat_messages_schema_output import ListChatMessagesOutput
from .rag_agent import llm
from .message_service import MessageService, get_message_service

router = APIRouter(prefix="/rag")

@router.post("/session/create",response_model=SessionSchemaOutput)
def create_session(data: Annotated[SessionSchemaInput, Body()],
                   sess_svc: Annotated[SessionService, Depends(get_session_service)]) -> JSONResponse:
    """Creates a new session with the provided name and description.

    Args:
        data (SessionSchemaInput): Input data containing session name and description.
        sess_svc (SessionService): Session service dependency.

    Returns:
        JSONResponse: Response containing the created session details.

    Raises:
        HTTPException: If session creation fails (500 Internal Server Error).
    """
    try:    
        sess = sess_svc.create_session(data.name,data.description)

        return JSONResponse(content={
            "id":str(sess.id),
            "name":sess.name,
            "description":sess.description,
            "created_at":sess.created_at.isoformat()
        },status_code=status.HTTP_201_CREATED)
    except Exception as e:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, f"ERROR: {e}") from e
    
@router.get("/session/list", response_model=ListSessionsOutput)
def list_sessions(sess_svc: Annotated[SessionService, Depends(get_session_service)]) -> JSONResponse:
    """Lists all active sessions.

    Args:
        sess_svc (SessionService): Session service dependency.

    Returns:
        JSONResponse: Response containing list of all sessions.

    Raises:
        HTTPException: If listing sessions fails (500 Internal Server Error).
    """
    try:
        sessions = sess_svc.list_sessions()

        cl_sess = [{"id":str(s.id),
                    "name":s.name,
                    "description":s.description,
                    "created_at":s.created_at.isoformat()} for s in sessions if sessions]
        
        return JSONResponse({"sessions":cl_sess},status.HTTP_200_OK)
    except Exception as e:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR,f"Error: {e}") from e

    
@router.post("/session/{sess_id}/documents/add", response_model=AddDocumentsOutput)
def add_document_to_session(sess_id: str,
                            paths: Annotated[PathsSchemaInput, Body()],
                            sess_svc: Annotated[SessionService, 
                                                Depends(get_session_service)],
                            v_svc: Annotated[VectorStoreService, 
                                             Depends(get_vector_store_service)]) -> JSONResponse:
    """Adds documents to a session and stores them in the vector store.

    Args:
        sess_id (str): The session ID to add documents to.
        paths (PathsSchemaInput): Input data containing list of file paths.
        sess_svc (SessionService): Session service dependency.
        v_svc (VectorStoreService): Vector store service dependency.

    Returns:
        JSONResponse: Response containing list of files that failed to process.

    Raises:
        HTTPException: If session ID is invalid (400) or server error occurs (500).
    """
    try:
        err_files = []

        # Validate sess_id format
        try:
            cl_sess_id = UUID(sess_id)
        except ValueError as e:
            raise HTTPException(status.HTTP_400_BAD_REQUEST,"Invalid or Inexistent session id") from e

        # Split and add documents to vector store
        for path in paths.paths:

            clean_path = path.replace("\\","/")
            
            if v_svc.document_exists(clean_path):
                continue

            content = get_document_content(clean_path)
            
            if content and isinstance(content,str):
                sess_svc.add_document(cl_sess_id, clean_path)
                chunks = split_text(content)

                v_svc.add_documents(chunks, [{"file":clean_path} for _ in range(len(chunks))])

            elif content and isinstance(content, list):
                sess_svc.add_document(cl_sess_id, clean_path)
                v_svc.add_documents(content, [{"file":clean_path} for _ in range(len(content))])
            else:
                err_files.append(clean_path)

        return JSONResponse({"error_files":err_files}, status_code=status.HTTP_200_OK)
            
    except Exception as e:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, f"Server error: {e}") from e

@router.get("/session/{sess_id}/documents", response_model=SessionDocumentsOutput)
def get_session_documents(sess_id: str,
                          sess_svc:Annotated[SessionService, Depends(get_session_service)]) -> JSONResponse:
    """Retrieves all documents associated with a session.

    Args:
        sess_id (str): The session ID to retrieve documents for.
        sess_svc (SessionService): Session service dependency.

    Returns:
        JSONResponse: Response containing list of documents in the session.

    Raises:
        HTTPException: If session ID is invalid (400) or server error occurs (500).
    """
    
    # Validate sess_id format
    try:
        cl_sess_id = UUID(sess_id)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST,"Invalid or Inexistent session id") from e

    try:
        docs = sess_svc.get_session_documents(cl_sess_id)

        sess_docs = [
            {
                "id":str(x.id),
                "path":x.path,
                "session_id":str(x.session_id)
            }
        for x in docs if docs]

        return JSONResponse({"docs":sess_docs}, status.HTTP_200_OK)
    except Exception as e:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR,f"Error: {e}") from e
    
@router.delete("/session/delete/{session_id}")
async def delete_session(session_id: str,
                   msg_svc: Annotated[MessageService, Depends(get_message_service)],
                   sess_svc: Annotated[SessionService, Depends(get_session_service)]) -> JSONResponse:
    """Deletes a session and its associated messages.

    Args:
        session_id (str): The session ID to delete.
        msg_svc (MessageService): Message service dependency.
        sess_svc (SessionService): Session service dependency.

    Returns:
        JSONResponse: Empty response with 204 No Content status.

    Raises:
        HTTPException: If session ID is invalid (400) or server error occurs (500).
    """
    # Validate sess_id format
    try:
        cl_sess_id = UUID(session_id)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST,"Invalid or Inexistent session id") from e
    
    try:
        await msg_svc.delete_session_messages(sess_id=cl_sess_id.hex)
        sess_svc.delete_session(cl_sess_id)

        return JSONResponse({},status.HTTP_204_NO_CONTENT)

    except Exception as e:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR,f"Error: {e}") from e


@router.websocket("/chat/{session_id}")
async def chat(
    ws: WebSocket,
    message_svc: Annotated[MessageService, Depends(get_message_service)],
    session_svc: Annotated[SessionService, Depends(get_session_service)],
    vs_svc: Annotated[VectorStoreService, Depends(get_vector_store_service)],
    session_id: str
):
    """Handles WebSocket chat communication with the RAG agent.

    Args:
        ws (WebSocket): The WebSocket connection instance.
        message_svc (MessageService): Message service dependency.
        session_svc (SessionService): Session service dependency.
        vs_svc (VectorStoreService): Vector store service dependency.
        session_id (str): The session ID for the chat.

    Raises:
        WebSocketException: If session ID is invalid or session doesn't exist.
    """
    # Verify session exists
    cl_session_id = UUID(session_id)

    try:
        sess = session_svc.get_session(cl_session_id)
    except ValueError:
        await ws.close(status.WS_1002_PROTOCOL_ERROR,"Invalid ID")
        return

    if not sess:
        await ws.close(status.WS_1002_PROTOCOL_ERROR,"Inexistent Session")
        return
    
    # Accept conection
    await ws.accept()

    try:        
        # Retrive chat messages
        messages = await message_svc.get_messages(cl_session_id.hex)
        message_list = [x.message for x in messages]

        # Websocket handler
        while True:
            # data: dict = await ws.receive_json()                          # Recive message
            data = await ws.receive_json()

            filt_data = UserQuerySchema.model_validate(data)
            
            relevant_chunks = vs_svc.get_relevant_chunks([filt_data.message],filt_data.documents)

            response = await llm(data, message_list, relevant_chunks)

            messages = [
                MessageSchema(role="user",message=filt_data.message,created_at=datetime.now(pytz.utc).isoformat(),session_id=cl_session_id.hex),
                MessageSchema(role="ai",message=response.content,created_at=datetime.now(pytz.utc).isoformat(), session_id=cl_session_id.hex),
            ]  

            await message_svc.add_messages(messages)            
            await ws.send_json({"role":"ai",
                "message":response.content})               # Send response
    except WebSocketDisconnect:
        pass
    except Exception as e:
        await ws.close(status.WS_1002_PROTOCOL_ERROR, f"{e}")

@router.get("/session/{session_id}/messages", response_model=ListChatMessagesOutput)
async def list_chat_messages(msg_svc: Annotated[MessageService, Depends(get_message_service)],
                             session_id: str) -> JSONResponse:
    """Lists all chat messages for a session.

    Args:
        msg_svc (MessageService): Message service dependency.
        session_id (str): The session ID to retrieve messages for.

    Returns:
        JSONResponse: Response containing list of chat messages.

    Raises:
        HTTPException: If server error occurs (500 Internal Server Error).
    """
    try:
        cl_session_id = UUID(session_id)

        messages = await msg_svc.get_messages(cl_session_id.hex)

        message_list = [m.model_dump() for m in messages]

        return JSONResponse({"messages":message_list},status.HTTP_200_OK)
    except Exception as e:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR,f"{e}") from e