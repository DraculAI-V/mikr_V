import React, { useState, useEffect } from "react";
import { Container, Box, Typography, TextField, MenuItem, Button, Grid, Chip, Card, CardContent, IconButton } from "@mui/material";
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
import { useDispatch, useSelector } from "react-redux";
import { clearSelectedDocument } from "../../redux/documentswitchslice";
import pdfImage from "../../assets/images/pdf 1.png"
import { useFetchMetadata } from "../../hooks/useFetchMetaData";
import { setDocumentMetadata } from "../../redux/documentswitchslice";
import { metadataLoading } from "../../components/Loading/metadataLoading"
import { Add, Delete } from "@mui/icons-material";
import axios from 'axios'
import ResponseDialog from "../dialogBoxes/metadataUpdate";
import LoadingOverlay from "../../components/Loading/LoadingOverlay";
import { DELETE_METADATA_FIELD,UPDATE_METADATA_FIELD} from '../../constants/APIUrl';

const EditMetaData = () => {

    const [loading, setLoading] = useState(false);
    const [dialogOpen, setDialogOpen] = useState(false);
    const [dialogMessage, setDialogMessage] = useState("");
    const [dialogType, setDialogType] = useState("success"); // "success" or "error"
    const token = useSelector((state) => state.auth.token);


    const selectedDocument = useSelector((state) => state.document.selectedDocument);

    useEffect(() => {
        if (selectedDocument) {
            fetchMetadata.mutate(selectedDocument, {
                onSuccess: (data) => {
                    dispatch(setDocumentMetadata(data));

                    // Update additional_fields state
                    setAdditionalAttributes(
                        data.additionalAttributes
                            ? Object.entries(data.additionalAttributes).map(([key, value]) => ({ key, value }))
                            : []
                    );

                    console.log("Metadata successfully fetched:", data);
                },
            });
        }
    }, [selectedDocument]);


    const dispatch = useDispatch();

    const metadata = useSelector((state) => state.document.documentMetadata);
    console.log('documentMetaData', metadata)
    const fetchMetadata = useFetchMetadata();


    const handleRemoveAttribute = async (index) => {
        const attributeToRemove = additional_fields[index];

        try {
            // API request to delete the attribute
            // await axios.delete(`http://192.168.1.33:4990/api/dms/delete-metadata-field/${metadata.file_name}`, {

            // await axios.delete(`http://172.16.69.252:8700/api/dms/delete-metadata-field/${metadata.file_name}`, {
            await axios.delete(`${DELETE_METADATA_FIELD}/${metadata.file_name}`, {


                data: {
                    hard_delete: true,
                    field_name: attributeToRemove.key, // ✅ Send key as field_name
                },
                headers: {
                    'Authorization': `Bearer ${token}`
                }
            });

            // Remove the attribute from state after successful API call
            const updatedFields = [...additional_fields];
            updatedFields.splice(index, 1);
            setAdditionalAttributes(updatedFields);

            // Update Redux state
            dispatch(setDocumentMetadata({
                ...metadata,
                additional_fields: updatedFields
            }));

            console.log(`Deleted field: ${attributeToRemove.key}`);
        } catch (error) {
            console.error("Error deleting attribute:", error);
        }
    };





    const [additional_fields, setAdditionalAttributes] = useState(
        metadata?.additional_fields || []
    );

    console.log("additional_fields", additional_fields)

    // Handle changes in metadata fields
    const handleInputChange = (field, value) => {
        dispatch(setDocumentMetadata({ ...metadata, [field]: value })); // Update Redux
    };

    // Handle changes for additional key-value attributes
    const handleAttributeChange = (index, field, value) => {
        const updatedAttributes = [...additional_fields];
        updatedAttributes[index][field] = value;
        // Convert array of objects into key-value structure
        const attributesObject = updatedAttributes.reduce((acc, item) => {
            if (item.key.trim()) {
                acc[item.key] = item.value; // Key becomes part of the object
            }
            return acc;
        }, {});

        dispatch(setDocumentMetadata({
            ...metadata,
            ...attributesObject // Merging new attributes directly into metadata
        }));
        setAdditionalAttributes(updatedAttributes);
    };


    // Add a new key-value input field
    const handleAddAttribute = () => {
        setAdditionalAttributes([...additional_fields, { key: "", value: "" }]);
    };

    // // Remove key-value input field
    // const handleRemoveAttribute = (index) => {
    //     setAdditionalAttributes(additional_fields.filter((_, i) => i !== index));
    // };

    // Send updated metadata to API
    const handleUpdate = async () => {
        let updatedData = { ...metadata };

        if (additional_fields.length > 0) {
            updatedData.additionalAttributes = additional_fields.reduce((acc, attr) => {
                acc[attr.key] = attr.value;
                return acc;
            }, {});
        }

        setLoading(true); // ✅ Show loader

        try {
            // const response = await axios.put(
            
            //     `http://172.16.69.252:8500/api/dms/update-data/${metadata.file_name}`,
            //     updatedData,
            const response = await axios.put(
            
                `${UPDATE_METADATA_FIELD}/${metadata.file_name}`,
                updatedData,

                {
                    headers: {
                        'Authorization': `Bearer ${token}`
                    }
                },


            );

            console.log("Metadata updated successfully:", response.data);

            setDialogMessage("Metadata updated successfully!");
            setDialogType("success");
            setDialogOpen(true);

            dispatch(setDocumentMetadata(updatedData)); // ✅ Update Redux after success

        } catch (error) {
            console.error("Error updating metadata:", error);

            setDialogMessage("Failed to update metadata. Please try again.");
            setDialogType("error");
            setDialogOpen(true);
        } finally {
            setLoading(false); // ✅ Hide loader
        }
    };

    if (!metadata) {
        return < metadataLoading />; // Show a loading state
    }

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
                marginBottom: '3em'
            }}
        >
            {/* Navbar */}
            <AdminNavbar />

            <div style={{ height: "100%", width: "100%" }}>
                <Grid container spacing={3} sx={{ marginTop: "1rem" }}>
                    {/* Left Side - Metadata & Search */}
                    <Grid item xs={12} md={6}>
                        <Grid container spacing={2}>
                            <Box display="flex" justifyContent="space-between" alignItems="center">
                                <Typography variant="h5">Metadata Editing Form</Typography>
                                <Typography variant="body1">{metadata.last_updated}</Typography>
                            </Box>
                            {/* Title and Category */}

                            <Grid item xs={12} md={9}>
                                <TextField
                                    fullWidth
                                    label="Title *"
                                    variant="outlined"
                                    value={metadata?.file_name || ""}
                                    disabled={true}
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
                                    value={metadata?.author || ""}
                                    onChange={(e) => handleInputChange("author", e.target.value)}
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
                            <Grid
                                item
                                xs={12}
                                md={6}
                                sx={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 1 }}
                            >
                                <Box component="img" src={pdfImage} alt="File" sx={{ width: 20, height: 20 }} />
                                <Typography sx={{ color: "#79747E" }}>{metadata.file_name}</Typography>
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
                                        value={metadata?.file_summary || ""}
                                        onChange={(e) => handleInputChange("file_summary", e.target.value)}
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
                            <Grid item xs={12}>
                                <Box sx={{ backgroundColor: "#f5f5f5", p: 2, borderRadius: "4px", mb: 2 }}>
                                    {/* Additional Attributes (only if added) */}
                                    <Typography variant="h6">Additional Document Attributes</Typography>
                                    {additional_fields.length > 0 && (
                                        <Grid item xs={12}>
                                            <Box sx={{ backgroundColor: "#f5f5f5", p: 2, borderRadius: "4px", mb: 2 }}>


                                                {additional_fields.map((attr, index) => (
                                                    <Grid container spacing={2} alignItems="center" key={index} sx={{ mt: 1 }}>
                                                        {/* Field Name */}
                                                        <Grid item xs={5}>
                                                            <TextField
                                                                fullWidth
                                                                label="Field Name" // ✅ Added label
                                                                placeholder="Enter field name"
                                                                value={attr.key}
                                                                onChange={(e) => handleAttributeChange(index, "key", e.target.value)}
                                                            />
                                                        </Grid>

                                                        {/* Field Value */}
                                                        <Grid item xs={5}>
                                                            <TextField
                                                                fullWidth
                                                                label="Field Value" // ✅ Added label
                                                                multiline
                                                                placeholder="Enter field value"
                                                                value={attr.value}
                                                                onChange={(e) => handleAttributeChange(index, "value", e.target.value)}
                                                            />
                                                        </Grid>

                                                        {/* Delete Button */}
                                                        <Grid item xs={2}>
                                                            <IconButton onClick={() => handleRemoveAttribute(index)} color="error">
                                                                <Delete />
                                                            </IconButton>
                                                        </Grid>
                                                    </Grid>
                                                ))}

                                            </Box>
                                        </Grid>
                                    )}

                                    {/* Add Attribute Button */}
                                    <Grid container justifyContent="flex-end" sx={{ mt: 2 }}>
                                        <Button
                                            variant="contained"
                                            sx={{
                                                bgcolor: "#0A9396", // ✅ Using project color
                                                color: "white",
                                                "&:hover": { bgcolor: "#00757C" }, // ✅ Hover effect
                                                textTransform: "none",
                                            }}
                                            onClick={handleAddAttribute} // Make sure this function adds a new attribute
                                        >
                                            + Add Attribute
                                        </Button>
                                    </Grid>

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
                                    onClick={handleUpdate}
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
                                {metadata.file_name}
                            </Typography>
                            <Box display="flex" justifyContent="space-between" alignItems="center" mt={1}>
                                {/* Left - Author Name */}
                                <Typography variant="body1" color="primary" fontWeight="bold">
                                    {metadata.author}
                                </Typography>

                                {/* Right - Date & Views */}
                                <Box display="flex" alignItems="center" gap={1}>
                                    <VisibilityIcon fontSize="small" color="action" />
                                    <Typography variant="body2" color="textSecondary">
                                        000
                                    </Typography>
                                </Box>
                            </Box>

                            <Typography variant="body2" color="textSecondary">10 MAR 2025</Typography>

                            {/* Additional Attributes Section */}
                            {metadata.additionalAttributes && Object.keys(metadata.additionalAttributes).length > 0 && (
                                <Box sx={{ mt: 2 }}>
                                    {Object.entries(metadata.additionalAttributes).map(([key, value], index) => (
                                        <Box key={index} sx={{ display: "flex", flexDirection: "column", mt: 2 }}>
                                            <Typography variant="subtitle2" fontWeight="bold">
                                                {key}
                                            </Typography>
                                            <Typography variant="body2" color="textSecondary" sx={{ mt: 0.5 }}>
                                                {value}
                                            </Typography>
                                        </Box>
                                    ))}
                                </Box>

                            )}
                            <CardContent sx={{ padding: 0, marginTop: "1rem" }}>
                                <Typography variant="body2" color="textPrimary" sx={{ lineHeight: 1.6 }}>
                                    {metadata.file_summary}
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
                        mb: 2,
                        display: { xs: "none", sm: "none", md: "block" }
                    }}
                />
                <Box
                    sx={{
                        width: "100%",
                        display: 'flex',
                        justifyContent: 'flex-end',
                        gap: 2
                    }}
                >
                    <Button
                        variant="outline"
                        sx={{
                            borderRadius: "8px",
                            color: "#A30D11",
                            border: '2px solid #A30D11',
                            "&:hover": {
                                backgroundColor: "#A30D11",
                                color: '#fff'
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
            <LoadingOverlay loading={loading} />
            <ResponseDialog
                open={dialogOpen}
                onClose={() => setDialogOpen(false)}
                message={dialogMessage}
                type={dialogType}
            />
        </Container>
    )
};

export default EditMetaData;
