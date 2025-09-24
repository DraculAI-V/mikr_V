import React, { useState } from "react";
import { Container, Box, Typography, TextField, MenuItem, Button, Grid, Accordion, AccordionSummary, AccordionDetails } from "@mui/material";
import ExpandMoreIcon from "@mui/icons-material/Add"; // "+" Icon
import AdminNavbar from "../../components/admin/adminNavbar";
import cloud from "../../assets/images/cloud-upload-outlined.png";
import add from "../../assets/images/formkit_add.png"
import eye from "../../assets/images/solar_eye-outline.png"
import docs from "../../assets/images/solar_documents-linear.png"
import { DataGrid } from "@mui/x-data-grid";
import { Chip, IconButton } from "@mui/material";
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
import RemoveCircleOutlinedIcon from '@mui/icons-material/RemoveCircleOutlined';
import RemoveCircleOutlineIcon from "@mui/icons-material/RemoveCircleOutline";
import AddUserModal from "../Modals/AddUser";

const UserAccess = () => {

    const [openModal, setOpenModal] = useState(false);
    const [selectedDate, setSelectedDate] = React.useState(null);
    const [selectedRole, setSelectedRole] = React.useState(null);

    const [selectedRows, setSelectedRows] = useState([]);

    const [searchText, setSearchText] = useState("");

    

    const columns = [
        { field: "name", headerName: "Name", flex: 1 },
        { field: "email", headerName: "Email", flex: 1, renderCell: (params) => <a href={`mailto:${params.value}`}>{params.value}</a> },
        { field: "requestedDate", headerName: "Requested Date", flex: 1 },
        { field: "organization", headerName: "Organization", flex: 1 },
        { field: "designation", headerName: "Designation", flex: 1 },
        {
            field: "requestedRole",
            headerName: "Requested Role",
            flex: 1,
            renderCell: (params) => <Chip label={params.value} color={getRoleColor(params.value)} variant="outlined" />
        },
        {
            field: "action",
            headerName: "Action",
            flex: 1,
            renderCell: () => (
                <>
                    <IconButton color="success"><CheckCircleIcon /></IconButton>
                    <IconButton color="error"><CancelIcon /></IconButton>
                    <IconButton color="warning"><RemoveCircleOutlinedIcon /></IconButton>
                </>
            )
        }
    ];

    
    const getRoleColor = (role) => {
        switch (role) {
            case "Viewer": return "warning";
            case "Editor": return "success";
            case "Admin": return "primary";
            default: return "default";
        }
    };

    const rows = [
        { id: 1, name: "Jane Smith", email: "janesmith@example.com", requestedDate: "14-Feb-2025", organization: "Policy Department", designation: "Policy Advisor", requestedRole: "Viewer" },
        { id: 2, name: "John Doe", email: "johndoe@example.com", requestedDate: "12-Feb-2025", organization: "Maritime Research Dept.", designation: "Senior Analyst", requestedRole: "Editor" },
        { id: 3, name: "Alex Carter", email: "alexcarter@example.com", requestedDate: "15-Feb-2025", organization: "Oceanic Studies Bureau", designation: "Research Associate", requestedRole: "Admin" },
        { id: 4, name: "Alex Carter", email: "alexcarter@example.com", requestedDate: "15-Feb-2025", organization: "Oceanic Studies Bureau", designation: "Research Associate", requestedRole: "Admin" },
        
    ];

    const filteredRows = rows.filter((row) =>
        Object.values(row).some((value) =>
            value && value.toString().toLowerCase().includes(searchText)
        )
    );
    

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
                        <span style={{ color: "#00a69c" }}>User</span> Access Request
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
                        value={searchText}
                        onChange={(e) => setSearchText(e.target.value.toLowerCase())}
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
                        endIcon={<img src={adduser} />}
                        onClick={() => setOpenModal(true)}
                        sx={{
                            backgroundColor: "#005F73",
                            color: "#fff",
                            borderRadius: "8px",
                            textTransform: "none",
                            "&:hover": { backgroundColor: "#009688" },
                            marginLeft: "auto",
                        }}
                    >
                        Add user
                    </Button>
                </Box>
                <Box display="flex"
                    alignItems="center"
                    justifyContent="flex-start"
                    gap={2}
                    margin={2}>
                    {/* Small Box with 00 */}
                    <Box
                        sx={{
                            width: 30,
                            height: 30,
                            backgroundColor: "#EDEDED",
                            borderRadius: 1,
                            display: "flex",
                            alignItems: "center",
                            justifyContent: "center",
                            fontWeight: "bold",
                        }}
                    >
                        <Typography variant="h6">{selectedRows.length}</Typography>
                        
                    </Box>
                    <Typography variant="body2">Selected</Typography>

                    {/* Accept Button */}
                    <Button
                        variant="contained"
                        startIcon={<CheckCircleIcon />}
                        sx={{ backgroundColor: "#1F8D4D", "&:hover": { backgroundColor: "#177C42" } }}
                    >
                        Accept
                    </Button>

                    {/* Reject Button */}
                    <Button
                        variant="contained"
                        startIcon={<CancelIcon />}
                        sx={{ backgroundColor: "#B21E1E", "&:hover": { backgroundColor: "#991A1A" } }}
                    >
                        Reject
                    </Button>

                    {/* Review Button */}
                    <Button
                        variant="contained"
                        startIcon={<RemoveCircleOutlineIcon />}
                        sx={{ backgroundColor: "#C56A12", "&:hover": { backgroundColor: "#AA5B10" } }}
                    >
                        Review
                    </Button>
                </Box>

                <DataGrid rows={filteredRows} columns={columns} pageSize={5} 
                checkboxSelection pageSizeOptions={[10]} paginationMode="server" 
                onRowSelectionModelChange={(newSelection) => setSelectedRows(newSelection)}/>
            </div>
            <AddUserModal open={openModal} handleClose={() => setOpenModal(false)} />
        </Container>
    );
};

export default UserAccess;
