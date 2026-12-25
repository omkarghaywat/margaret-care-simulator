from __future__ import annotations

import os
import time
import uuid
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()

from simulator import create_session, make_feedback, process_student_message
from llm_adapter import configured as llm_configured, generate_reply

app = FastAPI(
    title="Margaret Care Conversation Simulator",
    description="A fictional, privacy-first communication practice prototype.",
    version="1.0.0",
)

# In-memory only: sessions disappear when the server stops.
SESSIONS: dict[str, dict[str, Any]] = {}


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=8, max_length=100)
    message: str = Field(min_length=1, max_length=2000)


class SessionRequest(BaseModel):
    session_id: str = Field(min_length=8, max_length=100)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "mode": "optional-llm" if llm_configured() else "local-simulator", "storage": "in-memory only"}


@app.post("/api/session/start")
def start_session() -> dict[str, Any]:
    session_id = uuid.uuid4().hex
    state = create_session()
    for old, data in list(SESSIONS.items()):
        if time.time() - data["created"] > 3600:
            SESSIONS.pop(old, None)
    state["created"] = time.time()
    SESSIONS[session_id] = state
    return {
        "session_id": session_id,
        "greeting": state["messages"][0]["content"],
        "memory_summary": state.get("memory_summary", []),
        "mode": "optional-llm" if llm_configured() else "local-simulator",
        "privacy": "This prototype does not save conversation data to disk.",
    }


@app.post("/api/chat")
def chat(request: ChatRequest) -> dict[str, Any]:
    state = SESSIONS.get(request.session_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Session not found. Please start a new session.")
    try:
        result = process_student_message(state, request.message)
        if result.get("llm_eligible") and llm_configured():
            model_reply = generate_reply(state)
            if model_reply:
                result["reply"] = model_reply
                state["messages"][-1]["content"] = model_reply
                result["mode"] = "optional-llm"
            else:
                result["mode"] = "local-fallback"
        else:
            result["mode"] = "local-simulator"
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return result


@app.post("/api/session/end")
def end_session(request: SessionRequest) -> dict[str, Any]:
    state = SESSIONS.get(request.session_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Session not found. Please start a new session.")
    if state["ended"]:
        raise HTTPException(status_code=400, detail="This session has already ended.")
    state["ended"] = True
    feedback = make_feedback(state)
    # Clear transcript and state from memory after producing feedback.
    del SESSIONS[request.session_id]
    return {"feedback": feedback, "cleared": True}


@app.post("/api/session/reset")
def reset_session(request: SessionRequest) -> dict[str, Any]:
    if request.session_id in SESSIONS:
        del SESSIONS[request.session_id]
    return {"reset": True}


static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(os.path.join(static_dir, "index.html"))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
