import React, { useState } from "react";
import { Container, Box, Typography, TextField, MenuItem, Button, Grid, Chip, Card, CardContent } from "@mui/material";
import { DataGrid } from "@mui/x-data-grid";
import { LocalizationProvider } from "@mui/x-date-pickers/LocalizationProvider";
import { AdapterDayjs } from "@mui/x-date-pickers/AdapterDayjs";
import { DatePicker } from "@mui/x-date-pickers/DatePicker";
import SearchIcon from "@mui/icons-material/Search";
import AdminNavbar from "../../components/admin/adminNavbar";
import upload from "../../assets/images/solar_upload-linear.png";
import train from "../../assets/images/material-symbols-light_model-training.png";
import VisibilityIcon from "@mui/icons-material/Visibility";
import reset from "../../assets/images/radix-icons_reset.png"
import { useDispatch } from "react-redux";
import { clearSelectedDocument } from "../../redux/documentswitchslice";


const EditMetaData = () => {

    const dispatch = useDispatch();

    const [content, setContent] = useState(`quis venenatis convallis. tincidunt Morbi Nullam Morbi at, dui.faucibus scelerisque elementum vitae massa viverra vehicula, ex. cursus placerat leo...quis venenatis convallis. tincidunt Morbi Nullam Morbi at, dui.faucibus scelerisque elementum vitae massa viverra vehicula, ex. cursus placerat leo...quis venenatis convallis. tincidunt Morbi Nullam Morbi at, dui.faucibus scelerisque elementum vitae massa viverra vehicula, ex. cursus placerat leo...quis venenatis convallis. tincidunt Morbi Nullam Morbi at, dui.faucibus scelerisque elementum vitae massa viverra vehicula, ex. cursus placerat leo...`)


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
                <Grid container spacing={3} sx={{ marginTop: "1rem" }}>
                    {/* Left Side - Metadata & Search */}
                    <Grid item xs={12} md={6}>
                        <Grid container spacing={2}>
                            <Box>
                                <Typography variant="h5">Metadata Editing Form</Typography>
                            </Box>
                            {/* Title and Category */}

                            <Grid item xs={12} md={9}>
                                <TextField
                                    fullWidth
                                    label="Title *"
                                    variant="outlined"
                                    defaultValue="Lorem faucibus non Lorem odio viverra dui."
                                    sx={{
                                        "& label": {
                                            fontWeight: "bold",
                                            fontSize: "1.1rem",
                                            color: "#005F73",
                                        },
                                        "& label.Mui-focused": {
                                            color: "#0A9396", // Color changes when focused
                                        },
                                    }}
                                />
                            </Grid>
                            <Grid item xs={12} md={3}>
                                <TextField fullWidth select defaultValue="Category">
                                    <MenuItem value="Category">Category</MenuItem>
                                </TextField>
                            </Grid>

                            {/* Author and Last Updated */}
                            <Grid item xs={12} md={6}>
                                <TextField
                                    fullWidth
                                    label="Author*"
                                    placeholder="Author name"
                                    sx={{
                                        "& label": {
                                            fontWeight: "bold",
                                            fontSize: "1.1rem",
                                            color: "#005F73",
                                        },
                                        "& label.Mui-focused": {
                                            color: "#0A9396", // Color changes when focused
                                        },
                                    }}
                                />
                            </Grid>
                            <Grid item xs={12} md={6} sx={{ display: "flex", alignItems: "center", justifyContent: "center" }}>
                                <Typography sx={{ color: "#79747E" }}>Last updated: 10 MAR 2025</Typography>
                            </Grid>

                            {/* Keywords */}
                            <Grid item xs={12}>
                                <TextField
                                    fullWidth
                                    label="Add Keywords*"
                                    variant="outlined"
                                    defaultValue={`"Keyword 1", "Keyword 2", "Keyword 3", "Keyword 4"`}
                                    sx={{
                                        "& label": {
                                            fontWeight: "bold",
                                            fontSize: "1.1rem",
                                            color: "#005F73",
                                        },
                                        "& label.Mui-focused": {
                                            color: "#0A9396", // Changes color when focused
                                        },
                                    }}
                                />

                            </Grid>

                            {/* Content Box */}
                            <Grid item xs={12}>
                                <Box sx={{ border: "1px solid #fff", borderRadius: "4px" }}>
                                    <TextField
                                        fullWidth
                                        variant="outlined"
                                        multiline
                                        label='Content*'
                                        defaultValue={content}
                                        sx={{
                                            "& label": {
                                                fontWeight: "bold",
                                                fontSize: "1.1rem",
                                                color: "#005F73"
                                            },
                                            "& label.Mui-focused": {
                                                color: "#0A9396" // Changes color when focused
                                            },
                                            backgroundColor: "transparent",
                                            borderRadius: "4px"
                                        }}
                                    />
                                </Box>
                            </Grid>

                            {/* Buttons */}
                            <Grid item xs={12} sx={{ display: "flex", justifyContent: "flex-end", gap: "1rem" }}>
                                <Button
                                    variant="outlined"
                                    endIcon={<img src={reset} />}
                                    color="warning"
                                    sx={{
                                        borderRadius: "8px",
                                        borderColor: "#ff9800",
                                        color: "#ff9800",
                                        "&:hover": {
                                            backgroundColor: "#ff9800",
                                            color: "#fff",
                                        },
                                    }}
                                >
                                    Reset
                                </Button>

                                <Button
                                    variant="contained"
                                    endIcon={<img src={upload} />}
                                    sx={{
                                        borderRadius: "8px",
                                        backgroundColor: "#0AA993",
                                        color: "#fff",
                                        "&:hover": {
                                            backgroundColor: "#088f7f",
                                        },
                                    }}
                                >
                                    Update
                                </Button>
                            </Grid>
                        </Grid>

                    </Grid>

                    {/* Right Side - Document Repository */}
                    <Grid item xs={12} md={6}>
                        <Card sx={{ borderRadius: "16px", padding: "1.5rem", backgroundColor: "#F9F9F9" }}>
                            <Chip label="category" sx={{ backgroundColor: "#E0E0E0", borderRadius: "8px", padding: "4px 8px" }} />
                            <Typography variant="h4" fontWeight="bold" sx={{ marginTop: "1rem" }}>
                                Lorem faucibus non Lorem odio viverra dui.
                            </Typography>
                            <Typography variant="body1" color="primary" fontWeight="bold" sx={{ marginTop: "0.5rem" }}>
                                Author Name
                            </Typography>
                            <Typography variant="body2" color="textSecondary">10 MAR 2025</Typography>
                            <Box display="flex" alignItems="center" gap={0.5} mt={1}>
                                <VisibilityIcon fontSize="small" color="action" />
                                <Typography variant="body2" color="textSecondary">000</Typography>
                            </Box>
                            <CardContent sx={{ padding: 0, marginTop: "1rem" }}>
                                <Typography variant="body2" color="textPrimary" sx={{ lineHeight: 1.6 }}>
                                    {content}
                                </Typography>

                            </CardContent>
                        </Card>
                    </Grid>
                </Grid>
                {/* Horizontal Line */}
                <Box
                    sx={{
                        width: "100%",
                        height: "2px",
                        backgroundColor: "#CACACA",
                        mt: 2,
                        mb:2,
                        display: { xs: "none", sm: "none", md: "block" }
                    }}
                />
                <Box
                    sx={{
                        width: "100%",
                        display:'flex',
                        justifyContent:'flex-end',
                        gap: 2
                    }}
                >
                    <Button
                        variant="outline"
                        sx={{
                            borderRadius: "8px",
                            color: "#A30D11",
                            border:'2px solid #A30D11',
                            "&:hover": {
                                backgroundColor: "#A30D11",
                                color:'#fff'
                            },
                        }}
                        onClick={() => dispatch(clearSelectedDocument())}
                    >
                        Cancel
                    </Button>
                    <Button
                        variant="contained"
                        endIcon={<img src={train} />}
                        sx={{
                            borderRadius: "8px",
                            backgroundColor: "#005F73",
                            color: "#fff",
                            "&:hover": {
                                backgroundColor: "#088f7f",
                            },
                        }}
                    >
                        Train document
                    </Button>

                </Box>
            </div>

        </Container>
    )
};

export default EditMetaData;
