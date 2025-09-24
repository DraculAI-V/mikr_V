import { Button, Typography, Container, Box } from "@mui/material";
import { useNavigate } from "react-router-dom";
import { useDispatch, useSelector } from "react-redux";
import React, { useState, useEffect } from "react";
import { logout } from "../redux/authSlice";
import { resetChatState } from "../redux/chatSlice";
import { persistor, store } from "../../src/redux/store";

const SessionExpired = () => {
  const navigate = useNavigate();
  const dispatch = useDispatch();

  useEffect(() => {
    
    dispatch(resetChatState());
    persistor.purge();
    persistor.flush();

  }, [dispatch]);

  const handleLoginRedirect = () => {
    navigate("/dashboard"); //instead of this call logout api
  };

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
        <Typography variant="h3" color="error" gutterBottom>
          Session Expired
        </Typography>
        <Typography variant="body1" color="textSecondary" mb={3}>
          Your session has expired . Please log in again.
        </Typography>
        <Button
          variant="contained"
          color="primary"
          onClick={handleLoginRedirect}
        >
          Go to Login
        </Button>
      </Box>
    </Container>
  );
};

export default SessionExpired;
