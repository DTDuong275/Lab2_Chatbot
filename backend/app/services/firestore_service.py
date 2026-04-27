from datetime import datetime, timezone
from backend.app.core.firebase_config import get_firestore
from firebase_admin import firestore

db = get_firestore()

def save_message(uid: str, session_id: str, role: str, content: str):
    now = datetime.now(timezone.utc).isoformat()
    doc = {
        "role": role,
        "content": content,
        "created_at": now,
        "ts": datetime.now(timezone.utc)
    }
    db.collection("chats").document(uid).collection("sessions")\
        .document(session_id).collection("messages").add(doc)

def load_last_messages(uid: str, session_id: str, limit: int = 8):
    q = (
        db.collection("chats")
        .document(uid)
        .collection("sessions")
        .document(session_id)
        .collection("messages")
        .order_by("ts", direction=firestore.Query.DESCENDING)
        .limit(limit)
    )

    docs = list(q.stream())
    docs.reverse()

    return [
        {
            "role": d.to_dict().get("role", "assistant"),
            "content": d.to_dict().get("content", ""),
            "created_at": d.to_dict().get("created_at", "")
        }
        for d in docs
    ]

def create_session(uid: str, first_message: str):
    # Tạo tiêu đề dựa trên tin nhắn đầu tiên (cắt ngắn 30 ký tự)
    title = (first_message[:30] + '...') if len(first_message) > 30 else first_message
    session_ref = db.collection("chats").document(uid).collection("sessions").document()
    session_ref.set({
        "title": title,
        "created_at": datetime.now(timezone.utc)
    })
    return session_ref.id

def get_user_sessions(uid: str):
    # Lấy danh sách các cuộc hội thoại cũ cho Sidebar
    sessions = db.collection("chats").document(uid).collection("sessions")\
                 .order_by("created_at", direction=firestore.Query.DESCENDING).stream()
    return [{"id": s.id, "title": s.to_dict().get("title", "No Title")} for s in sessions]

def delete_user_session(uid: str, session_id: str):
    session_ref = db.collection("chats").document(uid).collection("sessions").document(session_id)
    # Xóa các tin nhắn con trước
    messages = session_ref.collection("messages").stream()
    for msg in messages:
        msg.reference.delete()
    session_ref.delete()

