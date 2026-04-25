from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.routers.auth import router as auth_router
from backend.app.routers.chat import router as chat_router

app = FastAPI(title="DT DUong Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(chat_router)

@app.get("/health")
def health():
    return {"status": "ok"}

# @app.get('/')
# async def index():
#     """Giới thiệu hệ thống API"""
#     return {
#         "message": "Chat bot AI",
#         "model": "llama3.2:1b"
#     }