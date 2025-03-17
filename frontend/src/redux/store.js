import { configureStore } from "@reduxjs/toolkit";
import sidebarReducer from "./sidebarSlice";
import AdminSidebarReducer from "./adminSidebarSlice";
import authReducer from "./authSlice"; // Import auth slice
import { persistStore } from "redux-persist";
import registrationReducer from "./registrationSlice";
import documentReducer from "./documentswitchslice";
import forgotPasswordReducer from "./forgotPasswordSlice"
import chatReducer from "./chatSlice";

const store = configureStore({
  reducer: {
    sidebar: sidebarReducer,
    auth: authReducer, // Add auth to store
    adminSidebar : AdminSidebarReducer,
    registration: registrationReducer,
    document: documentReducer,
    forgotPassword: forgotPasswordReducer,
    chat: chatReducer,

  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: false, // Required for redux-persist
    }),
});

const persistor = persistStore(store);

export { store, persistor };
