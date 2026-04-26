from fastapi import APIRouter, Depends, HTTPException, Query

from backend.app.dependencies.auth import get_current_user
from backend.app.schemas.chat import ChatRequest
from backend.app.services.firestore_service import save_message, load_last_messages, get_user_sessions, create_session, delete_user_session
from backend.app.services.ollama_service import chat_with_model

router = APIRouter(prefix="/chat", tags=["chat"])

WELCOME_MESSAGE = {
    "role": "assistant",
    "content": "Xin chào 👋! Tui là Dtonn. Tui có thể giúp gì cho bạn?"
}

@router.get("/messages")
def get_messages(session_id: str, limit: int = Query(default=8, ge=1, le=50), user=Depends(get_current_user)):
    msgs = load_last_messages(user["uid"], session_id, limit=limit)
    return msgs if msgs else [WELCOME_MESSAGE]

@router.post("")
def chat(payload: ChatRequest, user=Depends(get_current_user)):
    try:
        save_message(user["uid"], payload.session_id, "user", payload.message)

        history = load_last_messages(user["uid"], payload.session_id, limit=8)
        reply = chat_with_model(history)

        save_message(user["uid"], payload.session_id, "assistant", reply)

        return {"reply": reply}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sessions")
def list_sessions(user=Depends(get_current_user)):
    return get_user_sessions(user["uid"])

@router.post("/new-session")
def new_session(payload: ChatRequest, user=Depends(get_current_user)):
    # Tạo session mới khi người dùng gửi tin nhắn đầu tiên
    sid = create_session(user["uid"], payload.message)
    return {"session_id": sid}

@router.delete("/sessions/{session_id}")
def delete_session(session_id: str, user=Depends(get_current_user)):
    try:
        delete_user_session(user["uid"], session_id)
        return {"message": "Đã xóa cuộc trò chuyện thành công"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))