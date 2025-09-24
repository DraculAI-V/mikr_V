import { createSlice } from "@reduxjs/toolkit";
import { persistReducer } from "redux-persist";
import storage from "redux-persist/lib/storage"; // uses localStorage

const initialState = {

    activeUsersCount: 0,

};
const navbarSlice = createSlice({
    name: "navbar",
    initialState,
    reducers: {

        setactiveUsersCount(state, action) {

            state.activeUsersCount = action.payload;
            console.log("👥 Visitor Count set in Redux:", action.payload);

        },
    },
});

export const {
    setactiveUsersCount,
} = navbarSlice.actions;
export default navbarSlice.reducer;