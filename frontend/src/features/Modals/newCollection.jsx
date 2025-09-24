import { useState } from "react";
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Button,
  IconButton,
  Stack,
  Box,
} from "@mui/material";
import CloseIcon from "@mui/icons-material/Close";

export default function CreateCollectionModal({ open, onClose }) {
  const [collectionName, setCollectionName] = useState("");
  const [description, setDescription] = useState("");

  return (
    <Dialog
      open={open}
      onClose={onClose}
      fullWidth
      maxWidth="sm"
      sx={{ ".MuiPaper-root": { borderRadius: "16px" } }}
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
          Create new collection
        </DialogTitle>
        <IconButton onClick={onClose} sx={{ color: "white" }}>
          <CloseIcon />
        </IconButton>
      </Box>

      {/* Inputs */}
      <DialogContent sx={{ pt: 3 }}>
        <Stack spacing={2}>
          <TextField
            fullWidth
            label="Enter collection name"
            variant="outlined"
            value={collectionName}
            onChange={(e) => setCollectionName(e.target.value)}
          />
          <TextField
            fullWidth
            label="Description (optional)"
            variant="outlined"
            multiline
            rows={3}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />
        </Stack>
      </DialogContent>

      {/* Footer Buttons */}
      <DialogActions sx={{ p: 2, borderBottomLeftRadius: "16px", borderBottomRightRadius: "16px" }}>
        <Button
          onClick={onClose}
          variant="outlined"
          sx={{
            borderRadius: "8px",
            borderColor: "red",
            color: "red",
            textTransform: "none",
          }}
        >
          Cancel
        </Button>
        <Button
          variant="contained"
          sx={{
            borderRadius: "8px",
            bgcolor: "#005F60",
            "&:hover": { bgcolor: "#004C4D" },
            textTransform: "none",
          }}
        >
          Create collection
        </Button>
      </DialogActions>
    </Dialog>
  );
}
