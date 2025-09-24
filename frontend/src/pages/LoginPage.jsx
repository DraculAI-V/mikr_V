import React, { useState } from "react";
import { Box, TextField, Button, Typography, Checkbox, FormControlLabel, IconButton } from "@mui/material";
import { Link } from "react-router-dom";
import VisibilityOffIcon from "@mui/icons-material/VisibilityOff";
import CheckBoxIcon from "@mui/icons-material/CheckBox";
import CheckBoxOutlineBlankIcon from "@mui/icons-material/CheckBoxOutlineBlank";
import tree from "../assets/images/1031 1.png"
import { useDispatch, useSelector } from "react-redux";
import { loginSuccess } from "../redux/authSlice";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import { updateCredentials } from "../redux/authSlice";
import { handleLogin } from "../apiServices/authentication";
import VisibilityIcon from "@mui/icons-material/Visibility";

const LoginPage = () => {
    const dispatch = useDispatch();
    const navigate = useNavigate();
    const storedEmail = useSelector((state) => state.auth.email); // Get stored email



    const { email, password, rememberMe, error } = useSelector((state) => state.auth);

    const [showPassword, setShowPassword] = React.useState(false);


    return (
        <Box
            sx={{
                display: "grid",
                gridTemplateColumns: { xs: "1fr", md: "1fr 1fr" }, // Two columns on large, single column on small
                width: "100vw", // Full width
                height: "100vh", // Full viewport height
                boxSizing: "border-box", // Ensures padding doesn't add overflow
                overflow: "hidden", // Prevents scrolling issues
            }}
        >
            <Box
                display="flex"
                flexDirection="column"
                alignItems="center"
                gap={4}
                px={{ xs: 3, md: 15 }}
                py={{ xs: 10, md: 22.5 }}
                bgcolor="white"
                height="100vh"
            >
                {/* Logo + Header */}
                <Box display="flex" flexDirection="column" alignItems="center" gap={2}>
                    <Typography
                        variant="h4"
                        fontWeight="bold"
                        sx={{
                            background: "linear-gradient(91deg, #0AA993 0.09%, #005F73 99.42%)",
                            WebkitBackgroundClip: "text",
                            WebkitTextFillColor: "transparent",
                            textAlign: "center",

                        }}
                    >
                        <span style={{ color: "black", fontFamily: "Manrope-Regular, Helvetica" }}>MIK </span>
                        <span style={{ fontFamily: "Manrope-Regular, Helvetica", color: "black" }}>
                            REPOSITORY
                        </span>
                    </Typography>
                    {error && <Typography color="error">{error}</Typography>}
                    <Typography
                        variant="body2"
                        color="textSecondary"
                        textAlign="center"
                        width={{ xs: "90%", md: 400 }}
                    >
                        Enter your registered email and password to access your MIK repository account
                    </Typography>
                </Box>

                {/* Input Fields */}
                <Box display="flex" flexDirection="column" alignItems="center" gap={2}>
                    {/* <TextField
                        fullWidth
                        variant="outlined"
                        placeholder="Email"
                        value={storedEmail ? storedEmail : email}
                        onChange={(e) => dispatch(updateCredentials({ email: e.target.value, password, rememberMe }))}
                        type="email"
                        sx={{ width: { xs: "90%", md: 400 } }}
                    /> */}
                    {/* <Box display="flex" alignItems="center" width={{ xs: "90%", md: 400 }}>
                        <TextField
                            fullWidth
                            variant="outlined"
                            placeholder="Password"
                            type={showPassword ? "text" : "password"}
                            value={password}
                            onChange={(e) => dispatch(updateCredentials({ email, password: e.target.value, rememberMe }))}
                            InputProps={{
                                endAdornment: (
                                    <IconButton onClick={() => setShowPassword(!showPassword)}>
                                        {showPassword ? <VisibilityIcon /> : <VisibilityOffIcon />}
                                    </IconButton>
                                ),
                            }}
                        />
                    </Box> */}



                </Box>

                {/* Login Button */}
                <Box
                    component="form"
                    onSubmit={(e) => {
                        e.preventDefault(); // Prevent full page reload
                        handleLogin(dispatch, email, password, rememberMe, navigate); // Trigger login on Enter
                    }}
                    display="flex"
                    flexDirection="column"
                    alignItems="center"
                    gap={1}>
                    <TextField
                        fullWidth
                        variant="outlined"
                        placeholder="Email"
                        value={storedEmail ? storedEmail : email}
                        onChange={(e) => dispatch(updateCredentials({ email: e.target.value, password, rememberMe }))}
                        type="text"
                        sx={{ width: { xs: "90%", md: 400 } }}
                    />
                    <Box display="flex" alignItems="center" width={{ xs: "90%", md: 400 }}>
                        <TextField
                            fullWidth
                            variant="outlined"
                            placeholder="Password"
                            type={showPassword ? "text" : "password"}
                            value={password}
                            onChange={(e) => dispatch(updateCredentials({ email, password: e.target.value, rememberMe }))}
                            InputProps={{
                                endAdornment: (
                                    <IconButton onClick={() => setShowPassword(!showPassword)}>
                                        {showPassword ? <VisibilityIcon /> : <VisibilityOffIcon />}
                                    </IconButton>
                                ),
                            }}
                        />
                    </Box>
                    {/* Remember Me & Forgot Password */}
                    <Box display="flex" justifyContent="space-between" width={{ xs: "90%", md: 400 }}>
                        <FormControlLabel
                            control={
                                <Checkbox
                                    icon={<CheckBoxOutlineBlankIcon sx={{ color: "#005F73" }} />}
                                    checkedIcon={<CheckBoxIcon sx={{ color: "#005F73" }} />}
                                    name="rememberMe"
                                    checked={rememberMe}
                                    onChange={(e) => dispatch(updateCredentials({ email, password, rememberMe: e.target.checked }))}
                                />
                            }
                            label={
                                <Typography sx={{ color: "#005F73" }}>
                                    Remember me
                                </Typography>
                            }
                        />
                        <Link component={Link} to="/ForgotPasswordPage" sx={{ color: "#005F73", textDecoration: "none", "&:hover": { textDecoration: "underline" } }}>
                            Forgot Password?
                        </Link>
                    </Box>

                    <Button
                        type="submit" // Important for Enter key to work!

                        // onClick={() => handleLogin(dispatch, email, password, rememberMe, navigate)}
                        variant="contained"
                        sx={{
                            width: { xs: "90%", md: 400 },
                            height: 50,
                            bgcolor: "#005F73",
                            borderRadius: "8px",
                            "&:hover": { bgcolor: "#178A9C" } // Slightly lighter color on hover
                        }}
                    >
                        Log in
                    </Button>
                    <Typography variant="body2">
                        New here?{" "}
                        <Link sx={{ color: "#005F73", textDecoration: "none", "&:hover": { textDecoration: "underline" } }}
                            component={Link}
                            to="/RegistrationPage">
                            Register Now!
                        </Link>
                    </Typography>
                </Box>


                {/* Terms & Privacy */}
                <Box width={{ xs: "90%", md: 400 }} textAlign="center">
                    <Typography variant="body2" color="textSecondary">
                        By signing in, you accept the{" "}
                        <Link href="#" underline="hover">
                            Terms & Services
                        </Link>{" "}
                        and acknowledge our{" "}
                        <Link href="#" underline="hover">
                            Privacy Policy
                        </Link>
                    </Typography>
                </Box>
            </Box>


            <Box
                sx={{
                    display: { xs: "none", md: "flex" },
                    flexDirection: "column",
                    justifyContent: "space-between",
                    alignItems: "center",
                    bgcolor: "#005F73",
                    color: "white",
                    textAlign: "center",
                    padding: { xs: 2, md: 4 },
                    width: "100%",
                    height: "100vh",
                    overflow: "hidden",
                }}
            >
                {/* Text Section */}

                <Box
                    sx={{
                        flexGrow: 1,
                        display: "flex",
                        flexDirection: "column",
                        justifyContent: "center",
                        alignItems: "center",
                        paddingTop: "10vh",
                    }}
                >
                    <Typography variant="h4" sx={{ whiteSpace: "nowrap" }}>
                        Welcome Back to the
                    </Typography>
                    <Typography fontWeight="bold" sx={{ fontSize: "2.5rem" }}>
                        Maritime Interactive Knowledge Repository
                    </Typography>
                    <Typography variant="body1" sx={{ mt: 1, opacity: 0.8 }}>
                        Secure Access to Intelligent Document Search & Management
                    </Typography>
                </Box>

                {/* Image Section */}
                <Box
                    component="img"
                    src={tree} // Replace with actual image path
                    alt="Tree Illustration"
                    sx={{
                        width: { xs: "70%", md: "60%" },
                        maxWidth: "50em",
                        objectFit: "contain",
                        marginBottom: 0,
                    }}
                />
            </Box>

        </Box>


    );
};

export default LoginPage;
