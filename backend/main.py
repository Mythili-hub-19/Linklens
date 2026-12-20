# ============================================================
# MEMBER 2 — COMPLETE BACKEND + AI ORCHESTRATION
# ============================================================

from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from ai_analysis import (
    chat_with_ai,
    generate_scan_explanation
)

from database import (
    create_conversation,
    conversation_exists,
    delete_analysis,
    delete_conversation,
    get_analysis,
    get_analysis_history,
    get_analytics,
    get_chat_messages,
    get_conversations,
    initialize_database,
    save_analysis,
    save_chat_message
)

from detection import analyze_input


BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")


app = FastAPI(
    title="LinkLens API",
    description="Phishing Awareness and AI Security Assistant",
    version="3.0.0"
)


# Initialize database
initialize_database()


# ============================================================
# REQUEST MODELS
# MEMBER 2 — BACKEND
# ============================================================

class LinkRequest(BaseModel):

    user_input: str = Field(
        min_length=1,
        max_length=10000
    )


class ChatRequest(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=4000
    )

    conversation_id: Optional[str] = None

    analysis_id: Optional[int] = None


# ============================================================
# API 1 — HEALTH CHECK
# MEMBER 2
# ============================================================

@app.get("/api/health")
def health_check():

    return {
        "status": "running",
        "application": "LinkLens",
        "version": "3.0.0"
    }


# ============================================================
# API 2 — SCAN + DETECTION + AI + DATABASE
# MEMBER 2
# ============================================================

@app.post("/api/analyze")
def analyze_link(request: LinkRequest):

    user_input = request.user_input.strip()

    if not user_input:

        raise HTTPException(
            status_code=400,
            detail="Please enter a URL or message."
        )

    # MEMBER 3 — Run detection engine
    detection_result = analyze_input(user_input)

    # MEMBER 2 — Generate AI explanation
    ai_result = generate_scan_explanation(
        user_input,
        detection_result
    )

    # MEMBER 2 calls MEMBER 3 database function
    analysis_id = save_analysis(
        user_input,
        detection_result,
        ai_result
    )

    return {
        **detection_result,
        "analysis_id": analysis_id,
        "ai": ai_result
    }


# ============================================================
# API 3 — SCAN HISTORY
# MEMBER 2 — API
# MEMBER 3 — DATABASE RETRIEVAL
# ============================================================

@app.get("/api/history")
def analysis_history():

    history = get_analysis_history()

    return {
        "total_records": len(history),
        "history": history
    }


# ============================================================
# API 4 — DELETE SCAN HISTORY ITEM
# MEMBER 2 + MEMBER 3
# ============================================================

@app.delete("/api/history/{analysis_id}")
def remove_analysis(analysis_id: int):

    deleted = delete_analysis(analysis_id)

    if not deleted:

        raise HTTPException(
            status_code=404,
            detail="Analysis record not found."
        )

    return {
        "deleted": True,
        "analysis_id": analysis_id
    }


# ============================================================
# API 5 — AI CHATBOT
# MEMBER 2 — COMPLETE AI LOGIC
# MEMBER 3 — DATABASE STORAGE
# ============================================================

@app.post("/api/chat")
def chat(request: ChatRequest):

    message = request.message.strip()

    if not message:

        raise HTTPException(
            status_code=400,
            detail="Please enter a message."
        )

    conversation_id = request.conversation_id

    # Create a new conversation if needed
    if conversation_id:

        if not conversation_exists(conversation_id):

            raise HTTPException(
                status_code=404,
                detail="Conversation not found."
            )

    else:

        conversation_id = create_conversation(
            message[:55]
        )

    # Retrieve previous conversation context
    prior_messages = get_chat_messages(
        conversation_id,
        limit=20
    )

    # Optional scan context
    scan_context = None

    if request.analysis_id is not None:

        matching = get_analysis(
            request.analysis_id
        )

        if matching:

            scan_context = {
                "risk_score": matching["risk_score"],
                "risk_level": matching["risk_level"],
                "warnings": matching["warnings"],
                "matched_signals": matching["matched_signals"],
                "ai_explanation": matching["ai_explanation"]
            }

    # Save user message
    save_chat_message(
        conversation_id,
        "user",
        message
    )

    # MEMBER 2 — GPT chatbot
    try:

        answer = chat_with_ai(
            prior_messages,
            message,
            scan_context
        )

    except Exception as e:

        # Shows the real error in the terminal (for debugging)
        print("AI ERROR:", repr(e))

        answer = (
            "The AI service is temporarily unavailable. "
            "Your message has been saved. Please try again."
        )

    # Save assistant response
    save_chat_message(
        conversation_id,
        "assistant",
        answer
    )

    return {
        "conversation_id": conversation_id,
        "reply": answer,
        "messages": get_chat_messages(conversation_id)
    }


# ============================================================
# API 6 — CHAT HISTORY
# MEMBER 2 API + MEMBER 3 DATABASE
# ============================================================

@app.get("/api/chat/conversations")
def list_conversations():

    return {
        "conversations": get_conversations()
    }


@app.get("/api/chat/conversations/{conversation_id}")
def read_conversation(conversation_id: str):

    if not conversation_exists(conversation_id):

        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    return {
        "conversation_id": conversation_id,
        "messages": get_chat_messages(
            conversation_id,
            limit=100
        )
    }


@app.delete("/api/chat/conversations/{conversation_id}")
def remove_conversation(conversation_id: str):

    deleted = delete_conversation(conversation_id)

    if not deleted:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    return {
        "deleted": True,
        "conversation_id": conversation_id
    }


# ============================================================
# API 7 — ANALYTICS
# MEMBER 2 API + MEMBER 3 DATABASE
# ============================================================

@app.get("/api/analytics")
def analytics():

    return get_analytics()


# ============================================================
# SERVE FRONTEND
# MEMBER 2 — BACKEND INTEGRATION
# ============================================================

# FIX: StaticFiles crashes at start-up if the folder does not exist.
(BASE_DIR / "static").mkdir(exist_ok=True)

app.mount(
    "/",
    StaticFiles(
        directory=BASE_DIR / "static",
        html=True
    ),
    name="static"
)


# ============================================================
# RUN DIRECTLY:  python main.py
# (same as: uvicorn main:app --reload)
# ============================================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=False
    )