import { createSlice } from "@reduxjs/toolkit";

import { persistReducer } from "redux-persist";
import storage from "redux-persist/lib/storage"; // uses localStorage

const persistConfig = {
    key: "chat",
    storage,
    whitelist: ["chatHistory", "showChat"], //  only persist chatHistory
};


const initialState = {
    chatHistory: [],
    loading: false,
    externalLoading: false,
    error: null,
    selectedModule: '',
    imageGenerating: false,
    showChat: false, //  Add this
    selectedWeb: false,
    isResponding: false,// for stop and start flag 
    isStreaming: false,// based on the flag newchat and sidbarquestion will disable
    selectedFocusCode: 'all',
    selectedContext: '',


};

const chatSlice = createSlice({
    name: "chat",
    initialState,
    reducers: {
        addMessage: (state, action) => {
            console.log("Adding message:", action.payload);

            state.chatHistory.push({
                ...action.payload,
                response: [], // Initialize response as an empty array
                image: "",
                status: "streaming", //  Initially set as "streaming"
            });
        },


        addMsgExternalSource: (state, action) => {
            state.chatHistory.push({
                ...action.payload,
                status: "streaming", //  Initially set as "streaming"
            });
        },

        setImageGenerating: (state, action) => {
            const lastMsg = state.chatHistory[state.chatHistory.length - 1];
            if (lastMsg) {
                lastMsg.imageGenerating = action.payload;
            }
        },

        setLoading: (state, action) => {
            state.loading = action.payload;
        },                                      //  set for llm loading

        setExternalLoading: (state, action) => {
            state.externalLoading = action.payload;
        },                                      //  set for externalsource loading

        // updateLastMessage: (state, action) => {
        //     if (state.chatHistory.length > 0) {
        //         state.chatHistory[state.chatHistory.length - 1].response += action.payload;
        //     }
        // },

        // updateLastMessage: (state, action) => {
        //     console.log("Updating last message:", action.payload);

        //     const { type, content } = action.payload;
        //     if (state.chatHistory.length > 0) {
        //         const lastMsg = state.chatHistory[state.chatHistory.length - 1];

        //         if (!Array.isArray(lastMsg.response)) {
        //             lastMsg.response = [];
        //         }

        //         // If last part is text and incoming is also text, append
        //         if (type === "text") {
        //             const lastPart = lastMsg.response[lastMsg.response.length - 1];
        //             if (lastPart && lastPart.type === "text") {
        //                 lastPart.content += content;
        //             } else {
        //                 lastMsg.response.push({ type: "text", content });
        //             }
        //         } else if (type === "image") {
        //             lastMsg.response.push({ type: "image", content });
        //         }
        //     }
        // },
        updateLastMessage: (state, action) => {
            console.log("Updating last message:", action.payload);

            const { type, content } = action.payload;
            if (state.chatHistory.length > 0) {
                const lastMsg = state.chatHistory[state.chatHistory.length - 1];

                if (!Array.isArray(lastMsg.response)) {
                    lastMsg.response = [];
                }

                const parts = Array.isArray(action.payload) ? action.payload : [action.payload];

                parts.forEach(part => {
                    const { type, content } = part;

                    if (type === "text") {
                        const lastPart = lastMsg.response[lastMsg.response.length - 1];
                        if (lastPart && lastPart.type === "text") {
                            lastPart.content += content;
                        } else {
                            lastMsg.response.push({ type: "text", content });
                        }
                    } else if (type === "image") {
                        // 🔥 Remove placeholder shimmer (code block)
                        lastMsg.response = lastMsg.response.filter(p => p.type !== "code");
                        lastMsg.response.push({ type: "image", content });
                        lastMsg.imageGenerating = false
                    }
                    else if (type === "error") {
                        // 🔥 Remove placeholder shimmer (code block)
                        lastMsg.response = lastMsg.response.filter(p => p.type !== "code");
                        lastMsg.response.push({ type: "error", content });
                        lastMsg.imageGenerating = false
                    }

                    else if (type === "code") {
                        // Only add placeholder if image isn't already added
                        // const hasImage = lastMsg.response.some(p => p.type === "image");
                        // if (!hasImage) {
                        const hasShimmer = lastMsg.response.some(p => p.type === "code");
                        if (!hasShimmer) {
                            lastMsg.response.push({ type: "code", content });
                            lastMsg.imageGenerating = true
                        }
                    }
                });

                if (lastMsg.response.length > 0 && lastMsg.status !== "completed") {
                    lastMsg.status = "completed"; // Optional: control externally if needed
                }
            }

        },


        // updateLastMessage: (state, action) => {
        //     console.log("Updating last message:", action.payload);

        //     // Here we expect the response to be an array of parts (text or image)
        //     const responseParts = action.payload;

        //     if (state.chatHistory.length > 0) {
        //         const lastMsg = state.chatHistory[state.chatHistory.length - 1];

        //         // Ensure lastMsg.response is initialized as an array
        //         if (!Array.isArray(lastMsg.response)) {
        //             lastMsg.response = [];
        //         }

        //         // If this is a streaming update (i.e., responseParts is an array), append each part.
        //         responseParts.forEach(part => {
        //             const { type, content } = part;
        //             if (type === "text") {
        //                 const lastPart = lastMsg.response[lastMsg.response.length - 1];
        //                 if (lastPart && lastPart.type === "text") {
        //                     // Concatenate text if it’s part of a streaming response
        //                     lastPart.content += content;
        //                 } else {
        //                     lastMsg.response.push({ type: "text", content });
        //                 }
        //             } else if (type === "image") {
        //                 lastMsg.response.push({ type: "image", content });
        //             }
        //         });

        //         // If it's a complete answer (non-streaming), mark the message as "completed"
        //         if (lastMsg.response.length > 0 && lastMsg.status !== "completed") {
        //             lastMsg.status = "completed";
        //         }
        //     }
        // },

        updateSources: (state, action) => {
            if (state.chatHistory.length > 0) {
                state.chatHistory[state.chatHistory.length - 1].sources = action.payload;
            }
        },
        updateExternalSources: (state, action) => {
            if (state.chatHistory.length > 0) {
                state.chatHistory[state.chatHistory.length - 1].externalsources = action.payload;
            }
        },
        setError: (state, action) => {
            state.error = action.payload;
        },
        clearError: (state) => {
            state.error = null;
        },
        setShowChat: (state, action) => {
            state.showChat = action.payload;
        },
        clearChatHistory: (state) => {
            state.chatHistory = [];
        },

        updateMessageStatus: (state, action) => {
            if (state.chatHistory.length > 0) {
                state.chatHistory[state.chatHistory.length - 1].status = action.payload;  // Change status to "completed"
            }
        },
        setSelectedModule: (state, action) => {
            state.selectedModule = action.payload;
        },
        setSelectedWeb: (state, action) => {
            state.selectedWeb = action.payload;
        },
        setIsResponding: (state, action) => {
            state.isResponding = action.payload;
        },
        setIsStreaming: (state, action) => {
            state.isStreaming = action.payload;
        },
        setSelectedFocusCode: (state, action) => {
            state.selectedFocusCode = action.payload;
        },
        setSelectedContext: (state, action) => {
            state.selectedContext = action.payload;
        },
         resetChatState: () => initialState, //  Cleaner way to reset
    },
    extraReducers: (builder) => {
        builder.addCase("LOGOUT_USER", () => initialState); //  Reset entire chat slice
    },
});

export const { addMessage, setShowChat, clearChatHistory, addMsgExternalSource, updateExternalSources, setLoading, setExternalLoading, updateLastMessage, updateSources, setError, clearError, updateMessageStatus, setSelectedModule,
    setSelectedWeb, setImageGenerating, setIsResponding, setIsStreaming, selectedFocusCode, selectedContext,setSelectedFocusCode,setSelectedContext, resetChatState} = chatSlice.actions;
// export default chatSlice.reducer;
export default persistReducer(persistConfig, chatSlice.reducer);