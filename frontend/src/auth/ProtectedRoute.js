// import { Navigate, Outlet } from "react-router-dom";
// import { useSelector } from "react-redux";
// const ProtectedRoute = () => {
//     const token = useSelector((state) => state.auth.token);
//     // return token ? <Outlet /> : <Navigate to="/" replace />;
//     return token ? <Outlet /> : <Navigate to="/dashboard" replace />;

// };

// export default ProtectedRoute;

// src/providers/ProtectedRoute.jsx
import React from "react";
import { Navigate, Outlet } from "react-router-dom";
import { useSelector } from "react-redux";

const ProtectedRoute = () => {
  const token = useSelector((state) => state.auth.token);
  const logoutReason = useSelector((state) => state.auth.logoutReason);

  // const isAuthenticated = !!token;

  // return isAuthenticated ? <Outlet /> : <Navigate to="/dashboard" replace />;

  if (!token) {
    // If the session expired, redirect to session-expired page
    if (logoutReason === "expired") {
      return <Navigate to="/session-expired" replace />;
    }
    // Otherwise redirect to login (dashboard)
    return <Navigate to="/dashboard" replace />;
  }

  // If authenticated, render the protected route
  return <Outlet />;
  
};

export default ProtectedRoute;
