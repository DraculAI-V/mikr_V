import React, { useState } from "react";
import { Dialog, DialogTitle, DialogContent, Typography, IconButton } from "@mui/material";
import CloseIcon from "@mui/icons-material/Close";

const ResponseDialog = ({ open, onClose, message, type }) => {
    return (
        <Dialog 
            open={open} 
            onClose={onClose} 
            sx={{ "& .MuiPaper-root": { borderRadius: "12px", padding: 2, minWidth: 300 } }}
        >
            <DialogTitle 
                sx={{ 
                    display: "flex", 
                    alignItems: "center", 
                    justifyContent: "space-between",
                    color: type === "success" ? "green" : "red",
                    fontWeight: "bold"
                }}
            >
                {type === "success" ? "Success" : "Error"}
                <IconButton onClick={onClose} size="small">
                    <CloseIcon />
                </IconButton>
            </DialogTitle>
            
            <DialogContent>
                <Typography variant="body2" color="textSecondary">
                    {message}
                </Typography>
            </DialogContent>
        </Dialog>
    );
};

export default ResponseDialog;
