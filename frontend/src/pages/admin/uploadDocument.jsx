import React, { useState } from "react";
import { Container, Box, Typography, TextField, MenuItem, Button, Grid, Accordion, AccordionSummary, AccordionDetails } from "@mui/material";
import ExpandMoreIcon from "@mui/icons-material/Add"; // "+" Icon
import AdminNavbar from "../../components/admin/adminNavbar";
import cloud from "../../assets/images/cloud-upload-outlined.png";
import add from "../../assets/images/formkit_add.png"
import eye from "../../assets/images/solar_eye-outline.png"
import docs from "../../assets/images/solar_documents-linear.png"

const UploadDocument = () => {
    const [expanded, setExpanded] = useState(false);

    const handleExpand = (panel) => (event, isExpanded) => {
        setExpanded(isExpanded ? panel : false);
    };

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

            <Grid container spacing={5} sx={{ width: "100%", maxWidth: "90em", mt: 5 }}>
                {/* Left Column - Form Section */}
                <Grid item xs={12} md={8}>
                    {/* Title */}
                    <Typography variant="h4" sx={{ mb: 3 }}>
                        <span style={{ color: "#00a69c" }}>Upload</span> MIK Repository Document
                    </Typography>

                    {/* Input Fields Section */}
                    <Box sx={{ mb: 3 }}>
                        <Grid container spacing={2} alignItems="center">
                            <Grid item xs={12} sm={3} sx={{width:"100%"}}>
                                <Typography variant="h6" sx={{ fontWeight: "bold" }}>
                                    Document Heading
                                </Typography>
                            </Grid>
                            <Grid item xs={12} sm={6}>
                                <TextField fullWidth placeholder="Enter document heading" variant="outlined" size="small" />
                            </Grid>
                            <Grid item xs={12} sm={3}>
                                <TextField select fullWidth variant="outlined" size="small">
                                    <MenuItem value="category1">Category 1</MenuItem>
                                    <MenuItem value="category2">Category 2</MenuItem>
                                </TextField>
                            </Grid>
                        </Grid>
                    </Box>

                    {/* Upload Boxes */}
                    <Box sx={{ mb: 3 }}>
                        <Grid container spacing={3} alignItems="center">
                            {/* Upload Document */}
                            <Grid item xs={12} sm={12}>
                                <Typography variant="body1" sx={{ fontWeight: "bold", mb: 1 }}>
                                    Upload Document File
                                </Typography>
                                <Box
                                    sx={{
                                        width: "100%",
                                        height: "auto",
                                        border: "2px dashed #7A7A7A",
                                        display: "flex",
                                        flexDirection: "column",
                                        alignItems: "center",
                                        justifyContent: "center",
                                        borderRadius: "8px",
                                        gap: 1
                                    }}
                                >
                                    <img src={cloud} alt="Upload" />
                                    <Typography variant="h5">Select your file or drag and drop</Typography>
                                    <Typography variant="caption" sx={{ color: "rgba(0, 0, 0, 0.70)" }}>
                                        PNG, PDF, JPG, TXT, CSV, DOCX accepted
                                    </Typography>
                                    <Button variant="contained" sx={{ bgcolor: "#0AA993", mt: 2, borderRadius: "0.5em" , mb:2 }}>
                                        Browse
                                    </Button>
                                </Box>
                            </Grid>

                            {/* Upload Thumbnail */}
                            {/* <Grid item xs={12} sm={6}>
                                <Typography variant="body1" sx={{ fontWeight: "bold", mb: 1 }}>
                                    Upload Thumbnail
                                </Typography>
                                <Box
                                    sx={{
                                        width: "100%",
                                        height: "auto",
                                        border: "2px dashed #7A7A7A",
                                        display: "flex",
                                        flexDirection: "column",
                                        alignItems: "center",
                                        justifyContent: "center",
                                        borderRadius: "8px",
                                        gap: 1,
                                    }}
                                >
                                    <img src={cloud} alt="Upload" />
                                    <Typography variant="h5">Select your file or drag and drop</Typography>
                                    <Typography variant="caption" sx={{ color: "rgba(0, 0, 0, 0.70)" }}>
                                        PNG, PDF, JPG accepted
                                    </Typography>
                                    <Button variant="contained" sx={{ bgcolor: "#0AA993", mt: 2, borderRadius: "0.5em" ,mb:2 }}>
                                        Browse
                                    </Button>
                                </Box>
                            </Grid> */}
                        </Grid>
                    </Box>

                    {/* Buttons */}
                    <Box sx={{ display: "flex", justifyContent: "flex-end", gap: 2, mt: 1 }}>
                        <Button variant="outlined" sx={{ borderColor: "red", color: "red", borderRadius: "0.5em" }}>
                            Cancel
                        </Button>
                        <Button variant="contained" sx={{ bgcolor: "#005F73", borderRadius: "0.5em" }}>
                            Upload
                        </Button>
                    </Box>
                </Grid>

                {/* Right Column - Accordion Section */}
                <Grid item xs={12} md={3} sx={{ ml: 4 }}>
                    <Box sx={{
                        width: "90%",  /* Decrease width */
                        backgroundColor: "white",
                        borderRadius: "8px",
                        padding: "0.5em", /* Reduce padding */
                    }}>
                        <Accordion
                            expanded={expanded === "panel1"}
                            onChange={handleExpand("panel1")}
                            sx={{ mt: 2, backgroundColor: "transparent", boxShadow: "none" }} // Transparent background, no shadow
                        >
                            <AccordionSummary
                                expandIcon={<img src={add} style={{ fontSize: "1.5rem" }} />} // Corrected inline style for image
                                sx={{
                                    backgroundColor: "transparent", // No background color
                                    borderBottom: "1px solid #CACACA", // Bottom border only
                                    borderRadius: "0px", // Remove any rounded corners
                                    padding: "0.5em",
                                }}
                            >
                                <Typography
                                    variant="body1"
                                    sx={{
                                        display: "flex",
                                        alignItems: "center", // Align image & text vertically
                                        gap: "0.5em", // Add space between image & text
                                    }}
                                >
                                    <img src={eye} style={{ width: "1.2rem", height: "1.2rem" }} alt="Eye icon" />
                                    Review uploaded docs
                                </Typography>
                            </AccordionSummary>
                            <AccordionDetails sx={{ backgroundColor: "transparent" }}>
                                <Typography variant="body1">This is the content for Section 1.</Typography>
                            </AccordionDetails>
                        </Accordion>



                        <Accordion expanded={expanded === "panel2"} onChange={handleExpand("panel2")} sx={{ mt: 2, backgroundColor: "transparent", boxShadow: "none" }} >
                            <AccordionSummary
                                expandIcon={<img src={add} sx={{ fontSize: "1.5rem" }} />}
                                sx={{
                                    backgroundColor: "transparent", // No background color
                                    borderBottom: "1px solid #CACACA", // Bottom border only
                                    borderRadius: "0px", // Remove any rounded corners
                                    padding: "0.5em",
                                }}
                            >
                                <Typography
                                    variant="body1"
                                    sx={{
                                        display: "flex",
                                        alignItems: "center", // Align image & text vertically
                                        gap: "0.5em", // Add space between image & text
                                    }}
                                >
                                    <img src={docs} style={{ width: "1.2rem", height: "1.2rem" }} alt="Eye icon" />
                                    Document repository
                                </Typography>
                            </AccordionSummary>
                            <AccordionDetails sx={{ backgroundColor: "transparent" }}>
                                <Typography variant="body1">This is the content for Section 2.</Typography>
                            </AccordionDetails>
                        </Accordion>
                    </Box>
                </Grid>
            </Grid>
        </Container>
    );
};

export default UploadDocument;
