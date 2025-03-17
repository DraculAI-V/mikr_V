import React, { useState } from "react";
import { useSelector } from "react-redux";
import { Box, IconButton, Drawer } from "@mui/material";
import MenuIcon from "@mui/icons-material/Menu";
import Sidebar from "../components/Sidebar";
import HomePage from "./HomePage";
import SearchResults from "./SearchResults";
import DocumentList from "./DocumentList";
import cmec from "../assets/images/cmec.png"

const Dashboard = () => {
    const selectedItem = useSelector((state) => state.sidebar.selectedItem);
    const [mobileOpen, setMobileOpen] = useState(false);
    const [sidebarOpen, setSidebarOpen] = useState(true); // Controls sidebar collapse

    const toggleMobileSidebar = () => {
        setMobileOpen(!mobileOpen);
    };

    const toggleSidebar = () => {
        setSidebarOpen(!sidebarOpen);
    };

    const renderContent = () => {
        switch (selectedItem) {
            case "search":
                return <SearchResults />;
            case "documents":
                return <DocumentList />;
            case "home":
            default:
                return <HomePage />;
        }
    };

    return (
        <Box
            sx={{
                display: "flex",
                height: "100vh", // Full viewport height
                bgcolor: "#F4FDFF", // Background color
                overflow: "hidden", // Prevent overall page scroll
                padding: "1vw", // Padding effect on all sides
                boxSizing: "border-box", // Ensures padding doesn't cause overflow
            }}
        >
            {/* Mobile Menu Button */}
            <IconButton
                onClick={toggleMobileSidebar}
                sx={{ display: { xs: "block", md: "none" }, position: "absolute", top: 16, left: 16, zIndex: 1300 }}
            >
                <MenuIcon />
            </IconButton>

            {/* Mobile Drawer */}
            <Drawer
                variant="temporary"
                open={mobileOpen}
                onClose={toggleMobileSidebar}
                sx={{ display: { xs: "block", md: "none" } }}
            >
                <Sidebar isOpen={true} toggleSidebar={toggleSidebar} />
            </Drawer>

            {/* Desktop Sidebar */}
            <Box
                sx={{
                    display: { xs: "none", md: "block" },
                    width: sidebarOpen ? 300 : 80,
                    transition: "width 0.3s",
                    height: "100%", // Full height
                }}
            >
                <Sidebar isOpen={sidebarOpen} toggleSidebar={toggleSidebar} />
            </Box>

            {/* Main Content */}
            <Box
                sx={{
                    flexGrow: 1,
                    height: "100%",
                    width: "100%",
                    display: "flex",
                    flexDirection: "column",
                    bgcolor: "white",
                    boxShadow: "0px 4px 10px rgba(10, 147, 150, 0.1)",
                    overflow: "hidden", // Prevents unnecessary scrolling
                    position: "relative"
                }}
            >
                {/* Scrollable Inner Content */}
                <Box
                    sx={{
                        flexGrow: 1,
                        height: "100%",  // Ensures it fills the parent container without overflowing
                        maxHeight: "100%", // Prevents unnecessary vertical overflow
                        overflowY: "auto", // Enables scrolling only when necessary
                    }}
                >
                    {renderContent()}
                </Box>
                <Box
                    component="img"
                    src={cmec} // Replace with the actual image path or import
                    alt="CMEC Logo"
                    sx={{
                        position: "absolute",
                        bottom: 0,
                        right: 0,
                        height: "auto",
                        zIndex: 1, // Lower zIndex to prevent overlap with TextField
                    }}
                />

            </Box>
           
        </Box>
    );
};

export default Dashboard;
