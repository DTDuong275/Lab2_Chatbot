# :robot: Lab2_Chatbot
---
# :gear: Hướng dẫn cài đặt môi trường
- Đầu tiên bạn hãy đảm bảo đã tải toàn bộ source code của project về, tất cả các thư viện cần thiết được lưu trong file `requirements.txt`.
- Mở terminal tại thư mục của project và chạy lệnh dưới đây:
```c
pip install -r requirements.txt
```
- Sau khi đã cài xong các thư viện trong file, nếu trong quá trình chạy ứng dụng có báo thiếu thư viện nào thì bạn hãy install thư viện đó nhé. Nếu thiếu `setuptools` thì bạn chạy lệnh sau:
```c
python -m pip install setuptools==810.0.0
```
- Tiếp đến tại thư mục của project bạn tạo folder `.streamlit` chứa file `.secrets.toml`, tại đây hãy bổ sung những secrets, token, private key của `[firebase_client]`,`[firebase_admin]` và `[google-login]`.
---
# :arrow_forward: Hướng dẫn chạy chương trình
**1. Backend**
- Đầu tiên bạn mở trang web [Google Colab](https://colab.research.google.com/) sau đó tải tệp `Ollama_Pinggy.ipnyb` lên
- Tiếp đó bạn lần lượt nhấn thực thi các đoạn code đến cuối
- Lúc này bạn sẽ mở terminal (cửa sổ dòng lệnh) của Google Colab rồi chạy lệnh sau:
```c
ssh -p 443 -R0:localhost:11434 qr@a.pinggy.io
```
<small>*Note: Gõ yes nếu chương trình có hỏi yes/no*.</small>
- Sau khi gõ dòng lệnh trên bạn sẽ nhận được một link Pinggy, bạn quay lại project vô file `backend/services/ollama_service.py` cập nhật đường link trong biến `OLLAMA_HOST` bằng link sinh ra từ pinggy.io. 
<small>**Ví dụ:** Nhận được `https://zljhz-136-117-13-58.run.pinggy-free.link` ta sẽ thay vào thành:
```c
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "https://zljhz-136-117-13-58.run.pinggy-free.link")
```
</small>

- Cuối cùng bạn mở terminal lên và chạy lệnh dưới đây:
```c
python -m uvicorn backend.app.main:app --reload --port 8000
```
**2. Frontend**
- Bạn mở thêm một terminal rồi chạy lệnh sau:
```c
python -m streamlit run frontend/app.py
```
Sau khi đã chạy xong backend và frontend thì chương trình sẽ tự động mở ứng dụng lên tại đường dẫn là `http://localhost:8501/`.

---
# :tv: Video demo
Link video: [Video demo cho ứng dụng chatbot](https://youtu.be/iAMT-Kq6vpA)

[![Video demo cho ứng dụng chatbot](https://img.youtube.com/vi/iAMT-Kq6vpA/0.jpg)](https://www.youtube.com/watch?v=iAMT-Kq6vpA)

