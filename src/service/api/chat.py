from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from sqlalchemy.orm import Session
from src.database import get_db
from src.service.workflow.state import init_state, get_id
from src.service.workflow.graph_test_1 import graph_executor
import json
from sqlalchemy.sql import exists
from langchain.schema import AIMessage, HumanMessage, SystemMessage
from src.models import UserContext, User, Itinerary


router = APIRouter()

@router.websocket("/ws/itinerary")
async def itinerary_chat(
    websocket: WebSocket,
    db: Session = Depends(get_db),
    user_name: str = Query(None),
    # itinerary_name: str = Query(None),
):
    """WebSocket 处理 AI 交互"""
    await websocket.accept()

    # ✅ 加载历史对话
    user = db.query(User).filter(User.username == user_name).first()
    state = None
    itinerary = None
    if db.query(exists().where(Itinerary.user_id == User.id).where(User.username == user.username)).scalar():
        try:
            while True:
                await websocket.send_text(json.dumps({"role": "System", "content": "您已经存在行程,请选择行程或创建行程"}, ensure_ascii=False))
                await websocket.send_text(json.dumps({"role": "System", "content": "1. 选择行程\n2. 创建行程"}, ensure_ascii=False))
                choice0 = await websocket.receive_text()
                if choice0 == "选择行程":
                    await websocket.send_text(json.dumps({"role": "System", "content": "请选择行程"}, ensure_ascii=False))
                    itineraries = db.query(Itinerary).filter(Itinerary.user_id == user.id).all()
                    for itinerary in itineraries:
                        await websocket.send_text(json.dumps({"role": "System", "content": itinerary.itinerary_name}, ensure_ascii=False))
                    choice1 = await websocket.receive_text()
                    itinerary = db.query(Itinerary).filter(Itinerary.user_id == user.id, Itinerary.itinerary_name == choice1).first()
                    state = init_state(user, itinerary)
                    break
                if choice0 == "创建行程":
                    await websocket.send_text(json.dumps({"role": "System", "content": "请输入行程名字"}, ensure_ascii=False))
                    data = await websocket.receive_text()
                    new_itinerary = Itinerary(
                        user_id=user.id,
                        itinerary_name=data
                    )
                    db.add(new_itinerary)
                    db.commit()
                    db.refresh(new_itinerary)
                    itinerary = db.query(Itinerary).filter(Itinerary.user_id == user.id,
                                                           Itinerary.itinerary_name == data).first()
                    state = init_state(user, new_itinerary)
                    break
        except WebSocketDisconnect:
            print(f"🔴 WebSocket 连接断开 (用户: {user_name})")
    else:
        try:
            while True:
                await websocket.send_text(json.dumps({"role": "System", "content": "请先创建一个行程，输入行程名字"}, ensure_ascii=False))
                data = await websocket.receive_text()
                new_itinerary = Itinerary(
                    user_id=user.id,
                    itinerary_name=data
                )
                db.add(new_itinerary)  # 添加到数据库会话
                db.commit()  # 提交事务
                db.refresh(new_itinerary)  # 刷新对象，获取数据库自动生成的 ID
                itinerary = db.query(Itinerary).filter(Itinerary.user_id == user.id,
                                                       Itinerary.itinerary_name == data).first()
                state = init_state(user, new_itinerary)
                break
        except WebSocketDisconnect:
            print(f"🔴 WebSocket 连接断开 (用户: {user_name})")
            # save_user_context(db, user.id, json.dumps(state))
    try:
        while True:
            data = await websocket.receive_text()
            state["messages"][1] = HumanMessage(content=data)
            state["itinerary_name"] = itinerary.itinerary_name
            # ✅ 运行 `LangGraph` 调用 Qwen 处理对话
            state = graph_executor.invoke(state)
            ai_response = state["messages"][2].content
            new_context = UserContext(user_id=user.id,
                                      itinerary_id=get_id(db,
                                                          user.id,
                                                          itinerary.itinerary_name),
                                      system_text=state["messages"][0].content,
                                      human_text=state["messages"][1].content,
                                      AI_text=state["messages"][2].content)
            db.add(new_context)
            db.commit()
            db.refresh(new_context)
            # itinerary = db.query(Itinerary).filter(Itinerary.user_id == user.id, Itinerary.itinerary_name == itinerary.itinerary_name).first()
            itinerary.destination = state["destination"]
            # itinerary.itinerary_name = state["itinerary_name"]
            itinerary.departure = state["departure"]
            itinerary.start_date = state["start_date"]
            itinerary.end_date = state["end_date"]
            itinerary.time = state["time"]
            itinerary.preferences = state["preferences"]
            itinerary.partner = state["partner"]
            itinerary.details = state["details"]
            db.commit()
            db.refresh(itinerary)
            await websocket.send_text(json.dumps({"role": "assistant", "content": ai_response}, ensure_ascii=False))
            state["messages"] = [SystemMessage(content=''), HumanMessage(content=''), AIMessage(content='')]

    except WebSocketDisconnect:
        print(f"🔴 WebSocket 连接断开 (用户: {user_name})")
        # save_user_context(db, user.id, json.dumps(state))