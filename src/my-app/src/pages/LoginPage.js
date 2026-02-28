import React from 'react';
import { useState } from 'react';
import { useHistory, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext.js';
import { Form, Input, Button, Card, message } from 'antd';
import { UserOutlined, LockOutlined } from '@ant-design/icons';
// 新增CSS样式（可放在单独CSS文件或styled-components中）
const authContainerStyle = {
  minHeight: '100vh',        // 确保覆盖整个视口高度
  display: 'flex',
  justifyContent: 'center',  // 水平居中[6,8](@ref)
  alignItems: 'center',      // 垂直居中[6,8](@ref)
  background: 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)' // 渐变背景增强视觉效果
};

const cardStyle = {
  width: '90%',              // 响应式宽度
  maxWidth: 500,             // 最大宽度限制[4](@ref)
  padding: '24px 40px',      // 增加内边距
  boxShadow: '0 8px 32px rgba(0,0,0,0.1)', // 增强阴影效果
  borderRadius: 12           // 圆角调整
};
export default function LoginPage() {
  const { login } = useAuth();
  const [loading, setLoading] = useState(false);
  const history = useHistory();

  const onFinish = async (values) => {
    try {
      setLoading(true);
      await login(values.username, values.password);
      message.success('登录成功！');
      history.push('/assistant'); // ✅ v5 兼容
    } catch (error) {
      message.error('登录失败: ' + (error.response?.data?.detail || '网络错误'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-container" style={authContainerStyle}>
      <Card
        title="用户登录"
        style={cardStyle}
        extra={<Link to="/register">没有账号？立即注册</Link>}
      >
        <Form onFinish={onFinish}>
          {/* 用户名表单项（无需修改） */}
          <Form.Item
            name="username"
            rules={[
              { required: true, message: '请输入用户名' },
              { min: 4, message: '用户名至少4位' }
            ]}
          >
            <Input prefix={<UserOutlined />} placeholder="用户名" />
          </Form.Item>

          {/* 密码表单项（无需修改） */}
          <Form.Item
            name="password"
            rules={[
              { required: true, message: '请输入密码' },
              { min: 6, message: '密码至少6位' }
            ]}
          >
            <Input.Password prefix={<LockOutlined />} placeholder="密码" />
          </Form.Item>

          {/* 登录按钮 */}
          <Form.Item>
            <Button
              type="primary"
              htmlType="submit"
              loading={loading}
              block
            >
              登录
            </Button>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
}