import React, { useState } from "react";
import {
  Box,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Button,
  Collapse,
  Typography,
} from "@mui/material";
import DashboardIcon from "@mui/icons-material/Dashboard";
import PeopleIcon from "@mui/icons-material/People";
import ExpandLessIcon from "@mui/icons-material/ExpandLess";
import ExpandMoreIcon from "@mui/icons-material/ExpandMore";
import UploadFileIcon from "@mui/icons-material/UploadFile";
import FolderIcon from "@mui/icons-material/Folder";
import RouteOutlinedIcon from "@mui/icons-material/RouteOutlined";
import ListAltIcon from "@mui/icons-material/ListAlt";
import PersonIcon from "@mui/icons-material/Person";
import { useDispatch, useSelector } from "react-redux";
import { adminSetSelectedItem } from "../../redux/adminSidebarSlice";
import { logout } from "../../redux/authSlice";
import { useNavigate } from "react-router-dom";
import bel from "../../assets/images/bel.png";
import expandIcon from "../../assets/images/arrow.png";
import collapseIcon from "../../assets/images/arrowsvg.svg";
import logo from "../../assets/images/Frame 115.svg";
import { logoutApi } from "../../apiServices/authentication";
import { persistor, store } from "../../redux/store";

const AdminSidebar = ({ isOpen, toggleSidebar }) => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const [count, setCount] = useState(5000);
  const selectedItem = useSelector(
    (state) => state.adminSidebar.adminselectedItem
  );
  const [userManagementOpen, setUserManagementOpen] = useState(false);

  const token = useSelector((state) => state.auth.token);

  const handleItemClick = (item) => {
    console.log(item);
    dispatch(adminSetSelectedItem(item));
  };

  const handleLogout = async () => {
    // dispatch(logout());
    // // navigate("/");
    // navigate("/dashboard");
    try {
      await dispatch(logoutApi(token, "manual"));
    } catch (error) {
      if (error.response?.status === 403) {
        console.warn("Already logged out or forbidden.");
      } else {
        console.error("Unexpected logout error:", error);
      }
      // Don't throw again — just move on
    }
    // dispatch(logout());
    // dispatch({ type: "LOGOUT_USER" });
    //  dispatch(resetChatState()); // 👈 resets chat slice state

    console.log("After logout:", store.getState());
  };

  return (
    <Box
      sx={{
        width: isOpen ? 250 : 80,
        transition: "width 0.3s",
        bgcolor: "#F4FDFF",
        height: "100vh",
        display: "flex",
        flexDirection: "column",
        overflow: "hidden",
        padding: 1,
      }}
    >
      {/* Header - Logo and Collapse Button */}
      <Box
        sx={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          px: 2,
          pb: 2,
        }}
      >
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
            {/* MIK REPOSITORY */}
            <img src={logo} alt="MIK Logo" />
          </Typography>
        )}
        <Box sx={{ display: { xs: "none", sm: "none", md: "block" } }}>
          <img
            src={isOpen ? expandIcon : collapseIcon}
            alt="Toggle Sidebar"
            style={{
              width: 24,
              height: 24,
              cursor: "pointer",
              transition: "transform 0.4s cubic-bezier(0.4, 0, 0.2, 1)",
              transform: isOpen ? "rotate(0deg)" : "rotate(180deg)",
            }}
            onClick={toggleSidebar}
          />
        </Box>
      </Box>

      {/* Sidebar Menu */}
      <List sx={{ flexGrow: 1 }}>
        {[
          { text: "Dashboard", icon: <DashboardIcon />, id: "dashboard" },
          {
            text: "Upload MIK Document",
            icon: <UploadFileIcon />,
            id: "UploadDocument",
          },
          {
            text: "Document Repository",
            icon: <FolderIcon />,
            id: "DocumentRepository",
          },
          {
            text: "Directory management",
            icon: <RouteOutlinedIcon />,
            id: "Directorymanagement",
          },
        ].map(({ text, icon, id }) => (
          <ListItem
            button
            key={id}
            onClick={() => handleItemClick(id)}
            sx={{
              display: "flex",
              alignItems: "center",
              color: "rgba(31, 31, 31, 0.50)",
              bgcolor: selectedItem === id ? "#005F73" : "transparent",
              borderRadius: "8px",
              "&:hover": { bgcolor: "#003F4C", color: "white" },
              mb: 1,
              cursor: "pointer",
            }}
          >
            <ListItemIcon sx={{ color: "inherit" }}>{icon}</ListItemIcon>
            {isOpen && (
              <ListItemText
                primary={text}
                sx={{
                  fontWeight: selectedItem === id ? "bold" : "normal",
                  color: selectedItem === id ? "white" : "normal",
                }}
              />
            )}
          </ListItem>
        ))}

        {/* User Management (Collapsible) */}
        <ListItem
          button
          onClick={() => setUserManagementOpen(!userManagementOpen)}
          sx={{
            color: userManagementOpen ? "#005F73" : "rgba(31, 31, 31, 0.50)",
            bgcolor: userManagementOpen ? "#E3F2FD" : "transparent",
            borderRadius: "8px",
            cursor: "pointer",
          }}
        >
          <ListItemIcon sx={{ color: "inherit" }}>
            <PeopleIcon />
          </ListItemIcon>
          {isOpen && (
            <ListItemText
              primary="User Management"
              sx={{
                color: userManagementOpen ? "#005F73" : "inherit",
                fontWeight: userManagementOpen ? "bold" : "normal",
              }}
            />
          )}
          {isOpen &&
            (userManagementOpen ? <ExpandLessIcon /> : <ExpandMoreIcon />)}
        </ListItem>

        <Collapse in={userManagementOpen} timeout="auto" unmountOnExit>
          <List component="div" disablePadding>
            <ListItem
              button
              sx={{
                pl: 4,
                bgcolor:
                  selectedItem === "UserAccessRequest"
                    ? "#005F73"
                    : "transparent",
                color:
                  selectedItem === "UserAccessRequest" ? "white" : "inherit",
                borderRadius: "8px",
                "&:hover": { bgcolor: "#003F4C", color: "white" },
                cursor: "pointer",
              }}
              onClick={() => handleItemClick("UserAccessRequest")}
            >
              <ListItemIcon
                sx={{
                  color:
                    selectedItem === "UserAccessRequest" ? "white" : "inherit",
                }}
              >
                <ListAltIcon />
              </ListItemIcon>
              {isOpen && <ListItemText primary="User Requests" />}
            </ListItem>

            <ListItem
              button
              sx={{
                pl: 4,
                bgcolor:
                  selectedItem === "ActiveUsers" ? "#005F73" : "transparent",
                color: selectedItem === "ActiveUsers" ? "white" : "inherit",
                borderRadius: "8px",
                "&:hover": { bgcolor: "#003F4C", color: "white" },
                cursor: "pointer",
              }}
              onClick={() => handleItemClick("ActiveUsers")}
            >
              <ListItemIcon
                sx={{
                  color: selectedItem === "ActiveUsers" ? "white" : "inherit",
                }}
              >
                <PersonIcon />
              </ListItemIcon>
              {isOpen && <ListItemText primary="Active Users" />}
            </ListItem>
          </List>
        </Collapse>
      </List>

      {/* Footer - Logout Button */}
      <Box
        sx={{ display: "flex", flexDirection: "column", gap: 1, p: 2, mb: 5 }}
      >
        <Button
          onClick={handleLogout}
          variant="outlined"
          sx={{
            border: "2px solid #00757C",
            color: "#00757C",
            fontWeight: "bold",
            width: "100%",
            textTransform: "none",
            "&:hover": { bgcolor: "#005F73", color: "white" },
          }}
        >
          Log Out
        </Button>
        <Box
          sx={{
            display: "flex",
            justifyContent: "center",
            border: "2px solid white",
            p: 2,
            borderRadius: "1em",
            backgroundColor: "white",
          }}
        >
          <Typography variant="body1">{count}+ Visitors</Typography>
        </Box>
        <Box
          sx={{
            display: "flex",
            justifyContent: "center",
          }}
        >
          <img src={bel} />
        </Box>
      </Box>
    </Box>
  );
};

export default AdminSidebar;
