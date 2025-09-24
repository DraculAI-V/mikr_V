import React, { useState } from "react";
import { Container, Box, Typography, TextField, MenuItem, Button, Grid, Accordion, AccordionSummary, AccordionDetails } from "@mui/material";
import MoreVertIcon from '@mui/icons-material/MoreVert';
import ExpandMoreIcon from "@mui/icons-material/Add"; // "+" Icon
import AdminNavbar from "../../components/admin/adminNavbar";
import cloud from "../../assets/images/cloud-upload-outlined.png";
import add from "../../assets/images/formkit_add.png"
import eye from "../../assets/images/solar_eye-outline.png"
import docs from "../../assets/images/solar_documents-linear.png"
import { DataGrid } from "@mui/x-data-grid";
import { Chip, IconButton,Menu } from "@mui/material";
import CheckCircleIcon from "@mui/icons-material/CheckCircle";
import CancelIcon from "@mui/icons-material/Cancel";
import FilterListIcon from "@mui/icons-material/FilterList";
import AddIcon from "@mui/icons-material/Add";
import { DatePicker } from "@mui/x-date-pickers/DatePicker";
import { LocalizationProvider } from "@mui/x-date-pickers/LocalizationProvider";
import { AdapterDayjs } from "@mui/x-date-pickers/AdapterDayjs";
import SearchIcon from "@mui/icons-material/Search";
import adduser from "../../assets/images/add-user.png"
import add_r from "../../assets/images/accept_check_circle.png"
import reject from "../../assets/images/cancel-outline-rounded.png"
import hold from "../../assets/images/minus-outline.png"
import BlockIcon from "@mui/icons-material/Block";
import RemoveCircleOutlinedIcon from '@mui/icons-material/RemoveCircleOutlined';
import RemoveCircleOutlineIcon from "@mui/icons-material/RemoveCircleOutline";
import LockOpenIcon from "@mui/icons-material/LockOpen"; // Change Access
import VpnKeyIcon from "@mui/icons-material/VpnKey"; // Change Permission
import PersonIcon from "@mui/icons-material/Person"; // User Profile
import UploadIcon from "@mui/icons-material/Upload"; // Export Details
import Lock from "../../assets/images/tabler_lock-access.png"
import user from "../../assets/images/iconamoon_profile-light.png"
import key from "../../assets/images/solar_key-linear.png"
import export1 from "../../assets/images/solar_export-linear.png"
import AddUserModal from "../Modals/AddUser";

