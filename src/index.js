import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";  // ✅ 确保正确导入 App 组件
import "./index.css"; // ✅ 确保样式加载

const root = ReactDOM.createRoot(document.getElementById("root"));
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);