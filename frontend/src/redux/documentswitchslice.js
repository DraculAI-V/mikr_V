import { createSlice } from "@reduxjs/toolkit";

const initialState = {
    selectedDocument: null, // Stores row data for editing
    documentMetadata: null, // Stores metadata fetched from API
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
            state.documentMetadata = null;
        },
        setDocumentMetadata: (state, action) => {
            state.documentMetadata = action.payload;
        },
    },
});

export const { setSelectedDocument, clearSelectedDocument, setDocumentMetadata } = documentSlice.actions;
export default documentSlice.reducer;
