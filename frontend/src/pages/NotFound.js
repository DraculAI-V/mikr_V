import React from "react";
import { Button, Typography, Container, Box } from "@mui/material";
import { useNavigate } from "react-router-dom";

const NotFound = () => {
  const navigate = useNavigate();

  return (
    <Container maxWidth="sm">
      <Box
        display="flex"
        flexDirection="column"
        justifyContent="center"
        alignItems="center"
        height="100vh"
        textAlign="center"
      >
        <Typography variant="h3" color="textPrimary" gutterBottom>
          404 - Page Not Found
        </Typography>
        <Typography variant="body1" color="textSecondary" mb={3}>
          The page you are looking for doesn't exist.
        </Typography>
        <Button variant="outlined" onClick={() => navigate("/dashboard")}>
          Back to Home
        </Button>
      </Box>
    </Container>
  );
};

export default NotFound;
