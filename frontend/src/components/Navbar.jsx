import React from "react";
import { Box, Typography } from "@mui/material";

const Navbar = () => {
    return (
        <>
            {/* Navbar Container */}
            <Box
                sx={{
                    position: "absolute",
                    top: 0,
                    left: 0,
                    right: 0,
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                    p: 0.5,
                    bgcolor: "background.default",
                }}
            >
                {/* Centered Title */}
                <Typography variant="h6" sx={{ flexGrow: 1, textAlign: "center"}}>
                    Maritime Interactive Knowledge Repository
                </Typography>
                {/* <Typography variant="h6" sx={{ flexGrow: 1, textAlign: "center", fontWeight: "bold" }}>
                    MIK
                </Typography>
                 */}
                {/* User Info at the Right End */}
                <Box sx={{ display: "flex", alignItems: "center", gap: 2 }}>
                    {/* Circular Avatar Box */}
                    <Box
                        sx={{
                            bgcolor: "background.paper",
                            borderColor: "text.primary",
                            border: 1,
                            width: "3rem",
                            height: "3rem",
                            borderRadius: "50%",
                        }}
                    />
                    {/* Name & Designation */}
                    <Box>
                        <Typography variant="h6">Name</Typography>
                        <Typography variant="body2" sx={{ color: '#7A7A7A' }}>
                            Designation
                        </Typography>
                    </Box>
                </Box>
            </Box>

            {/* Horizontal Line */}
            <Box
                sx={{
                    width: "100%",
                    height: "2px",
                    backgroundColor: "#CACACA",
                    mt: 4, // Adjust margin to place it below the header
                    mb: 4,
                    display: { xs: "none", sm: "none", md: "block" }
                }}
            />
        </>
    );
};

export default Navbar;