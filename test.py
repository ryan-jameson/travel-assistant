# import websocket
import websocket
import json


def test_websocket():
    # ws = websocket.WebSocket()
    ws = websocket.create_connection("ws://127.0.0.1:8000/ws/itinerary") # 连接 WebSocket 服务器

    # ✅ 发送初始化消息，模拟用户提交行程信息
    initial_request = {
        "user_id": 1,
        "departure": "北京",
        "destination": "",
        "start_date": "",
        "end_date": "",
        "preferences": []
    }
    ws.send(json.dumps(initial_request))

    # ✅ 期望收到 AI 的首次引导
    first_response = ws.recv()
    print("🎯 AI 首次提示:", first_response)

    # ✅ 发送用户输入
    user_message = "我想去一个适合春天旅行的地方"
    ws.send(json.dumps({"message": user_message}))

    # ✅ 期望收到 AI 的推荐
    ai_response = ws.recv()
    print("🤖 AI 推荐:", ai_response)

    ws.close()


if __name__ == "__main__":
    test_websocket()