import { createSlice } from "@reduxjs/toolkit";

const initialState = {
    chatHistory: [],
    loading: false,
    error: null, 
};

const chatSlice = createSlice({
    name: "chat",
    initialState,
    reducers: {
        addMessage: (state, action) => {
            state.chatHistory.push({
                ...action.payload,
                status: "streaming", // ✅ Initially set as "streaming"
            });
        },
        setLoading: (state, action) => {
            state.loading = action.payload;
        },
        updateLastMessage: (state, action) => {
            if (state.chatHistory.length > 0) {
                state.chatHistory[state.chatHistory.length - 1].response += action.payload;
            }
        },
        updateSources: (state, action) => {
            if (state.chatHistory.length > 0) {
                state.chatHistory[state.chatHistory.length - 1].sources = action.payload;
            }
        },
        setError: (state, action) => {
            state.error = action.payload;
        },
        clearError: (state) => {
            state.error = null;
        },
        updateMessageStatus: (state, action) => {
            if (state.chatHistory.length > 0) {
                state.chatHistory[state.chatHistory.length - 1].status = action.payload;  // ✅ Change status to "completed"
            }
        }
    },
});

export const { addMessage, setLoading, updateLastMessage, updateSources, setError, clearError, updateMessageStatus } = chatSlice.actions;
export default chatSlice.reducer;
