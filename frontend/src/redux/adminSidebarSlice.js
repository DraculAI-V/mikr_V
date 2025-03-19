import { createSlice } from "@reduxjs/toolkit";

const initialState = {
    isCollapsed: false, // Tracks sidebar collapse state
    adminselectedItem: "UploadDocument", // Default selected page for admin
};

const adminSidebarSlice = createSlice({
    name: "adminSidebar",
    initialState,
    reducers: {
        admintoggleSidebar: (state) => {
            state.isCollapsed = !state.isCollapsed;
        },
        adminSetSelectedItem: (state, action) => {
            state.adminselectedItem = action.payload;
        },
    },
});

export const { admintoggleSidebar, adminSetSelectedItem } = adminSidebarSlice.actions;
export default adminSidebarSlice.reducer;
