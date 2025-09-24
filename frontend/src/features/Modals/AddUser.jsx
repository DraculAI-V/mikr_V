import React, { useState } from "react";
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Button,
  Radio,
  RadioGroup,
  FormControlLabel,
  FormControl,
  Typography,
  Select,
  MenuItem,
  IconButton,
  Box
} from "@mui/material";
import CloseIcon from "@mui/icons-material/Close";

const AddUserModal = ({ open, handleClose }) => {
  const [role, setRole] = useState("admin");

  return (
    <Dialog
      open={open}
      onClose={handleClose}
      fullWidth
      maxWidth="sm"
      sx={{
        ".MuiPaper-root": {
          borderRadius: "16px", // Curved border
        },
      }}
    >
      <Box display="flex" alignItems="center" justifyContent="space-between" sx={{ bgcolor: "#E0E0E0", p: 1, borderTopLeftRadius: "16px", borderTopRightRadius: "16px" }}>
        <DialogTitle sx={{ fontWeight: "bold", m: 0, p: 0 }}>Add user</DialogTitle>
        <IconButton onClick={handleClose} sx={{ p: 0 }}>
          <CloseIcon />
        </IconButton>
      </Box>
      
      <DialogContent sx={{ pt: 3 }}>
        <div style={{ display: "flex", gap: "16px", marginBottom: "16px" }}>
          <TextField fullWidth label="Enter name" variant="outlined" />
          <TextField fullWidth label="Enter email address" variant="outlined" />
        </div>
        <div style={{ display: "flex", gap: "16px", marginBottom: "16px" }}>
          <TextField fullWidth label="Organization Name" variant="outlined" />
          <Select fullWidth displayEmpty>
            <MenuItem value="" disabled>
              Select your Designation
            </MenuItem>
            <MenuItem value="Manager">Manager</MenuItem>
            <MenuItem value="Developer">Developer</MenuItem>
            <MenuItem value="Analyst">Analyst</MenuItem>
          </Select>
        </div>
        <Typography variant="subtitle1" fontWeight="bold" gutterBottom>
          Role
        </Typography>
        <FormControl component="fieldset">
          <RadioGroup value={role} onChange={(e) => setRole(e.target.value)}>
            <FormControlLabel
              value="admin"
              control={<Radio sx={{ color: "#00bfa5", '&.Mui-checked': { color: "#00bfa5" } }} />}
              label={
                <div>
                  <Typography fontWeight="bold">Admin</Typography>
                  <Typography variant="body2" color="textSecondary">
                    Search queries, Bookmark, Document repository, User requests,
                    Active users, Upload documents, Edit meta data.
                  </Typography>
                </div>
              }
            />
            <FormControlLabel
              value="editor"
              control={<Radio sx={{ color: "#00bfa5", '&.Mui-checked': { color: "#00bfa5" } }} />}
              label={
                <div>
                  <Typography fontWeight="bold">Editor</Typography>
                  <Typography variant="body2" color="textSecondary">
                    Search queries, Bookmark, Document repository, Upload
                    documents, Edit meta data.
                  </Typography>
                </div>
              }
            />
            <FormControlLabel
              value="viewer"
              control={<Radio sx={{ color: "#00bfa5", '&.Mui-checked': { color: "#00bfa5" } }} />}
              label={
                <div>
                  <Typography fontWeight="bold">Viewer</Typography>
                  <Typography variant="body2" color="textSecondary">
                    Search queries, Bookmark
                  </Typography>
                </div>
              }
            />
          </RadioGroup>
        </FormControl>
        <TextField
          fullWidth
          multiline
          rows={3}
          variant="outlined"
          placeholder="Custom message"
          sx={{ mt: 2 }}
        />
      </DialogContent>
      <DialogActions sx={{ p: 2, borderBottomLeftRadius: "16px", borderBottomRightRadius: "16px" }}>
        <Button onClick={handleClose} variant="outlined" color="error" sx={{ borderRadius: "8px" }}>
          Cancel
        </Button>
        <Button variant="contained" sx={{ borderRadius: "8px" , backgroundColor: "#00bfa5" }}>
          Send invite
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default AddUserModal;
