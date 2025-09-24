import axios from "axios";
import {
  addSidebarQuestionToDB,
  addSidebarQuestionUI,
  clearSidebarQuestions,
  setSessionId,
  setSessionActive,
} from "../redux/sidebarSlice";
import {
  SIDEBAR_LIST,
  SESSION_START,
  NUM_VISITED,
  DELETE_CHAT,
} from "../constants/APIUrl";
import api from "../api/clienthttp";


// using redux thunk

// export const fetchSidebarQuestions = (token) => async (dispatch, getState) => {

//     const module = getState().chat.selectedModule;
//     try {

//         const response = await axios.get(SIDEBAR_LIST, {
//             // Get selected module from Redux store

//             headers: {
//                 Authorization: `Bearer ${token}`, // 🔐 Add token here
//             },

//         });

//         const { today, yesterday, last_7_days } = response.data.questions;
//         console.log(response.data.questions);

//         // Optional: clear old questions first
//         dispatch(clearSidebarQuestions());

//         // Dispatch each question with the appropriate category
//         today.forEach((q) => {
//             // UI: Add question to sidebar UI list
//             dispatch(addSidebarQuestionUI(q));
//             // DB: Add question under the 'Today' category

//             // dispatch(addSidebarQuestionToDB({ category: "Today", question: q }));
//             dispatch(addSidebarQuestionToDB({ category: "Today", session_id: q.session_id, question: q.question }));

//         });
//         yesterday.forEach((q) => {
//             // dispatch(addSidebarQuestionToDB({ category: "Yesterday", question: q }));
//             dispatch(addSidebarQuestionToDB({ category: "Yesterday", session_id: q.session_id, question: q.question }));

//         });
//         last_7_days.forEach((q) => {
//             // dispatch(addSidebarQuestionToDB({ category: "Previous 7 Days", question: q }));
//             dispatch(addSidebarQuestionToDB({ category: "Previous 7 Days", session_id: q.session_id, question: q.question }));

//         });
//     } catch (error) {
//         console.error("Failed to fetch sidebar questions:", error);
//     }

// };

//using react-query---------
export const fetchSidebarQuestionsAPI = async (token) => {
  console.log(" Fetching sidebar questions from API...");

  // const response = await axios.get(SIDEBAR_LIST, {
  const response = await api.GET(SIDEBAR_LIST, 
//     {
//     headers: { Authorization: `Bearer ${token}` },
//   }
);

  const { today, yesterday, last_7_days } = response.data.questions;

  return {
    today: today.map((q) => ({
      category: "Today",
      question: q.question,
      session_id: q.session_id,
    })),
    yesterday: yesterday.map((q) => ({
      category: "Yesterday",
      question: q.question,
      session_id: q.session_id,
    })),
    last7Days: last_7_days.map((q) => ({
      category: "Previous 7 Days",
      question: q.question,
      session_id: q.session_id,
    })),
  };
};

export const startNewChatSession = (token) => async (dispatch) => {
  try {
    // const response = await axios.post(
        const response = await api.POST(
      SESSION_START,
      // "http://192.168.1.40:8200/api/question/start_session", // Your new endpoint
      {},
      {
        // headers: {
        //   Authorization: `Bearer ${token}`, //  Include auth token
        // },
      }
    );
    const sessionId = response.data.session_id;
    console.log(response.data.session_id);

    // Dispatch actions to update session state
    dispatch(setSessionId(sessionId)); // Store session ID in Redux state
    dispatch(setSessionActive(true)); // Mark the session as active

    console.log("New chat session started:", response.data);
    return response.data; // Optional: return session ID or response data
  } catch (error) {
    console.error("Failed to start new chat session:", error);
    throw error;
  }
};

export const visitorsCount = async () => {
//   console.log("API CALL: Fetching visitor count...");

  try {
    // const response = await axios.get(
        const response = await api.GET(
      NUM_VISITED
      // "http://192.168.1.50:8500/api/auth/num_visited", // ✅ Your new endpoint
    );
    console.log(response.data);
    return response.data; // { status, count, message }
  } catch (error) {
    console.error(" Error fetching visitor count:", error.message);

    return { total_visited: 0, message: "Error" }; // fallback
  }
};

// export const deleteChatSession = async (sessionId, token) => {
//   //   const response = await fetch(`http://192.168.1.41:8200/api/question/delete_chat`, {
//   const response = await fetch(DELETE_CHAT, {
//     method: "POST",
//     headers: {
//       "Content-Type": "application/json",
//       Authorization: `Bearer ${token}`,
//     },
//     body: JSON.stringify({ session_id: sessionId }),
//   });

//   if (!response.ok) {
//     throw new Error("Failed to delete chat session");
//   }

//   return response.json(); // or return response.status if no response body
// };


export const deleteChatSession = async (sessionId, token) => {
  try {
    // const response = await axios.post(
    const response = await api.POST(
      DELETE_CHAT,
      { session_id: sessionId },
      {
        // headers: {
        //   "Content-Type": "application/json",
        //   Authorization: `Bearer ${token}`,
        // },
      }
    );
    return response.data;
  } catch (error) {
    throw new Error("Failed to delete chat session");
  }
};