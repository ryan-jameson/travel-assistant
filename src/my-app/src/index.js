var _interopRequireDefault = require("@babel/runtime-corejs3/helpers/interopRequireDefault");
var _react = _interopRequireDefault(require("react"));
var _client = _interopRequireDefault(require("react-dom/client"));
var _App = _interopRequireDefault(require("./App.js"));
// src/index.js

const root = _client.default.createRoot(document.getElementById('root'));

// 添加错误边界
class ErrorBoundary extends _react.default.Component {
  state = {
    hasError: false
  };
  static getDerivedStateFromError() {
    return {
      hasError: true
    };
  }
  componentDidCatch(error) {
    console.error('渲染错误:', error);
  }
  render() {
    return this.state.hasError ? /*#__PURE__*/_react.default.createElement("div", null, "\u52A0\u8F7D\u5931\u8D25\uFF0C\u8BF7\u5237\u65B0\u9875\u9762") : this.props.children;
  }
}
root.render(/*#__PURE__*/_react.default.createElement(_react.default.StrictMode, null, /*#__PURE__*/_react.default.createElement(ErrorBoundary, null, /*#__PURE__*/_react.default.createElement(_App.default, null))));
