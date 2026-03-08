"""FastAPI application for Bedrock AgentCore container."""

import json
import logging

from dotenv import load_dotenv

load_dotenv()

from fastapi import Depends, FastAPI, Request
from fastapi.responses import StreamingResponse
from langchain_core.messages import AIMessageChunk, HumanMessage

from teilur.agent import agent
from teilur.auth.cognito import get_current_user
from teilur.observability.langfuse_setup import get_langfuse_handler

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Teilur", version="0.1.0")


@app.get("/ping")
async def ping():
    """Health check endpoint required by AgentCore."""
    import time
    return {"status": "Healthy", "time_of_last_update": int(time.time())}


@app.post("/invocations")
async def invocations(request: Request):
    """Main agent invocation endpoint with SSE streaming.

    Expects JSON body: {"prompt": "...", "session_id": "..."}
    Returns SSE stream: data: {"token": "..."}\n\n ... data: [DONE]\n\n
    """
    body = await request.json()
    prompt = body.get("prompt", "")
    session_id = body.get("session_id")

    if not prompt:
        return {"error": "prompt is required"}

    langfuse_handler = get_langfuse_handler(session_id=session_id)
    logger.info(f"Invocation received, session={session_id}")

    messages = [HumanMessage(content=prompt)]

    async def event_stream():
        try:
            async for event in agent.astream(
                {"messages": messages},
                config={
                    "callbacks": [langfuse_handler],
                    "configurable": {"thread_id": session_id or "default"},
                },
                stream_mode="messages",
            ):
                msg, metadata = event
                if isinstance(msg, AIMessageChunk) and msg.content:
                    # Only stream text content, not tool calls
                    if isinstance(msg.content, str):
                        token_data = json.dumps({"token": msg.content})
                        yield f"data: {token_data}\n\n"
                    elif isinstance(msg.content, list):
                        for block in msg.content:
                            if isinstance(block, dict) and block.get("type") == "text":
                                token_data = json.dumps({"token": block["text"]})
                                yield f"data: {token_data}\n\n"
        except Exception as e:
            logger.error(f"Stream error: {e}")
            error_data = json.dumps({"error": str(e)})
            yield f"data: {error_data}\n\n"
        finally:
            if hasattr(langfuse_handler, "flush"):
                langfuse_handler.flush()
            yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
