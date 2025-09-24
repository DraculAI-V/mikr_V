import { logout } from "./authSlice";
import { resetChatState,} from "./chatSlice"; 
import {  setSessionId, setSelectedQuestion } from "./sidebarSlice"; 

import { persistor, store } from "./store";

// Unified logout handler for both manual & expired
export const globalLogout = (reason = "manual") => async (dispatch) => {
  //  Reset auth slice with reason
  dispatch(logout(reason));

  //  Reset chat slice
  dispatch(resetChatState());
  dispatch(setSessionId(null));
  dispatch(setSelectedQuestion(null));

  // Purge persisted storage
  await persistor.flush();
  await persistor.purge();

  console.log(`✅ Logged out due to: ${reason}`);
  console.log("After logout state:", store.getState());
};