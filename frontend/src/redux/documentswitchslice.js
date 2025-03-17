import { createSlice } from "@reduxjs/toolkit";

const initialState = {
    selectedDocument: null, // Stores row data for editing
};

const documentSlice = createSlice({
    name: "document",
    initialState,
    reducers: {
        setSelectedDocument: (state, action) => {
            state.selectedDocument = action.payload;
        },
        clearSelectedDocument: (state) => {
            state.selectedDocument = null;
        },
    },
});

export const { setSelectedDocument, clearSelectedDocument } = documentSlice.actions;
export default documentSlice.reducer;
