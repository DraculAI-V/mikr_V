import React, { useState } from "react";
import { Container, Box, Typography, TextField, MenuItem, Button, Grid, Accordion, AccordionSummary, AccordionDetails } from "@mui/material";
import ExpandMoreIcon from "@mui/icons-material/Add"; // "+" Icon
import AdminNavbar from "../../components/admin/adminNavbar";
import cloud from "../../assets/images/cloud-upload-outlined.png";
import add from "../../assets/images/formkit_add.png"
import eye from "../../assets/images/solar_eye-outline.png"
import upload from "../../assets/images/solar_upload-linear.png"
import train from "../../assets/images/material-symbols-light_model-training.png"
import docs from "../../assets/images/solar_documents-linear.png"
import { DataGrid } from "@mui/x-data-grid";
import { Chip, IconButton ,Menu } from "@mui/material";
import CheckCircleIcon from "@mui/icons-material/CheckCircle";
import CancelIcon from "@mui/icons-material/Cancel";
import FilterListIcon from "@mui/icons-material/FilterList";
import AddIcon from "@mui/icons-material/Add";
import { DatePicker } from "@mui/x-date-pickers/DatePicker";
import edit from "../../assets/images/edit.png"
import deleteIcon from "../../assets/images/delete-outlined.png"
import { LocalizationProvider } from "@mui/x-date-pickers/LocalizationProvider";
import { AdapterDayjs } from "@mui/x-date-pickers/AdapterDayjs";
import SearchIcon from "@mui/icons-material/Search";
import adduser from "../../assets/images/add-user.png"
import add_r from "../../assets/images/accept_check_circle.png"
import reject from "../../assets/images/cancel-outline-rounded.png"
import hold from "../../assets/images/minus-outline.png"
import RemoveCircleOutlinedIcon from '@mui/icons-material/RemoveCircleOutlined';
import RemoveCircleOutlineIcon from "@mui/icons-material/RemoveCircleOutline";
import LockOpenIcon from "@mui/icons-material/LockOpen"; // Change Access
import VpnKeyIcon from "@mui/icons-material/VpnKey"; // Change Permission
import PersonIcon from "@mui/icons-material/Person"; // User Profile
import UploadIcon from "@mui/icons-material/Upload"; // Export Details
import { useDispatch } from "react-redux";
import { setSelectedDocument } from "../../redux/documentswitchslice";


const DocumentRepo_Training = () => {


    const dispatch = useDispatch();
    
    const [selectedDate, setSelectedDate] = React.useState(null);
    const [selectedRole, setSelectedRole] = React.useState(null);
    
    const [selectedRows, setSelectedRows] = useState([]);


    const columns = [
        { field: "Document_Name", headerName: "Document Name", flex: 1 },
        { field: "Date_Uploaded", headerName: "Date Upoaded", flex: 1 },
        { field: "Document_Type", headerName: "Document Type", flex: 1 },
        { field: "Category", headerName: "Category", flex: 1 },
        { field: "Author", headerName: "Author", flex: 1 },
        // { field: "Trained", headerName: "Trained", flex: 1 },
        // { field: "Action", headerName: "Action", flex: 1 },
        {
            field: "Status",
            headerName: "Status",
            flex: 1,
            renderCell: (params) => <Chip label={params.value} color={getRoleColor(params.value)} variant="outlined" />
        },
        {
            field: "action",
            headerName: "Action",
            flex: 1,
            renderCell: (params) => (
                <>
                    <IconButton >
                        <img src={edit} onClick={() => dispatch(setSelectedDocument(params.row))} />
                    </IconButton>
                    
                    <IconButton >
                        <img src={deleteIcon} />
                    </IconButton>
                </>
            )
        }
    ];

    const getRoleColor = (role) => {
        switch (role) {
            case "Trained": return "success";
            case "Not Trained": return "warning";
            case "Admin": return "primary";
            default: return "default";
        }
    };

    const rows = [
        { id: 1, Document_Name: "Maritime Safety Report", Date_Uploaded: "01-Mar-2025", Document_Type: "PDF", Category: "Safety Regulations", Author: "Dr. Alan Hayes", Status: "Trained" },
        { id: 2, Document_Name: "Port Efficiency Analysis", Date_Uploaded: "27-Feb-2025", Document_Type: "DOCX", Category: "Operational Studies", Author: "Emily Carter", Status: "Not Trained" },
        { id: 3, Document_Name: "Oceanic Research Findings", Date_Uploaded: "15-Feb-2025", Document_Type: "XLSX", Category: "Marine Biology", Author: "Dr. Steven Clarke", Status: "Trained" },
        { id: 4, Document_Name: "Cargo Logistics Handbook", Date_Uploaded: "22-Feb-2025", Document_Type: "PDF", Category: "Logistics Management", Author: "Sarah Mitchell", Status: "Not Trained" },
        { id: 5, Document_Name: "Climate Impact Study", Date_Uploaded: "10-Feb-2025", Document_Type: "DOCX", Category: "Environmental Studies", Author: "David Reynolds", Status: "Trained" },
        { id: 6, Document_Name: "Ship Maintenance Guide", Date_Uploaded: "18-Feb-2025", Document_Type: "PDF", Category: "Technical Manuals", Author: "John Anderson", Status: "Trained" },
        { id: 7, Document_Name: "Maritime Trade Report", Date_Uploaded: "05-Mar-2025", Document_Type: "XLSX", Category: "Trade Analysis", Author: "Anna Robertson", Status: "Not Trained" },
        { id: 8, Document_Name: "International Shipping Laws", Date_Uploaded: "29-Feb-2025", Document_Type: "PDF", Category: "Legal Affairs", Author: "Mark Thompson", Status: "Trained" },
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
                        <span style={{ color: "#00a69c" }}>Document</span> Repository & Training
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
                        placeholder="Find Document by document name, author name,keyword..."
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
                        Filter
                    </Button>

                    {/* Add User Button */}
                    <Button
                        variant="contained"
                        endIcon={<img src={upload} />}
                        sx={{
                            backgroundColor: "#005F73",
                            color: "#fff",
                            borderRadius: "8px",
                            textTransform: "none",
                            "&:hover": { backgroundColor: "#0056b3" },
                            marginLeft: "auto",
                        }}
                    >
                        Upload Documents
                    </Button>
                </Box>
               
                
                <DataGrid rows={rows} columns={columns} pageSize={5} checkboxSelection onRowSelectionModelChange={(newSelection) => setSelectedRows(newSelection)}/>
                <Box>
                <Button
                        variant="contained"
                        endIcon={<img src={train} />}
                        sx={{
                            backgroundColor: "#005F73",
                            color: "#fff",
                            borderRadius: "8px",
                            textTransform: "none",
                            "&:hover": { backgroundColor: "#0056b3" },
                            m:2,
                        }}
                    >
                        Train all documents
                    </Button>
                </Box>
            </div>
        </Container>
    );
};

export default DocumentRepo_Training;
