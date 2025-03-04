import React, { useState, useEffect } from "react";

const ChatComponent = () => {
    const [messages, setMessages] = useState([]);
    const [input, setInput] = useState("");
    const [ws, setWs] = useState(null);

    useEffect(() => {
        const socket = new WebSocket("ws://127.0.0.1:8000/ws/itinerary");

        socket.onopen = () => {
            console.log("✅ WebSocket 连接成功");
            socket.send(JSON.stringify({
                "user_id": 1,
                "departure": "",
                "destination": "",
                "start_date": "",
                "end_date": "",
                "preferences": []
            }));
        };

        socket.onmessage = (event) => {
            const data = JSON.parse(event.data);
            setMessages((prev) => [...prev, data]);
        };

        socket.onclose = () => console.log("🔴 WebSocket 连接已关闭");

        setWs(socket);
        return () => socket.close();
    }, []);

    const sendMessage = () => {
        if (ws && input.trim()) {
            ws.send(input);
            setMessages((prev) => [...prev, { role: "user", content: input }]);
            setInput("");
        }
    };

    return (
        <div className="chat-container">
            <div className="chat-box">
                {messages.map((msg, index) => (
                    <div key={index} className={`chat-message ${msg.role}`}>
                        {msg.content}
                    </div>
                ))}
            </div>
            <div className="chat-input">
                <input
                    type="text"
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    placeholder="请输入..."
                />
                <button onClick={sendMessage}>发送</button>
            </div>
        </div>
    );
};

export default ChatComponent;