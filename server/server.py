import asyncio
import websockets
import json
import hashlib
import os
import aiofiles
from datetime import datetime
from database import init_db, get_user, create_user, add_message, get_messages, add_chat_member

connected_clients = {}  # user_id -> websocket

async def handler(websocket, path):
    user_id = None
    try:
        async for message in websocket:
            data = json.loads(message)
            cmd = data.get('cmd')
            if cmd == 'login':
                username = data['username']
                password = data['password']
                user = get_user(username)
                if user and user[2] == hashlib.sha256(password.encode()).hexdigest():
                    user_id = user[0]
                    connected_clients[user_id] = websocket
                    await websocket.send(json.dumps({'status': 'ok', 'user_id': user_id}))
                else:
                    await websocket.send(json.dumps({'status': 'error', 'reason': 'auth'}))
            elif cmd == 'register':
                username = data['username']
                password = data['password']
                if not get_user(username):
                    create_user(username, hashlib.sha256(password.encode()).hexdigest())
                    await websocket.send(json.dumps({'status': 'ok'}))
                else:
                    await websocket.send(json.dumps({'status': 'error', 'reason': 'exists'}))
            elif cmd == 'send_message':
                # user_id должен быть уже известен
                chat_id = data['chat_id']
                msg_type = data['type']
                content = data['content']
                # Для медиа content может быть base64 или ссылка; здесь упрощённо
                msg_id = add_message(chat_id, user_id, msg_type, content, datetime.utcnow().isoformat())
                # Рассылка участникам чата
                members = get_chat_members(chat_id)
                for uid in members:
                    if uid in connected_clients:
                        await connected_clients[uid].send(json.dumps({
                            'cmd': 'new_message',
                            'chat_id': chat_id,
                            'message': {
                                'id': msg_id,
                                'user_id': user_id,
                                'type': msg_type,
                                'content': content,
                                'timestamp': datetime.utcnow().isoformat()
                            }
                        }))
            elif cmd == 'get_history':
                chat_id = data['chat_id']
                limit = data.get('limit', 50)
                msgs = get_messages(chat_id, limit)
                await websocket.send(json.dumps({'cmd': 'history', 'messages': msgs}))
            # другие команды: create_chat, join_chat, upload_file и т.д.
    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        if user_id and user_id in connected_clients:
            del connected_clients[user_id]

async def main():
    init_db()
    async with websockets.serve(handler, "0.0.0.0", 8765):
        await asyncio.Future()  # run forever

if __name__ == "__main__":
    asyncio.run(main())