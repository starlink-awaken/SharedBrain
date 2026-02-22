import json
import asyncio
from fastapi import APIRouter
from pydantic import BaseModel
from fastapi.responses import StreamingResponse

router = APIRouter()


class ChatRequest(BaseModel):
    message: str


@router.post("/api/chat")
async def chat(payload: ChatRequest):
    """
    SSE Chat endpoint: streams a response word-by-word.
    Accepts {"message": "user query"} and returns text/event-stream.
    """

    async def generate():
        words = payload.message.strip().split()
        if not words:
            yield f"data: {json.dumps({'type': 'error', 'content': 'Empty message'})}\n\n"
            return

        # Opening event
        yield f"data: {json.dumps({'type': 'start', 'content': ''})}\n\n"

        # Simulate streaming response: echo back word-by-word
        response_text = f"Echo: {payload.message}"
        for word in response_text.split():
            await asyncio.sleep(0.05)
            yield f"data: {json.dumps({'type': 'token', 'content': word + ' '})}\n\n"

        # Done event
        yield f"data: {json.dumps({'type': 'done', 'content': ''})}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")
