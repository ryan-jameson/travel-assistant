import React from 'react'; // 必须添加
import { createContext, useContext, useState } from 'react';
import axios from 'axios';
const AuthContext = /*#__PURE__*/createContext();
export function AuthProvider({
  children
}) {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('token'));
  const login = async (username, password) => {
        const API_BASE = process.env.REACT_APP_API_BASE || 'http://localhost:8000';
        const response = await axios.post(
    `${API_BASE}/users/login`,
    // 使用URL编码格式（若后端要求表单提交）
    `username=${encodeURIComponent(username)}&password=${encodeURIComponent(password)}`,
    {
        headers: {
        'Content-Type': 'application/x-www-form-urlencoded' // 根据后端要求切换
        }
    }
    );
    // ✅ 手动构建用户对象
    const userData = {
      username: username,
      loginTime: new Date().toISOString() // 示例字段
    };
    
    localStorage.setItem('token', response.data.access_token);
    localStorage.setItem('user', JSON.stringify(userData));
    setToken(response.data.access_token);
    setUser(userData);
  };
  const logout = () => {
    localStorage.removeItem('token');
    setToken(null);
    setUser(null);
  };
  return /*#__PURE__*/React.createElement(AuthContext.Provider, {
    value: {
      token,
      user,
      login,
      logout
    }
  }, children);
}
// 导出 useAuth Hook
export const useAuth = () => {
  return useContext(AuthContext);
};