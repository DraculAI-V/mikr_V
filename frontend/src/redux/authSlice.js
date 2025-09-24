import { createSlice } from "@reduxjs/toolkit";
import { persistReducer } from "redux-persist";
import storage from "redux-persist/lib/storage"; // Uses localStorage for persistence

const persistConfig = {
  key: "auth",
  storage,
  whitelist: [
    "token",
    "email",
    "refreshToken",
    "userid",
    "password",
    "isSuperUser",
    "name",
    "designation",
  ], // Persist token & email
};

const authSlice = createSlice({
  name: "auth",
  initialState: {
    token: null,
    refreshToken: null,
    userid: "",
    email: "",
    password: "",
    isSuperUser: null,
    rememberMe: false,
    error: "",
    name: "",
    designation: "",
    logoutReason: null, // ✅ Add this line
  },

  reducers: {
    loginSuccess: (state, action) => {
      state.token = action.payload.token;
      state.refreshToken = action.payload.refreshToken;
      state.userid = action.payload.userid;
      // state.email = action.payload.remember ? action.payload.email : "";
      state.email = action.payload.email;
      state.name = action.payload.name;
      state.designation = action.payload.designation;
      state.password = action.payload.remember ? action.payload.password : "";
      state.isSuperUser = action.payload.isSuperUser
        ? action.payload.isSuperUser
        : null;
      state.rememberMe = action.payload.remember;
      state.error = "";
    },

    loginFailure: (state, action) => {
      state.error = action.payload;
    },

    updateCredentials: (state, action) => {
      state.email = action.payload.email;
      state.password = action.payload.password;
      state.rememberMe = action.payload.rememberMe;
    },

    logout: (state,action) => {
      state.token = null;
      state.refreshToken = null;
      state.userid = "";
      state.email = "";
      state.password = "";
      state.isSuperUser = null;
      state.rememberMe = false;
      state.error = "";
      state.designation = null;
      // ✅ Add this line to store the logout reason (e.g., "expired", "manual", etc.)
      state.logoutReason = action.payload || null;
    },
  },
});

export const { loginSuccess, loginFailure, updateCredentials, logout } =
  authSlice.actions;
export default persistReducer(persistConfig, authSlice.reducer);
