import streamlit as st
from collections import deque
import requests
from datetime import datetime, timezone

from api_client import signup, login, google_login, get_messages, send_chat, get_sessions, create_new_session, delete_session

st.set_page_config(page_title="DT Duong Chat Bot", page_icon="💬")

WELCOME = {"role": "assistant", "content": "Xin chào 👋! Tui là Dtonn. Tui có thể giúp gì cho bạn?"}

if "user" not in st.session_state:
    st.session_state.user = None

if "messages" not in st.session_state:
    st.session_state.messages = deque([WELCOME], maxlen=8)

if "show_signup" not in st.session_state:
    st.session_state.show_signup = False

if "show_login" not in st.session_state:
    st.session_state.show_login = True

def format_time(iso_string):
    if not iso_string: return ""
    from datetime import datetime
    dt = datetime.fromisoformat(iso_string.replace("Z", "+00:00"))
    return dt.strftime("%H:%M - %d/%m/%Y")

def load_history():
    if not st.session_state.user:
        return
    try:
        msgs = get_messages(st.session_state.user["idToken"], limit=8)
        st.session_state.messages = deque(msgs, maxlen=8)
    except Exception:
        st.session_state.messages = deque([WELCOME], maxlen=8)


def clear_google_query_params():
    try:
        st.query_params.clear()
    except Exception:
        pass


def handle_google_login_callback():
    if st.session_state.user:
        return

    params = st.query_params
    raw_token = params.get("id_token")

    if not raw_token:
        return

    id_token = raw_token[0] if isinstance(raw_token, list) else raw_token
    #print(f"DEBUG: Token nhận được: {id_token[:50]}...")

    try:
        user = google_login(id_token)
        st.session_state.user = user
        load_history()
        clear_google_query_params()
        st.success("Đăng nhập Google thành công")
        st.rerun()
    except requests.HTTPError as e:
        # Lấy thông tin chi tiết từ Backend trả về
        try:
            error_detail = e.response.json().get("detail", "Không có chi tiết")
        except:
            error_detail = e.response.text
            
        st.error(f"Đăng nhập Google thất bại: {error_detail}")
        print(f"Lỗi chi tiết từ Backend: {error_detail}") # Xem ở terminal VSC
        clear_google_query_params()
    except Exception as e:
        st.error(f"Lỗi xử lý Google login: {e}")
        clear_google_query_params()


def login_form():
    st.subheader("Đăng nhập")

    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Mật khẩu", type="password")
        submitted = st.form_submit_button("Đăng nhập")
        goto_signup = st.form_submit_button("Chưa có tài khoản? Đăng ký")

    if goto_signup:
        st.session_state.show_signup = True
        st.session_state.show_login = False
        st.rerun()

    if submitted:
        try:
            user = login(email, password)
            st.session_state.user = user
            load_history()
            st.success("Đăng nhập thành công")
            st.rerun()
        except requests.HTTPError as e:
            st.error(f"Đăng nhập thất bại: {e}")
        except Exception as e:
            st.error(f"Lỗi đăng nhập: {e}")

    st.markdown("### Hoặc")

    google_login_url = dict(st.secrets["google-login"])["google-url"]

    if google_login_url:
        st.markdown(
        f'''
        <a href="{google_login_url}" target="_self" style="
            display: inline-block;
            width: 100%;
            text-align: center;
            padding: 0.6rem 1rem;
            background-color: white;
            color: black;
            text-decoration: none;
            border-radius: 0.5rem;
            border: 1px solid #ddd;
            font-weight: 600;
        ">
            <img src="https://fonts.gstatic.com/s/i/productlogos/googleg/v6/24px.svg" 
                 style="width: 20px; height: 20px; margin-right: 12px;">
            Đăng nhập với Google
        </a>
        ''',
        unsafe_allow_html=True,
    )
    else:
        st.info(
            "Chưa cấu hình Google-login trong secrets. "
            "Hãy thêm URL đăng nhập Google để dùng tính năng này."
        )


