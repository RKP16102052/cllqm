import asyncio
import os
import uuid
import shutil
from datetime import datetime
from typing import List, Optional

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, File, UploadFile, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import aiofiles

from database import get_user, create_user, add_message, get_messages, add_chat, add_chat_member, get_user_chats
from auth import create_access_token, decode_token, hash_password, verify_password

app = FastAPI()

# CORS для разработки
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()

# Хранилище активных WebSocket соединений: user_id -> websocket
active_connections = {}

# Модели
class UserCreate(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class MessageSend(BaseModel):
    chat_id: int
    type: str  # text, image, video, file, voice
    content: str  # для текста – сам текст; для медиа – URL или base64
    reply_to: Optional[int] = None

class ChatCreate(BaseModel):
    type: str  # private, group, channel
    name: Optional[str] = None
    members: List[int]  # список id участников (для private достаточно двух)

# REST endpoints
@app.post("/auth/register")
async def register(user: UserCreate):
    if get_user(user.username):
        raise HTTPException(status_code=400, detail="Username already exists")
    user_id = create_user(user.username, hash_password(user.password))
    return {"user_id": user_id, "username": user.username}

@app.post("/auth/login")
async def login(user: UserLogin):
    db_user = get_user(user.username)
    if not db_user or not verify_password(user.password, db_user['password']):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token(data={"sub": str(db_user['id'])})
    return {"access_token": token, "token_type": "bearer", "user_id": db_user['id'], "username": db_user['username']}

@app.get("/users/me")
async def read_users_me(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    user_id = int(payload.get("sub"))
    return {"user_id": user_id}

@app.post("/chats")
async def create_chat(chat: ChatCreate, credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    current_user_id = int(payload.get("sub"))
    if current_user_id not in chat.members:
        chat.members.append(current_user_id)  # владелец всегда участник
    chat_id = add_chat(chat.type, chat.name)
    for member_id in set(chat.members):
        role = "owner" if member_id == current_user_id else "member"
        add_chat_member(chat_id, member_id, role)
    return {"chat_id": chat_id}

@app.get("/chats")
async def list_chats(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    user_id = int(payload.get("sub"))
    chats = get_user_chats(user_id)
    return chats

@app.post("/upload")
async def upload_file(file: UploadFile = File(...), credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    # Сохраняем файл
    ext = os.path.splitext(file.filename)[1]
    filename = f"{uuid.uuid4().hex}{ext}"
    file_path = f"uploads/{filename}"
    async with aiofiles.open(file_path, 'wb') as out_file:
        content = await file.read()
        await out_file.write(content)
    # Возвращаем URL для доступа
    return {"url": f"/files/{filename}"}

@app.get("/files/{filename}")
async def get_file(filename: str):
    file_path = f"uploads/{filename}"
    if os.path.exists(file_path):
        from fastapi.responses import FileResponse
        return FileResponse(file_path)
    raise HTTPException(status_code=404, detail="File not found")

@app.get("/messages/{chat_id}")
async def get_chat_history(chat_id: int, limit: int = 50, credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    messages = get_messages(chat_id, limit)
    return messages

# WebSocket для чата в реальном времени
@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int):
    await websocket.accept()
    # Получаем токен из query-параметров
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=1008, reason="Missing token")
        return
    payload = decode_token(token)
    if not payload or int(payload.get("sub")) != user_id:
        await websocket.close(code=1008, reason="Invalid token")
        return
    # Проверяем, что user_id авторизован (в реальном приложении передаётся токен)
    active_connections[user_id] = websocket
    try:
        while True:
            data = await websocket.receive_json()
            # data: { "chat_id": ..., "type": ..., "content": ..., "reply_to": ... }
            # Сохраняем в БД
            msg_id = add_message(
                chat_id=data['chat_id'],
                user_id=user_id,
                msg_type=data['type'],
                content=data['content'],
                timestamp=datetime.utcnow().isoformat()
            )
            # Рассылаем участникам чата
            from database import get_chat_members
            members = get_chat_members(data['chat_id'])
            for member_id in members:
                if member_id in active_connections:
                    await active_connections[member_id].send_json({
                        "message_id": msg_id,
                        "chat_id": data['chat_id'],
                        "user_id": user_id,
                        "type": data['type'],
                        "content": data['content'],
                        "timestamp": datetime.utcnow().isoformat(),
                        "reply_to": data.get('reply_to')
                    })
    except WebSocketDisconnect:
        del active_connections[user_id]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)