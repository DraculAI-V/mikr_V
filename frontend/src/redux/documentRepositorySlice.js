import { createSlice } from "@reduxjs/toolkit";

const initialState = {
    documents: [],
    selectedDocumentRepo: null,
};

const documentSlice = createSlice({
    name: "documents",
    initialState,
    reducers: {
        setDocumentsRepo: (state, action) => {
            state.documents = action.payload;
        },
        setSelectedDocumentRepo: (state, action) => {
            state.selectedDocumentRepo = action.payload;
        },
    },
});

export const { setDocumentsRepo, setSelectedDocumentRepo } = documentSlice.actions;
export default documentSlice.reducer;
