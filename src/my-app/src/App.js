import React from 'react'; // 必须添加
import { BrowserRouter, Switch, Route } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext.js';
import LoginPage from './pages/LoginPage.js';
import RegisterPage from './pages/RegisterPage.js';
import TravelAssistant from './pages/TravelAssistant.js';
import PrivateRoute from "./components/PrivateRoute.js";

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Switch>
          {/* v5 使用 component 属性 */}
          <Route exact path="/" component={LoginPage} />
          <Route path="/login" component={LoginPage} />
          <Route path="/register" component={RegisterPage} />
          
          {/* PrivateRoute 需要特殊处理 */}
          <PrivateRoute path="/assistant" component={TravelAssistant} />
        </Switch>
      </BrowserRouter>
    </AuthProvider>
  );
}
export default App; // 确保导出