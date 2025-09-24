import { configureStore } from "@reduxjs/toolkit";
import sidebarReducer from "./sidebarSlice";
import navbarReducer from "./navBarSlice";

import AdminSidebarReducer from "./adminSidebarSlice";
import authReducer from "./authSlice"; // Import auth slice
import { persistStore } from "redux-persist";
import registrationReducer from "./registrationSlice";
import documentReducer from "./documentswitchslice";
import forgotPasswordReducer from "./forgotPasswordSlice"
import chatReducer from "./chatSlice";
import documentRepo from "./documentRepositorySlice"

const store = configureStore({
  reducer: {
    navbar:navbarReducer,
    sidebar: sidebarReducer,
    auth: authReducer, 
    adminSidebar : AdminSidebarReducer,
    registration: registrationReducer,
    document: documentReducer,
    forgotPassword: forgotPasswordReducer,
    chat: chatReducer,
    documentRepo:documentRepo

  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: false, // Required for redux-persist
    }),
});

const persistor = persistStore(store);

export { store, persistor };
