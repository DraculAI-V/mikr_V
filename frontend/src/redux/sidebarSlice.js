import { createSlice } from "@reduxjs/toolkit";
import { persistReducer } from "redux-persist";
import storage from "redux-persist/lib/storage"; // uses localStorage

const initialState = {
    isCollapsed: false, // Tracks sidebar collapse state
    selectedItem: "home", // Default selected page
    selectedQuestion: null,
    sidebarQuestionsUI: [], // ✅ List to store user 
    sidebarQuestions: {
        Today: [],
        Yesterday: [],
        "Previous 7 Days": [],
    },
    sessionId: null,  // New state for storing session ID
    isSessionActive: false,  // New state for managing session activity
    visitorCount: 0,

};


const persistConfig = {
    key: "sidebar",
    storage,
    whitelist: ["sessionId","visitorCount"], // ✅ only persist chatHistory
};

const sidebarSlice = createSlice({
    name: "sidebar",
    initialState,
    reducers: {
        toggleSidebar: (state) => {
            state.isCollapsed = !state.isCollapsed;
        },
        setSelectedItem: (state, action) => {
            state.selectedItem = action.payload;
        },

        setSelectedQuestion: (state, action) => {
            state.selectedQuestion = action.payload;
        },

        // ✅ Use this to set questions for each section
        setSidebarQuestionsByDate: (state, action) => {
            state.sidebarQuestions = action.payload;
        },

        // ✅ UI-only: Store question in UI list if not already present
        // addSidebarQuestionUI: (state, action) => {
        //     const questionUI = action.payload;
        //     if (!state.sidebarQuestionsUI.includes(questionUI)) {
        //         state.sidebarQuestionsUI.push(questionUI);
        //     }
        // },

        addSidebarQuestionUI: (state, action) => {
            const { question, session_id } = action.payload;

            const existingSession = state.sidebarQuestionsUI.find(
                (item) => item.session_id === session_id
            );

            if (existingSession) {                   //if session is exists it check for question 
                if (!existingSession.questions.includes(question)) {
                    existingSession.questions.push(question);
                }
            } else {
                state.sidebarQuestionsUI.push({
                    session_id,
                    questions: [question], // first question is stored
                });
            }
        },


        addSidebarQuestionToDB: (state, action) => {
            const { category, question, session_id } = action.payload;

            if (state.sidebarQuestions[category]) {
                const alreadyExists = state.sidebarQuestions[category].some(
                    (item) => item.question === question
                );

                if (!alreadyExists) {
                    state.sidebarQuestions[category].push({ question, session_id });
                }
            }
        },

        clearSidebarQuestions: (state) => {
            state.sidebarQuestionsUI = []; // ✅ Clear all if needed
            state.sidebarQuestions = {
                Today: [],
                Yesterday: [],
                "Previous 7 Days": [],
            };
        },

        // New actions for handling chat session
        setSessionId: (state, action) => {
            state.sessionId = action.payload; // Store session ID

            console.log("sidebarslice", sessionId)
        },
        setSessionActive: (state, action) => {
            state.isSessionActive = action.payload; // Set session status (active/inactive)
        },
        setVisitorCount(state, action) {

            state.visitorCount = action.payload;
                        console.log("👥 Visitor Count set in Redux:", action.payload);

        },
    },
});

export const { toggleSidebar, setSelectedItem, setSessionActive, setSessionId, sessionId,

    clearSidebarQuestions, // ✅ Optional clear function
    setSidebarQuestionsByDate, // ✅ Add this to set full payload from API
    addSidebarQuestionUI,        // ✅ For UI display
    addSidebarQuestionToDB,      // ✅ For DB/persistent list
    setSelectedQuestion,
    setVisitorCount,
} = sidebarSlice.actions;
// export default sidebarSlice.reducer;
export default persistReducer(persistConfig, sidebarSlice.reducer);
