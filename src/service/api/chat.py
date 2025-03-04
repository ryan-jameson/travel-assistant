from fastapi import APIRouter, WebSocket, Depends
from sqlalchemy.orm import Session
from src.database import get_db
from src.service.workflow.graph_test import update_itinerary_state, initialize_messages
from src.service.schemas.itinerary import ItineraryRequest
import json

router = APIRouter()

@router.websocket("/ws/itinerary")
async def itinerary_chat(websocket: WebSocket, db: Session = Depends(get_db)):
    await websocket.accept()

    # ✅ 1️⃣ **获取用户 ID 并初始化状态**
    data = await websocket.receive_text()
    request_data = json.loads(data)
    request = ItineraryRequest(**request_data)
    state = initialize_messages(request, db)

    # ✅ 2️⃣ **发送系统引导消息**
    if not state["messages"]:
        ai_message = "你好！我是你的旅行助手，我可以帮助你规划旅行。\n请告诉我你的需求，例如出发地、目的地或旅行时间。"
        state["messages"].append({"role": "assistant", "content": ai_message})
        await websocket.send_text(json.dumps({"role": "assistant", "content": ai_message}))

    try:
        while True:
            # ✅ 3️⃣ **用户发送消息**
            user_message = await websocket.receive_text()
            print(f"📩 用户输入: {user_message}")

            # ✅ 4️⃣ **AI 处理用户输入**
            updated_state, ai_reply = update_itinerary_state(user_message, request, db)

            # ✅ 5️⃣ **流式返回 AI 回复**
            for char in ai_reply:
                await websocket.send_text(json.dumps({"role": "assistant", "content": char}))

            # ✅ 6️⃣ **更新当前状态**
            state = updated_state

    except Exception as e:
        print(f"❌ WebSocket 连接错误: {e}")
    finally:
        await websocket.close()
        print("🔴 WebSocket 连接已关闭")