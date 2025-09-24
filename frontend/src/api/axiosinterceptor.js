// src/api/setupInterceptors.js
import { httpClient } from "./clienthttp";
import { store } from "../redux/store";
import { loginSuccess, logout } from "../redux/authSlice";
import axios from "axios";
import { navigateTo } from "../utilis/navigateHelper";
import { REFRESH } from "../constants/APIUrl";
import { globalLogout } from "../redux/globalLogut";

let isRefreshing = false; // flag to prevent multiple refreshtoken calls idf several req fails
let failedQueue = []; //store pending requests while token is being refreshed
const processQueue = (error, token = null) => {
  failedQueue.forEach((prom) => {
    error ? prom.reject(error) : prom.resolve(token);
  });
  failedQueue = []; // freefrom memory
};
// const baseURL = process.env.REACT_APP_API_BASE_URL;

export const setupInterceptors = () => {
  //request inteceptors

  httpClient.interceptors.request.use((config) => {
    //runs before each request and attaches the token to request header globally
    const token = store.getState().auth.token;
    console.log("Attaching token to request:", token);

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  });

  //response interceptors

  // it handles the failedrespoes centrally and check the HTTP status of the error
  httpClient.interceptors.response.use(
    (response) => response,
    async (error) => {
      const originalRequest = error.config;
      const refreshToken = store.getState().auth.refreshToken;
      console.log("Error status:", error.response?.status);

      // 401 handler
      if (
        (error.response?.status === 401 || error.response?.status === 403) &&
        !originalRequest._retry
      ) {
        originalRequest._retry = true;

        if (!refreshToken) {
          store.dispatch(globalLogout("expired"));
          // store.dispatch(logout("expired"));
          // window.location.href = "/dashboard";
          // window.location.href = "/session-expired"; // ✅ Redirect here
          // navigateTo("/session-expired");
          return Promise.reject(error);
        }

        if (isRefreshing) {
          console.log("coming in to loop");
          return new Promise((resolve, reject) => {
            failedQueue.push({ resolve, reject });
          }).then((token) => {
            originalRequest.headers.Authorization = `Bearer ${token}`;
            // return axios(originalRequest);
            return httpClient(originalRequest);
          });
        }

        isRefreshing = true;

        try {
          const res = await axios.post(REFRESH, {
            refresh_token: refreshToken,
          });
          // const res = await axios.post(
          //   REFRESH,
          //   {}, // no refresh token in body, server reads from cookie
          //   { withCredentials: true }
          // );
          const newAccessToken = res.data.access_token;
          // const newRefreshToken = res.data.refresh_token;

          store.dispatch(
            loginSuccess({
              ...store.getState().auth,
              token: newAccessToken,
              // refreshToken: newRefreshToken,
            })
          );

          processQueue(null, newAccessToken);
          originalRequest.headers.Authorization = `Bearer ${newAccessToken}`;
          // return axios(originalRequest);
          return httpClient(originalRequest).catch((err) => {
            store.dispatch(globalLogout("expired"));
            // store.dispatch(logout("expired"));
            // window.location.href = "/dashboard";
            // window.location.href = "/session-expired"; // ✅ Redirect here
            // navigateTo("/session-expired");
            return Promise.reject(err);
          });
        } catch (err) {
          processQueue(err, null);
          store.dispatch(globalLogout("expired"));
          // store.dispatch(logout("expired"));
          // window.location.href = "/dashboard";
          // window.location.href = "/session-expired"; // ✅ Redirect here
          // navigateTo("/session-expired");
          return Promise.reject(err);
        } finally {
          isRefreshing = false;
        }
      }

      return Promise.reject(error);
    }
  );
};
