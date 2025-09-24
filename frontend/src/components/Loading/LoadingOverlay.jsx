import React from "react";
import { Backdrop, CircularProgress } from "@mui/material";

const LoadingOverlay = ({ loading }) => {
    return (
        <Backdrop open={loading} sx={{ color: "#fff", zIndex: 1300 }}>
            <CircularProgress color="inherit" />
        </Backdrop>
    );
};

export default LoadingOverlay;
