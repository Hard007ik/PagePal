"""
What: FastAPI app entrypoint. Connects all the pieces.
Why:  Exposes a secure API for the Chrome extension to call.
"""

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel

# Import our new helper functions
from ingest import create_vectorstore
from gemini_client import get_agent_response

app = FastAPI(debug=True)

class IngestRequest(BaseModel):
    context: str

class AskRequest(BaseModel):
    query: str
    conversation_id: str


@app.post("/ingest")
async def handle_ingest(request: IngestRequest):
    """
    Handles a user's website text content.
    Creates a vector store and saves the raw text to disk.
    """
    print(f"Received {len(request.context)} chars for ingestion.")
    
    success = create_vectorstore(page_content=request.context)
    
    if success:
        print("Vector store and raw text created successfully.")
        return {"status": "ok"}
    else:
        print("Failed to create vector store or raw text file.")
        return {"status": "failed"}


@app.post("/ask")
async def handle_ask(request: AskRequest):
    """
    Handles a user's question by routing it to the
    new intelligent agent, using the conversation_id.
    """
    print(f"Received query: {request.query} for convo: {request.conversation_id}")
    
    answer = get_agent_response(
        query=request.query,
        conversation_id=request.conversation_id
    )
    
    return {
        "answer": answer,
        "source": "gemini_agent"
    }

@app.get("/")
async def health_check():
    """ A simple endpoint to check if the server is running. """
    return {"status": "ok"}

# run server
if __name__ == "__main__":
    print("Starting FastAPI server on http://127.0.0.1:8000")
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