const ActiveUserManagement = () => {

    const [openModal, setOpenModal] = useState(false);
    const [selectedDate, setSelectedDate] = useState(null);
    const [selectedRole, setSelectedRole] = useState(null);
    const [selectedRows, setSelectedRows] = useState([]);

    const getStatusProps = (status) => {
        switch (status) {
            case "Active":
                return { label: "Active", color: "success", icon: <CheckCircleIcon fontSize="small" /> };
            case "Blocked":
                return { label: "Blocked", color: "error", icon: <BlockIcon fontSize="small" /> };
            case "Deactive":
                return { label: "Deactive", color: "warning", icon: <RemoveCircleOutlineIcon fontSize="small" />};
            default:
                return { label: status, color: "default", icon: null };
        }
    };

    const getRoleColor = (role) => {
        switch (role) {
            case "Viewer": return "warning";
            case "Editor": return "success";
            case "Admin": return "primary";
            default: return "default";
        }
    };

    const [selectedRow, setSelectedRow] = useState(null);
        const [anchorEl, setAnchorEl] = useState(null);

        const handleMenuOpen = (event, row) => {
            setAnchorEl(event.currentTarget);
            setSelectedRow(row);
        };
        
        const handleMenuClose = () => {
            setAnchorEl(null);
            setSelectedRow(null);
        };
        
        const handleAction = (action) => {
            console.log(`${action} clicked for:`, selectedRow);
            handleMenuClose();
        };
        


    const columns = [
        { field: "name", headerName: "Name", flex: 1 },
        { field: "email", headerName: "Email", flex: 1, renderCell: (params) => <a href={`mailto:${params.value}`}>{params.value}</a> },
        { field: "dateadded", headerName: "Date Added", flex: 1 },
        { field: "organization", headerName: "Organization", flex: 1 },
        { field: "designation", headerName: "Designation", flex: 1 },
        { field: "lastlogin", headerName: "Last Login", flex: 1 },
        {
            field: "assignedrole",
            headerName: "Assigned Role",
            flex: 1,
            renderCell: (params) => <Chip label={params.value} color={getRoleColor(params.value)} variant="outlined" />
        },
        {
            field: "status",
            headerName: "Status",
            flex: 1,
            renderCell: (params) => {
                const { label, color, icon } = getStatusProps(params.value);
                return <Box><Chip label={label} color={color} icon={icon} sx={{ borderRadius: "12px", fontWeight: 600 }} variant="outlined" />
                <IconButton onClick={(event) => handleMenuOpen(event, params.row)}>
                    <MoreVertIcon/>
                </IconButton>

                <Menu
                    anchorEl={anchorEl}
                    open={Boolean(anchorEl)}
                    onClose={handleMenuClose}
                >
                    <MenuItem onClick={() => handleAction("Change Access")}>
                        <IconButton>
                            <img src={Lock} /> 
                        </IconButton>
                        Change Access
                    </MenuItem>
                    <MenuItem onClick={() => handleAction("Change Permission")}>
                    <IconButton>
                            <img src={key} /> 
                        </IconButton>
                        Change Permission
                    </MenuItem>
                    <MenuItem onClick={() => handleAction("User Profile")}>
                    <IconButton>
                            <img src={user} /> 
                        </IconButton>
                        User Profile
                    </MenuItem>
                    <MenuItem onClick={() => handleAction("Export Details")}>
                    <IconButton>
                            <img src={export1} /> 
                        </IconButton>
                        Export Details
                    </MenuItem>
                </Menu>
                
                </Box>;
            }
        }
    ];

    const rows = [
        { id: 1, name: "Jane Smith", email: "janesmith@example.com", dateadded: "14-Feb-2025", organization: "Policy Department", designation: "Policy Advisor", assignedrole: "Viewer", status: "Active" },
        { id: 2, name: "John Doe", email: "johndoe@example.com", dateadded: "12-Feb-2025", organization: "Maritime Research Dept.", designation: "Senior Analyst", assignedrole: "Editor", status: "Blocked" },
        { id: 3, name: "Alex Carter", email: "alexcarter@example.com", dateadded: "15-Feb-2025", organization: "Oceanic Studies Bureau", designation: "Research Associate", assignedrole: "Admin", status: "Deactive" },
    ];

    
    return (
        <Container
            maxWidth="xl"
            sx={{
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                position: "relative",
                padding: { xs: "2rem", md: "1rem" },
                backgroundColor: "white",
            }}
        >
            {/* Navbar */}
            <AdminNavbar />

            <div style={{ height: "100%", width: "100%" }}>
                <div style={{ marginBottom: 5, display: "flex", justifyContent: "center" }}>
                    <Typography variant="h4" sx={{ mb: 3 }}>
                        <span style={{ color: "#00a69c" }}>Active</span> Users Management
                    </Typography>

                    {/* <Button variant="contained" color="primary" startIcon={<AddIcon />}>Add User</Button>
                    <Button variant="contained" color="secondary" startIcon={<FilterListIcon />}>Add Filter</Button> */}
                </div>
                <Box
                    display="flex"
                    alignItems="center"
                    justifyContent="center"
                    gap={2}
                    sx={{
                        backgroundColor: "none",
                        padding: "10px",
                        borderRadius: "8px",
                    }}
                >

                    {/* Search Input */}
                    <TextField
                        variant="outlined"
                        placeholder="Find users by name, email, or organization"
                        InputProps={{
                            startAdornment: <SearchIcon sx={{ color: "#000" }} />,
                        }}
                        sx={{
                            backgroundColor: "none",
                            color: "#000",
                            borderRadius: "16px",
                            width: "40em", // Increased width
                            "& .MuiOutlinedInput-root": {
                                "& fieldset": { borderColor: "#333" },
                                "&:hover fieldset": { borderColor: "#555" },
                                "&.Mui-focused fieldset": { borderColor: "#00bfa5" },
                            },
                            input: { color: "#000" },
                        }}
                    />

                    {/* Date Picker */}
                    <LocalizationProvider dateAdapter={AdapterDayjs}>
                        <DatePicker
                            value={selectedDate}
                            onChange={(newValue) => setSelectedDate(newValue)}
                            sx={{
                                width: "10em", // Slightly increased width
                                "& .MuiOutlinedInput-root": {
                                    backgroundColor: "none",
                                    color: "#000",
                                    borderRadius: "8px",
                                    "& fieldset": { borderColor: "#333" },
                                    "&:hover fieldset": { borderColor: "#555" },
                                    "&.Mui-focused fieldset": { borderColor: "#00bfa5" },
                                },
                                svg: { color: "#000" },
                            }}
                        />
                    </LocalizationProvider>

                    {/* Role Dropdown */}
                    <TextField
                        select
                        value={selectedRole}
                        onChange={(e) => setSelectedRole(e.target.value)}
                        placeholder="Role"
                        sx={{
                            backgroundColor: "none",
                            color: "#000",
                            borderRadius: "8px",
                            width: "15em", // Slightly increased width
                            "& .MuiOutlinedInput-root": {
                                "& fieldset": { borderColor: "#333" },
                                "&:hover fieldset": { borderColor: "#555" },
                                "&.Mui-focused fieldset": { borderColor: "#00bfa5" },
                            },
                            input: { color: "#000" },
                        }}
                    >
                        <MenuItem value="Viewer">Viewer</MenuItem>
                        <MenuItem value="Editor">Editor</MenuItem>
                        <MenuItem value="Admin">Admin</MenuItem>
                    </TextField>

                    {/* Add Filter Button */}
                    <Button
                        variant="contained"
                        sx={{
                            backgroundColor: "#00bfa5",
                            color: "#fff",
                            borderRadius: "8px",
                            textTransform: "none",
                            "&:hover": { backgroundColor: "#009688" },
                        }}
                    >
                        Add filter
                    </Button>

                    {/* Add User Button */}
                    <Button
                        variant="contained"
                        onClick={() => setOpenModal(true)}
                        endIcon={<img src={adduser} />}
                        sx={{
                            backgroundColor: "#005F73",
                            color: "#fff",
                            borderRadius: "8px",
                            textTransform: "none",
                            "&:hover": { backgroundColor: "#0056b3" },
                            marginLeft: "auto",
                        }}
                    >
                        Add user
                    </Button>
                </Box>
                

                <DataGrid rows={rows} columns={columns} pageSize={5} 
                checkboxSelection pageSizeOptions={[10]} paginationMode="server" 
                onRowSelectionModelChange={(newSelection) => setSelectedRows(newSelection)}/>
            </div>
            {/* Modal Component */}
            <AddUserModal open={openModal} handleClose={() => setOpenModal(false)} />
        </Container>
    );
};

export default ActiveUserManagement;
