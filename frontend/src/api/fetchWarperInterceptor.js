import { REFRESH } from "../constants/APIUrl";
import { store } from "../redux/store";
import { loginSuccess, logout } from "../redux/authSlice";

let isRefreshing = false;
let failedQueue = [];

const processQueue = (error, token = null) => {
  failedQueue.forEach((promise) => {
    if (error) {
      promise.reject(error);
    } else {
      promise.resolve(token);
    }
  });
  failedQueue = [];
};

export const fetchWithAuth = async (url, options = {}, retry = false) => {
  const token = store.getState().auth.token;
  const refreshToken = store.getState().auth.refreshToken;

  const headers = {
    Authorization: token ? `Bearer ${token}` : "",
    "Content-Type": "application/json",
    ...options.headers,
  };

  try {
    const response = await fetch(url, {
      ...options,
      headers,
      //   credentials: "include", // for HttpOnly cookie handling
    });

    if (
      (response.status === 401 || response.status === 403) &&
      !retry &&
      refreshToken
    ) {
      // Token expired: refresh it
      if (!isRefreshing) {
        isRefreshing = true;

        try {
          const refreshResponse = await fetch(REFRESH, {
            method: "POST",
            // credentials: "include", // optional, if using cookies
            headers: {
              "Content-Type": "application/json",
            },
            body: JSON.stringify({
              refresh_token: refreshToken,
            }),
          });
          if (!refreshResponse.ok) throw new Error("Refresh failed");

          const data = await refreshResponse.json();

          store.dispatch(
            loginSuccess({
              ...store.getState().auth,
              token: data.access_token,
              // refreshToken: newRefreshToken,
            })
          );

          processQueue(null, data.access_token);
          isRefreshing = false;
          
          options.headers = {
            ...options.headers,
            Authorization: `Bearer ${data.access_token}`,
          };

          // Retry original request with new token
          return fetchWithAuth(url, options, true);
        } catch (err) {
          processQueue(err, null);
          isRefreshing = false;
          // Handle logout or redirection
          window.location.href = "/session-expired";
          throw err;
        } finally {
          isRefreshing = false;
          failedQueue = [];
        }
      }

      // If already refreshing, queue the request (after first request i.e 2,3 request)

      return new Promise((resolve, reject) => {
        failedQueue.push({
          resolve: (token) => {
            options.headers.Authorization = `Bearer ${token}`;
            resolve(fetchWithAuth(url, options, true));
          },
          reject: (err) => {
            reject(err);
          },
        });
      });
    }

    return response;
  } catch (error) {
    console.error("fetchWithAuth error:", error);
    throw error;
  }
};
