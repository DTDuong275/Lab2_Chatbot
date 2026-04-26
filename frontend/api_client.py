import requests

API_BASE = "http://localhost:8000"

def signup(email: str, password: str):
    r = requests.post(f"{API_BASE}/auth/signup", json={
        "email": email,
        "password": password
    })
    r.raise_for_status()
    return r.json()

def login(email: str, password: str):
    r = requests.post(f"{API_BASE}/auth/login", json={
        "email": email,
        "password": password
    })
    r.raise_for_status()
    return r.json()

def google_login(id_token: str):
    r = requests.post(f"{API_BASE}/auth/google", json={
        "id_token": id_token
    })
    r.raise_for_status()
    return r.json()

def get_messages(id_token: str, session_id: str, limit: int = 8):
    r = requests.get(
        f"{API_BASE}/chat/messages",
        params={"limit": limit, "session_id": session_id},
        headers={"Authorization": f"Bearer {id_token}"}
    )
    r.raise_for_status()
    return r.json()

def send_chat(id_token: str, message: str, session_id: str):
    r = requests.post(
        f"{API_BASE}/chat",
        json={"message": message, "session_id": session_id},
        headers={"Authorization": f"Bearer {id_token}"}
    )
    r.raise_for_status()
    return r.json()

def get_sessions(id_token: str):
    r = requests.get(f"{API_BASE}/chat/sessions", headers={"Authorization": f"Bearer {id_token}"})
    return r.json()

def create_new_session(id_token: str, message: str):
    r = requests.post(f"{API_BASE}/chat/new-session", 
                     json={"message": message, "session_id": ""}, # session_id để trống vì đang tạo mới
                     headers={"Authorization": f"Bearer {id_token}"})
    return r.json()["session_id"]

def delete_session(id_token: str, session_id: str):
    r = requests.delete(
        f"{API_BASE}/chat/sessions/{session_id}",
        headers={"Authorization": f"Bearer {id_token}"}
    )
    r.raise_for_status()
    return r.json()