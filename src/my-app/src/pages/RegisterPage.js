import React from 'react'; // 必须添加
import { useState } from 'react';
import { useHistory, Link } from 'react-router-dom';
import { Form, Input, Button, Card, message } from 'antd';
import { UserOutlined, LockOutlined } from '@ant-design/icons';
import axios from 'axios';
// 复用登录页样式配置（建议抽离为独立样式文件）
const authContainerStyle = {
  minHeight: '100vh',
  display: 'flex',
  justifyContent: 'center',
  alignItems: 'center',
  background: 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)'
};

const cardStyle = {
  width: '90%',
  maxWidth: 500,
  padding: '24px 40px',
  boxShadow: '0 8px 32px rgba(0,0,0,0.1)',
  borderRadius: 12
};

const titleStyle = {
  fontSize: 24,
  fontWeight: 600,
  color: '#1890ff'
};
export default function RegisterPage() {
  const [loading, setLoading] = useState(false);
  const history = useHistory(); // 使用 useHistory

  const onFinish = async values => {
    try {
      setLoading(true);

      // 调用后端注册API
      const API_BASE = process.env.REACT_APP_API_BASE || 'http://localhost:8000';
      await axios.post(`${API_BASE}/users/register`, {
        username: values.username,
        password: values.password
      });
      message.success('注册成功！即将跳转登录');
      setTimeout(() => history.push('/login'), 1500);
    } catch (error) {
      const errMsg = error.response?.data?.detail || '注册失败';
      message.error(errMsg);
    } finally {
      setLoading(false);
    }
  };
  return (
    <div style={authContainerStyle}>
      <Card
        title={<span style={titleStyle}>用户注册</span>}
        style={cardStyle}
        extra={<Link to="/login" style={{ color: '#666' }}>已有账号？立即登录</Link>}
      >
        <Form onFinish={onFinish}>
          {/* 用户名输入 */}
          <Form.Item
            name="username"
            rules={[
              { required: true, message: '请输入用户名' },
              { min: 4, message: '用户名至少4位' },
              { max: 20, message: '用户名最长20位' }
            ]}
          >
            <Input prefix={<UserOutlined />} placeholder="用户名" />
          </Form.Item>

          {/* 密码输入 */}
          <Form.Item
            name="password"
            rules={[
              { required: true, message: '请输入密码' },
              { min: 6, message: '密码至少6位' }
            ]}
          >
            <Input.Password prefix={<LockOutlined />} placeholder="密码" />
          </Form.Item>

          {/* 确认密码 */}
          <Form.Item
            name="confirm"
            dependencies={['password']}
            rules={[
              { required: true, message: '请确认密码' },
              ({ getFieldValue }) => ({
                validator(_, value) {
                  if (!value || getFieldValue('password') === value) {
                    return Promise.resolve();
                  }
                  return Promise.reject(new Error('两次输入密码不一致'));
                }
              })
            ]}
          >
            <Input.Password prefix={<LockOutlined />} placeholder="确认密码" />
          </Form.Item>

          {/* 注册按钮 */}
          <Form.Item>
            <Button
              type="primary"
              htmlType="submit"
              loading={loading}
              block
            >
              立即注册
            </Button>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
}