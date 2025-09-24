import React, { useState } from "react";
import {
    Box,
    TextField,
    Button,
    Typography,
    FormControl,
    InputAdornment,
    InputLabel,
    Link,
    MenuItem,
    Select,
    IconButton,
    Slide
} from "@mui/material";
import { Link as routerLink } from "react-router-dom"
import ArrowDropDownIcon from "@mui/icons-material/ArrowDropDown";
import VisibilityOffIcon from "@mui/icons-material/VisibilityOff";
import tree from "../assets/images/knwledgetree.png";
import { useDispatch, useSelector } from "react-redux";
import { registerStart, registerSuccess, registerFailure } from "../redux/registrationSlice";
import { handleRegistration } from "../apiServices/authentication";
import RegistrationDialog from "../features/dialogBoxes/registrationDialog"
import VisibilityIcon from "@mui/icons-material/Visibility";


const RegistrationPage = () => {

    const dispatch = useDispatch();
    const { userDetails, loading, error, success } = useSelector((state) => state.registration);
    const [dialogOpen, setDialogOpen] = useState(false);
    const [formData, setFormData] = useState({
        "fullname": "",
        "email": "",
        "organization": "",
        "designation": "",
        "password": "",
        "confirm_password": "",
        "security_question": "",
        "security_answer": "",
    });

    const [showPassword, setShowPassword] = useState(false);
    const [showConfirmPassword, setShowConfirmPassword] = useState(false);

    const handleChange = (e) => {
        console.log("formData", formData)
        setFormData({ ...formData, [e.target.name]: e.target.value });
    };

    const handleSubmit = (e) => {
        e.preventDefault();
        dispatch(handleRegistration(formData)); // Dispatching the entire formData object
    };

    const securityQuestions = [
        "What is your mother's maiden name?",
        "What was the name of your first pet?",
        "What was the model of your first car?",
        "What city were you born in?",
        "What is your favorite book?",
    ];

    return (
        <Box
            sx={{
                display: "grid",
                gridTemplateColumns: { xs: "1fr", md: "1fr 1fr" },
                width: "100vw",
                height: "100vh",
                boxSizing: "border-box",
                overflow: "hidden",
            }}
        >
            {/* Left Section (Form) */}
            <Box
                sx={{
                    display: "flex",
                    flexDirection: "column",
                    justifyContent: "center",
                    alignItems: "center",
                    width: "100%",
                    minHeight: "100vh",
                    mb: 4,
                }}
            >
                {/* Title */}
                <Box sx={{ textAlign: "center", mb: 2 }}>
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
                    <Typography variant="body1" color="textSecondary" sx={{ mt: 1 }}>
                        Fill in your details, submit your request, and wait for admin approval.
                    </Typography>
                </Box>
                {success && (
                    <Typography
                        variant="body1"
                        sx={{
                            mb: 2,
                            color: "green",
                            textAlign: "center",
                            fontWeight: "bold",
                        }}
                    >
                        Registration successful! You can now log in.
                    </Typography>
                )}

                {/* Form Container */}
                <Box
                    component="form"
                    onSubmit={handleSubmit}
                    sx={{
                        width: "90%",
                        maxWidth: "400px",
                        bgcolor: "white",
                        p: 3,
                        display: "flex",
                        flexDirection: "column",
                        gap: 2,
                    }}
                >
                    <TextField label="Full Name" name="fullname" value={formData.fullname} onChange={handleChange} fullWidth size="small" required />
                    <TextField label="Email" name="email" value={formData.email} onChange={handleChange} fullWidth size="small" type="email" required />
                    <TextField label="Organisation Name" name="organization" value={formData.organization} onChange={handleChange} fullWidth size="small" required />

                    {/* Designation Dropdown */}
                    <FormControl fullWidth size="small">
                        <InputLabel>Select your Designation</InputLabel>
                        <Select name="designation" value={formData.designation} onChange={handleChange} IconComponent={ArrowDropDownIcon} required>
                            <MenuItem value="Engineer">Engineer</MenuItem>
                            <MenuItem value="Manager">Manager</MenuItem>
                            <MenuItem value="Administrator">Administrator</MenuItem>
                        </Select>
                    </FormControl>

                    {/* Password Field */}
                    <TextField
                        label="Password"
                        name="password"
                        type={showPassword ? "text" : "password"}
                        value={formData.password}
                        onChange={handleChange}
                        fullWidth
                        size="small"
                        required
                        InputProps={{
                            endAdornment: (
                                <InputAdornment position="end">
                                    <IconButton onClick={() => setShowPassword(!showPassword)}>
                                        {showPassword ? <VisibilityIcon /> : <VisibilityOffIcon />}
                                    </IconButton>
                                </InputAdornment>
                            ),
                        }}
                    />

                    {/* Confirm Password Field */}
                    <TextField
                        label="Confirm Password"
                        name="confirm_password"
                        type={showConfirmPassword ? "text" : "password"}
                        value={formData.confirm_password}
                        onChange={handleChange}
                        fullWidth
                        size="small"
                        required
                        InputProps={{
                            endAdornment: (
                                <InputAdornment position="end">
                                    <IconButton onClick={() => setShowConfirmPassword(!showConfirmPassword)}>
                                        {showPassword ? <VisibilityIcon /> : <VisibilityOffIcon />}
                                    </IconButton>
                                </InputAdornment>
                            ),
                        }}
                    />

                    {/* Security Question Dropdown */}
                    <FormControl fullWidth size="small">
                        <InputLabel>Select your Security Question</InputLabel>
                        <Select name="security_question" value={formData.security_question} onChange={handleChange} IconComponent={ArrowDropDownIcon} required>
                            {securityQuestions.map((question, index) => (
                                <MenuItem key={index} value={question}>
                                    {question}
                                </MenuItem>
                            ))}
                        </Select>
                    </FormControl>
                    <TextField label="Security Answer" name="security_answer" value={formData.security_answer} onChange={handleChange} fullWidth size="small" required />

                    {/* Submit Button */}
                    <Button
                        type="submit"
                        variant="contained"
                        fullWidth
                        disabled={loading}
                        sx={{
                            px: 3,
                            py: 1.2,
                            color: "white",
                            bgcolor: "#005F73",
                            borderRadius: "8px",
                            fontWeight: "bold",
                            textTransform: "none",
                            "&:hover": { bgcolor: "#178A9C" },
                        }}
                    >
                        {loading ? "Registering..." : "Request Access"}
                    </Button>

                    {/* Login Link */}
                    <Typography variant="body2" sx={{ mt: 2, textAlign: "center" }}>
                        Already have an account? <Link component={routerLink}
                            // to="/" underline="hover" color="primary">Login Here</Link>
                            to="/dashboard" underline="hover" color="primary">Login Here</Link>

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
            </Box >

            {/* Right Section (Image & Info) */}
            < Box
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
                }}
            >
                {/* Text Section */}
                < Box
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
                        Create your new
                    </Typography>
                    <Typography fontWeight="bold" sx={{ fontSize: "2.5rem" }}>
                        Maritime Interactive Knowledge Repository Account
                    </Typography>
                    <Typography variant="body1" sx={{ mt: 1, opacity: 0.8 }}>
                        Get Access to AI-Powered Document Insights & Search
                    </Typography>
                </Box >

                {/* Image Section */}
                < Box
                    component="img"
                    src={tree}
                    alt="Element"
                    sx={{ width: "60%", maxWidth: "50em", objectFit: "contain" }}
                />
            </Box >
            <Slide in={dialogOpen} direction="down" mountOnEnter unmountOnExit>
                <RegistrationDialog open={dialogOpen} onClose={() => setDialogOpen(false)} />
            </Slide>
        </Box >
    );
};

export default RegistrationPage;
