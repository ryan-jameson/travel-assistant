import React, { useEffect, useState, useRef } from 'react';
import { useAuth } from '../context/AuthContext';
import { Button, Card, Input, List, Steps, message } from 'antd';
import { Comment } from '@ant-design/compatible';

export default function TravelAssistant() {
  const { token, user } = useAuth();
  const [messages, setMessages] = useState([]);
  const [inputMsg, setInputMsg] = useState('');
  const [itinerary, setItinerary] = useState(null);
  const [isWsReady, setIsWsReady] = useState(false);
  const ws = useRef(null);

  // WebSocket 初始化
  useEffect(() => {
    console.log('当前auth状态:', { token, user });
    if (!token || !user) return;
    
    const WS_BASE = (process.env.REACT_APP_API_BASE || 'http://localhost:8000').replace(/^http/, 'ws');
    const socket = new WebSocket(`${WS_BASE}/chat/ws/itinerary?user_name=${user.username}`);
    ws.current = socket;
    
    socket.onopen = () => {
      setIsWsReady(true);
      console.log('已连接到助手服务');
    };

    socket.onerror = (error) => {
      console.log('连接异常，请刷新页面');
      setIsWsReady(false);
    };

    socket.onclose = () => setIsWsReady(false);

    // 修正后的消息处理
    socket.onmessage = (e) => {
      try {
        const data = JSON.parse(e.data);
        console.log("[WebSocket] 解析后的消息:", data);

        // 处理行程数据更新
        if (data.itinerary) {
          setItinerary(data.itinerary);
        }

        // 消息处理
        setMessages(prev => [...prev, {
          role: data.role.toLowerCase(),
          content: data.content,
        }]);

      } catch (error) {
        console.error("[WebSocket] 消息处理失败:", error);
      }
    };

    return () => socket.close();
  }, [token, user]);

  // 修正后的发送方法
  const sendMessage = (content) => {
    if (!isWsReady) {
      message.warning('连接尚未就绪');
      return;
    }
    
    const trimmedContent = content?.trim();
    if (!trimmedContent) {
      message.warning('请输入有效内容');
      return;
    }
    
    try {
      ws.current.send(trimmedContent);
      setMessages(prev => [...prev, {
        role: 'user',
        content: trimmedContent
      }]);
      setInputMsg('');
    } catch (error) {
      message.error(`发送失败: ${error.message}`);
    }
  };

  return (
    <div className="container">
      <Card
        title="理宝：增强检索驱动的旅游热点建筑知识大模型推荐系统"
        style={{ width: 800 }}
      >
        {/* 消息列表 */}
        <List
          dataSource={messages}
          renderItem={(msg) => (
            <Comment
              author={msg.role === 'user' ? '您' : msg.role === 'system' ? '系统' :'理宝'}
              content={<p>{msg.content}</p>}
              className={msg.role}
            />
          )}
        />

        {/* 输入区域 */}
        <div style={{ marginTop: 20 }}>
          <Input.TextArea
            value={inputMsg}
            onChange={(e) => setInputMsg(e.target.value)}
            onPressEnter={(e) => {
              e.preventDefault();
              sendMessage(inputMsg);
            }}
            placeholder="请输入您的需求..."
            rows={4}
          />
          <Button
            type="primary"
            onClick={() => sendMessage(inputMsg)}
            style={{ marginTop: 10, width: '100%' }}
          >
            发送
          </Button>
        </div>

        {/* 行程详情展示 */}
        {itinerary && (
          <Card title="行程详情" style={{ marginTop: 20 }}>
            <Steps direction="vertical">
              <Steps.Step 
                title="目的地" 
                description={itinerary.destination || '待确认'} 
              />
              <Steps.Step
                title="出发地"
                description={itinerary.departure || '待确认'}
              />
              <Steps.Step
                title="时间段"
                description={
                  itinerary.start_date && itinerary.end_date 
                    ? `${itinerary.start_date} 至 ${itinerary.end_date}`
                    : '待确认'
                }
              />
            </Steps>
          </Card>
        )}
      </Card>
    </div>
  );
}