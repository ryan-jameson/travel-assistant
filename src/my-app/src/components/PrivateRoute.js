import React from 'react';
import { Route, Redirect, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const PrivateRoute = ({ component: Component, ...rest }) => {
  const { token } = useAuth(); // 使用 token 判断认证状态
  const location = useLocation();

  return (
    <Route
      {...rest}
      render={(props) =>
        token ? (
          <Component {...props} />
        ) : (
          <Redirect
            to={{
              pathname: '/login',
              state: { from: location } // 保留来源地址
            }}
          />
        )
      }
    />
  );
};

export default PrivateRoute;