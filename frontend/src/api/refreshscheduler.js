// refreshScheduler.js
import axios from "axios";
import { store } from "../redux/store";
import { loginSuccess, logout } from "../redux/authSlice";
import { REFRESH} from "../constants/APIUrl";

let refreshTimer = null;
let logoutTimer = null;

export const startRefreshScheduler = (accessTokenTime, refreshTokenTime) => {
  const refreshDelay = (accessTokenTime - 30) * 1000; // Refresh 30s before expiry
  const logoutDelay = refreshTokenTime * 1000;         // Logout when refresh token expires
console.log("acesstoken and refreshtoken times on refreshschedulaer page.................",accessTokenTime)


  clearTimeout(refreshTimer);
  clearTimeout(logoutTimer);

  refreshTimer = setTimeout(async () => {
    try {
      // const auth=useSelector((state) => state.auth.);
      const refreshToken = store.getState().auth.refreshToken;
      console.log("refreshtoken...........................", refreshToken);
      const res = await axios.post(REFRESH, {
        refresh_token: refreshToken,
      });

      const { access_token, refresh_token, access_token_time, refresh_token_time } = res.data;

      store.dispatch(loginSuccess({
        ...store.getState().auth,
        token: access_token,
        refreshToken: refresh_token,
      }));

      // Restart scheduler with updated times
      startRefreshScheduler(access_token_time, refresh_token_time);

    } catch (err) {
      console.error("🔴 Refresh token failed in scheduler:", err);
      store.dispatch(logout());
      window.location.href = "/dashboard";
    }
  }, refreshDelay);

  // Set logout when refresh token is expired
  logoutTimer = setTimeout(() => {
    console.warn("🔒 Refresh token expired. Logging out.");
    store.dispatch(logout());
    window.location.href = "/dashboard";
  }, logoutDelay);
};
