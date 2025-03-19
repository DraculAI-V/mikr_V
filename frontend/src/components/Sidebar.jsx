import React , {useState} from "react";
import { Box, List, ListItem, ListItemIcon, ListItemText, Button, Typography , CircularProgress } from "@mui/material";
import HomeIcon from "@mui/icons-material/Home";
import SearchIcon from "@mui/icons-material/Search";
import BookmarkBorderIcon from "@mui/icons-material/BookmarkBorder";
import EditIcon from "@mui/icons-material/Edit";
import { useDispatch, useSelector } from "react-redux";
import { setSelectedItem } from "../redux/sidebarSlice";
import expandIcon from "../assets/images/arrow.png";
import collapseIcon from "../assets/images/arrowsvg.svg";
import { logout } from "../redux/authSlice";
import bel from "../assets/images/bel.png"
import BookmarksIcon from '@mui/icons-material/Bookmarks';
import { useNavigate } from "react-router-dom";
import { useQuery } from "react-query";
import axios from "axios";

const Sidebar = ({ isOpen, toggleSidebar }) => {
    const dispatch = useDispatch();
    const [count , setCount] = useState(5000)
    const navigate = useNavigate();
    const selectedItem = useSelector((state) => state.sidebar.selectedItem);

    const handleItemClick = (item) => {
        dispatch(setSelectedItem(item));
    };

    const questions = {
        today: [
            "Indian stock market forecast",
            "Maritime searched query",
            "Maritime searched query",
            "Maritime searched query",
            "Maritime searched query",
            "Maritime searched query",
            "Maritime searched query",
            "Maritime searched query",
            "Maritime searched query",
            "Maritime searched query",
            "Maritime searched query",
            "Maritime searched query",
            "Maritime searched query",
            "Maritime searched query",
            "Maritime searched query",
            
        
        ],
        previous30Days: [
            "Maritime searched query",
            "Maritime searched query",
            "Maritime searched query",
        ],
    };


    const handleLogout = () => {
        dispatch(logout());
        navigate("/");
    };

    return (
        <Box
            sx={{
                width: isOpen ? 250 : 80,
                transition: "width 0.3s",
                bgcolor: "#F4FDFF",
                color: "white",
                height: "100vh",
                display: "flex",
                flexDirection: "column",
                overflow: "hidden",
                padding: 1,
            }}
        >
            {/* Header - Logo and Collapse Button */}
            <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-between", px: 2, pb: 2 }}>
                {isOpen && (
                    <Typography
                        variant="h6"
                        sx={{
                            background: "linear-gradient(90deg, #0AA993, #005F73)",
                            WebkitBackgroundClip: "text",
                            WebkitTextFillColor: "transparent",
                            fontWeight: "bold",
                        }}
                    >
                        MIK REPOSITORY
                    </Typography>
                )}
                <Box
                    sx={{
                        display: { xs: "none", sm: "none", md: "block" }, // Hide on small screens, show on md+
                    }}
                >
                    <img
                        src={isOpen ? expandIcon : collapseIcon}
                        alt="Toggle Sidebar"
                        style={{ width: 24, height: 24, cursor: "pointer"
                            ,transition: "transform 0.4s cubic-bezier(0.4, 0, 0.2, 1)", 
                            transform: isOpen ? "rotate(0deg)" : "rotate(180deg)",
                         }}
                        
                        onClick={toggleSidebar}
                    />
                </Box>

            </Box>

            {/* "New Thread" Button */}
            {/* <Button
                variant="contained"
                startIcon={<EditIcon />}
                sx={{
                    bgcolor: "#00757C",
                    color: "white",
                    width: "100%",
                    textTransform: "none",
                    fontSize: "1rem",
                    mb: 2,
                    borderRadius: "8px",
                    "&:hover": { bgcolor: "#005F73" },
                }}
            >
                {isOpen && "New thread"}
            </Button> */}

            {/* Sidebar Menu */}
            <List sx={{ flexGrow: 1 }}>
                {[
                    { text: "Home", icon: <HomeIcon />, id: "home" },
                    { text: "Bookmarks", icon: <BookmarksIcon />, id: "bookmarks" },
                ].map(({ text, icon, id, disabled }) => (
                    <ListItem
                        button
                        key={id}
                        onClick={() => !disabled && handleItemClick(id)}
                        disabled={disabled}
                        sx={{
                            display: "flex",
                            alignItems: "center",
                            color: disabled ? "#666" : "rgba(31, 31, 31, 0.50)",
                            opacity: disabled ? 0.4 : 1,
                            cursor: disabled ? "default" : "pointer",
                            bgcolor: selectedItem === id ? "#005F73" : "transparent",
                            borderRadius: "8px",
                            "&:hover": disabled ? {} : { bgcolor: "#003F4C", color: "white" },
                            mb: 1,
                        }}
                    >
                        <ListItemIcon sx={{ color: selectedItem === id ? "white"   :"black"}}>{icon}</ListItemIcon>
                        {isOpen && <ListItemText primary={text} sx={{ fontWeight: selectedItem === id ? "bold" : "normal", color: selectedItem === id ? "white" : "normal" }} />}
                    </ListItem>
                ))}
            </List>

            {/* 🔹 Scrollable Recent Searches */}
            <Box sx={{ flexGrow: 1, overflowY: "auto", px: 2, mt: 2 }}>
                <Typography variant="subtitle1" sx={{ fontWeight: "bold", color: "#000" }}>
                    Today
                </Typography>
                {questions.today.map((question, index) => (
                    <Typography key={index} variant="body2" sx={{ color: "#333", mt: 0.5, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
                        {question}
                    </Typography>
                ))}

                <Typography variant="subtitle1" sx={{ fontWeight: "bold", color: "#000", mt: 2 }}>
                    Previous 30 days
                </Typography>
                {questions.previous30Days.map((question, index) => (
                    <Typography key={index} variant="body2" sx={{ color: "#333", mt: 0.5, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
                        {question}
                    </Typography>
                ))}
            </Box>


            {/* Footer - Login & Sign Up */}
            <Box sx={{ display: "flex", flexDirection: "column", gap: 1, p: 2, mb: 5 }}>
                <Button
                    onClick={handleLogout}
                    variant="outline"
                    sx={{
                        border: "2px solid #00757C",
                        color: "#00757C",
                        fontWeight: 'bold',
                        width: "100%",
                        textTransform: "none",
                        "&:hover": { bgcolor: "#005F73", color: 'white' },
                    }}
                >
                    Log Out
                </Button>
                <Box sx={{
                    display: 'flex', justifyContent: 'center', border: "2px solid white", p: 2, borderRadius: '1em', backgroundColor: 'white'
                }}>
                    <Typography variant="body1">
                        {count}+ Visitors
                    </Typography>
                </Box>
                <Box sx={{
                    display: 'flex', justifyContent: 'center'
                }}>
                    <img src={bel} />
                </Box>
                {/* <Button
                    variant="outlined"
                    sx={{
                        color: "#00A69C",
                        borderColor: "#00A69C",
                        width: "100%",
                        textTransform: "none",
                        "&:hover": { borderColor: "#00757C", color: "#00757C" },
                    }}
                >
                    Sign up
                </Button> */}
            </Box>
        </Box>
    );
};

export default Sidebar;