def signup_form():
    st.subheader("Đăng ký")
    with st.form("signup_form"):
        email = st.text_input("Email")
        password = st.text_input("Mật khẩu", type="password")
        submitted = st.form_submit_button("Tạo tài khoản")
        goto_login = st.form_submit_button("Đã có tài khoản? Đăng nhập")

    if goto_login:
        st.session_state.show_signup = False
        st.session_state.show_login = True
        st.rerun()

    if submitted:
        try:
            signup(email, password)
            st.success("Tạo tài khoản thành công, hãy đăng nhập")
            st.session_state.show_signup = False
            st.session_state.show_login = True
            st.rerun()
        except requests.HTTPError as e:
            st.error(f"Đăng ký thất bại: {e}")
        except Exception as e:
            st.error(f"Lỗi đăng ký: {e}")


handle_google_login_callback()

st.title("Hỏi đáp cùng DT Duong :sunglasses:")

if st.session_state.user:
    st.success(f"Đang đăng nhập: {st.session_state.user['email']}")
    if st.button("Đăng xuất"):
        st.session_state.user = None
        st.session_state.messages = deque([WELCOME], maxlen=8)
        clear_google_query_params()
        st.rerun()
else:
    if st.session_state.show_signup:
        signup_form()
    else:
        login_form()

st.divider()
# 1. Khởi tạo các giá trị session_state cần thiết
if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = None
if "sessions" not in st.session_state:
    st.session_state.sessions = []


if st.session_state.user:
    token = st.session_state.user["idToken"]
    
    # 2. Tự động lấy danh sách session nếu chưa có
    if not st.session_state.sessions:
        try:
            st.session_state.sessions = get_sessions(token)
        except Exception as e:
            st.error(f"Không thể tải lịch sử: {e}")


    with st.sidebar:
        st.write(f"👤 **{st.session_state.user['email']}**")
        if st.button("➕ Cuộc trò chuyện mới", use_container_width=True):
            st.session_state.current_session_id = None
            st.session_state.messages = []
            st.rerun()
            
        st.divider()
        st.write("### Lịch sử trò chuyện")
        sessions = get_sessions(st.session_state.user["idToken"])
        if isinstance(sessions, list):
            for s in sessions:
                if isinstance(s, dict):
                    col1, col2 = st.sidebar.columns([0.8, 0.2])
                    with col1:
                        if st.button(s["title"], key=s["id"], use_container_width=True):
                            st.session_state.current_session_id = s["id"]
                            st.session_state.messages = get_messages(st.session_state.user["idToken"], s["id"])
                            st.rerun()
                    with col2:
                        if st.button("🗑️", key=f"del_{s['id']}"):
                            delete_session(token, s["id"])
                            st.session_state.sessions = [x for x in st.session_state.sessions if x['id'] != s['id']]
                            if st.session_state.current_session_id == s["id"]:
                                st.session_state.current_session_id = None
                                st.session_state.messages = []
                            st.rerun()


    for msg in list(st.session_state.messages):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if "created_at" in msg:
                st.caption(f"🕒 {format_time(msg['created_at'])}")

    prompt = st.chat_input("Nhập tin nhắn...")
    if prompt:
        token = st.session_state.user["idToken"]
        # Nếu chưa có session (chat mới), tạo session trước
        if not st.session_state.get("current_session_id"):
            sid = create_new_session(token, prompt)
            st.session_state.current_session_id = sid

        now_iso = datetime.now().isoformat()
        st.session_state.messages.append({
            "role": "user", 
            "content": prompt,
            "created_at": now_iso # Thêm vào đây
        })
        with st.chat_message("user"):
            st.markdown(prompt)

        try:
            res = send_chat(st.session_state.user["idToken"], prompt, st.session_state.current_session_id)
            reply = res["reply"]
        except Exception as e:
            reply = f"Lỗi backend: {e}"

        st.session_state.messages.append({
            "role": "assistant", 
            "content": reply,
            "created_at": datetime.now().isoformat() # Thêm vào đây
        })
        st.rerun()