import { useState } from "react";
import {
    Dialog,
    DialogTitle,
    DialogContent,
    DialogActions,
    TextField,
    Button,
    IconButton,
    Card,
    CardContent,
    Stack,
    Chip,
    Box,
    Typography
} from "@mui/material";
import CloseIcon from "@mui/icons-material/Close";
import FilterListIcon from "@mui/icons-material/FilterList";

const collections = [
    { id: 1, title: "Collection heading", description: "Lorem ipsum dolor sit amet, consectetur adipiscing elit.", queries: 10, lastUpdated: "10 APR 2025" },
    { id: 2, title: "Collection heading", description: "Lorem ipsum dolor sit amet, consectetur adipiscing elit.", queries: 10, lastUpdated: "10 APR 2025" },
    { id: 3, title: "Collection heading", description: "Lorem ipsum dolor sit amet, consectetur adipiscing elit.", queries: 10, lastUpdated: "10 APR 2025" },
];

export default function CollectionModal({ open, onClose , onOpenCreate }) {
    const [search, setSearch] = useState("");
    const [selectedId, setSelectedId] = useState(null); // Track selected collection

    return (
        <Dialog
            open={open}
            onClose={onClose}
            fullWidth
            maxWidth="sm"
            sx={{
                ".MuiPaper-root": {
                    borderRadius: "16px", // Curved border
                },
            }}
        >
            {/* Header */}
            <Box
                display="flex"
                alignItems="center"
                justifyContent="space-between"
                sx={{
                    bgcolor: "#005F60",
                    color: "white",
                    p: 1.5,
                    borderTopLeftRadius: "16px",
                    borderTopRightRadius: "16px",
                }}
            >
                <DialogTitle sx={{ fontWeight: "bold", color: "white", m: 0, p: 0 }}>
                    Add this MIKR answer to the collection
                </DialogTitle>
                <IconButton onClick={onClose} sx={{ color: "white" }}>
                    <CloseIcon />
                </IconButton>
            </Box>

            {/* Search Bar */}
            <DialogContent sx={{ pt: 3 }}>
                <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 2 }}>
                    <TextField
                        fullWidth
                        variant="outlined"
                        placeholder="Search collection..."
                        value={search}
                        onChange={(e) => setSearch(e.target.value)}
                    />
                    <IconButton>
                        <FilterListIcon />
                    </IconButton>
                </Stack>

                {/* Collection List */}
                <Stack spacing={1}>
                    {collections.map((collection) => (
                        <Card
                            key={collection.id}
                            variant="outlined"
                            onClick={() => setSelectedId(collection.id)}
                            sx={{
                                cursor: "pointer",
                                transition: "all 0.3s ease",
                                border: selectedId === collection.id ? "2px solid #005F60" : "1px solid #ddd",
                                boxShadow: selectedId === collection.id ? "0px 4px 12px rgba(0, 95, 96, 0.4)" : "none",
                                transform: selectedId === collection.id ? "translateY(-2px)" : "none",
                                borderRadius: "8px",
                            }}
                        >
                            <CardContent>
                                <Stack direction="row" justifyContent="space-between" alignItems="center">
                                    <Box>
                                        <Typography fontWeight="bold">{collection.title}</Typography>
                                        <Typography variant="body2" color="text.secondary">
                                            {collection.description}
                                        </Typography>
                                        <Typography variant="caption" color="text.secondary">
                                            Last updated: {collection.lastUpdated}
                                        </Typography>
                                    </Box>
                                    <Chip
                                        label={`${collection.queries} Queries`}
                                        variant="outlined"
                                        sx={{
                                            bgcolor: selectedId === collection.id ? "#E0F2F1" : "transparent",
                                            borderColor: selectedId === collection.id ? "#005F60" : "default",
                                            color: selectedId === collection.id ? "#005F60" : "default",
                                        }}
                                    />
                                </Stack>
                            </CardContent>
                        </Card>
                    ))}
                </Stack>
            </DialogContent>

            {/* Footer Buttons */}
            <DialogActions
                sx={{
                    p: 2,
                    borderBottomLeftRadius: "16px",
                    borderBottomRightRadius: "16px",
                    display: "flex",
                    justifyContent: "space-between", // Ensures leftmost and rightmost alignment
                }}
            >
                <Button
                    variant="outlined"
                    onClick={() => {
                        onClose(); // Close CollectionModal
                        onOpenCreate(); // Open CreateCollectionModal
                      }}
                    sx={{
                        borderRadius: "8px",
                        borderColor: "#005F60",
                        color: "#005F60",
                    }}
                >
                    Create new collection
                </Button>
                <Button
                    variant="contained"
                    sx={{
                        borderRadius: "8px",
                        bgcolor: "#005F60",
                        "&:hover": { bgcolor: "#004C4D" },
                    }}
                >
                    Save
                </Button>
            </DialogActions>

        </Dialog>
    );
}
