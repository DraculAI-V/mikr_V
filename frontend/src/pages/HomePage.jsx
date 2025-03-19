import React, { useState, useEffect, useRef } from "react";
import {
    Box,
    Typography,
    TextField,
    FormControl,
    InputLabel,
    Select,
    MenuItem,
    IconButton,
    Card,
    CardContent,
    Container,
    Grid,
    Button
} from "@mui/material";
import AttachFileIcon from "@mui/icons-material/AttachFile";
import { useSpring, animated } from "react-spring";
import vector from "../assets/images/Vector.png";
import Navbar from "../components/Navbar";
import dayjs from "dayjs";
import { AdapterDayjs } from "@mui/x-date-pickers/AdapterDayjs";
import { LocalizationProvider } from "@mui/x-date-pickers/LocalizationProvider";
import { DatePicker } from "@mui/x-date-pickers/DatePicker";
import TrendingUpIcon from "@mui/icons-material/TrendingUp";
import Skeleton from '@mui/material/Skeleton';
import { useDispatch, useSelector } from "react-redux";
import { useMutation } from "@tanstack/react-query";
import FindInPageIcon from '@mui/icons-material/FindInPage';
import { fetchChatResponse } from "../api/chatService";
import { addMessage, updateLastMessage, updateSources, setLoading, setError, clearError, updateMessageStatus } from "../redux/chatSlice";
import { useQueryClient } from "@tanstack/react-query";
import ReactMarkdown from "react-markdown"
import WarningAmberIcon from "@mui/icons-material/WarningAmber";
import rewrite from "../assets/images/rewrite.png"
import bookmark from "../assets/images/bookmark.png"
import export1 from "../assets/images/export.png"
import copy from "../assets/images/copy.png"



const HomePage = () => {

    const lastMessageRef = useRef(null);
    const chatContainerRef = useRef(null);
    const [isAtBottom, setIsAtBottom] = useState(true);
    const [userInterruptedScroll, setUserInterruptedScroll] = useState(false);

    const queryClient = useQueryClient();

    const [query, setQuery] = useState("");
    const dispatch = useDispatch();
    const chatHistory = useSelector((state) => state.chat.chatHistory);
    const error = useSelector((state) => state.chat.error);
    const loading = useSelector((state) => state.chat.loading);  // ✅ Get loading from Redux
    // const streamOver = useSelector((state) => state.chat.stream)

    useEffect(() => {
        console.log("Redux State:", chatHistory);
    }, [chatHistory]); // Logs state changes


    // const [chatHistory, setChatHistory] = useState([
    //     {
    //         text: "What are the latest advancements in AI?",
    //         sender: "user",
    //         response:
    //             "AI is progressing rapidly, with advancements in large language models, autonomous systems, and AI-powered creativity tools.",
    //         sources: [{ title: "AI Trends 2025", url: "#" }, { title: "Future of AI", url: "#" }, { title: "Future of AI", url: "#" }],
    //     },


    // ]);
    const [showChat, setShowChat] = useState(false);
    // const [showChat, setShowChat] = useState(chatHistory.length > 0);
    // useEffect(() => {
    //     console.log("Query Client:", queryClient);
    // },[])
    useEffect(() => {
        if (chatContainerRef.current) {
            chatContainerRef.current.scrollTop = chatContainerRef.current.scrollHeight;
        }
    }, [chatHistory]);

    const slideAnimation = useSpring({
        transform: showChat ? `translateY(-0.5em)` : "translateY(0em)",
        config: { mass: 1, tension: 120, friction: 26 },
        position: showChat ? "absolute" : null, // Fix it to the bottom
        bottom: showChat ? 0 : null, // Ensure it's at the bottom
        marginBottom: showChat ? "0.5em" : null,
        width: showChat ? '100%' : null,
        maxWidth: showChat ? '52em' : null

    });


    const mutation = useMutation({
        mutationFn: (question) => {
            dispatch(setLoading(true));
            return new Promise((resolve, reject) => {
                fetchChatResponse(question, (data) => {
                    if (data.status === "streaming") {
                        dispatch(setLoading(false));

                        if (data.source) {
                            dispatch(updateSources(
                                Object.keys(data.source).map((fileName) => ({
                                    title: fileName,
                                    url: "#"
                                }))
                            ));
                        } else if (data.answer) {
                            dispatch(updateLastMessage(data.answer)); // ✅ Streaming update to Redux
                        }
                    } else if (data.status === "complete") {
                        dispatch(updateMessageStatus("completed")); // ✅ Update message status to "completed"
                        resolve();
                    }
                }).catch((error) => {
                    reject(error);
                });
            }).finally(() => {
                dispatch(setLoading(false));
            });
        },
        onError: () => {
            dispatch(setLoading(false));

            // ✅ Update the last message instead of adding a new one
            dispatch(updateLastMessage("⚠️ Error: Something went wrong. Please try again later."));
        },
    });





    // Function to handle user input
    const handleUserQuery = (userInput) => {
        dispatch(addMessage({ text: userInput, type: "user" }));
        dispatch(addMessage({ text: "", type: "bot" })); // Placeholder for bot message
        mutation.mutate(userInput);
    };


    const handleSendMessage = () => {
        if (!query.trim()) return;

        setShowChat(true);

        // Dispatch loading and clear previous errors
        dispatch(setLoading(true));
        dispatch(clearError());

        // Create a new message object
        const newMessage = {
            query: query,
            sender: "user",
            response: "",  // Placeholder for response
            sources: [],
        };

        // Add the message to chat history
        dispatch(addMessage(newMessage));

        // Trigger API Call for Streaming Response
        mutation.mutate(query);

        // Clear input field
        setQuery("");
    };



    return (
        <Container
            maxWidth="xl"
            sx={{
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                position: "relative",
                padding: { xs: "1.5rem", md: "2rem" }, // Adjust padding based on screen size
                backgroundColor: "white",
                height: "100%", // Full viewport height
            }}
        >
            <Navbar />

            <Box
                sx={{
                    width: "100%",
                    maxWidth: "60em", // Ensures content doesn’t stretch too wide on large screens
                    display: "flex",
                    flexDirection: "column",
                    alignItems: "center",
                    flex: 1, // Ensures it takes up the remaining space
                    overflow: 'hidden'
                }}
            >
                {!showChat && (

                    <Typography
                        variant="h4"
                        sx={{
                            mb: 3,
                            textAlign: "center",
                            mt: { xs: 5, md: 8 }, // Adjusts margin dynamically
                        }}
                    >
                        Find the Information You Need –{" "}
                        <span style={{ color: "#00a69c" }}>Smart & Fast!</span>
                    </Typography>
                )}

                {/* Chat Area */}
                {showChat && (
                    <Box
                        ref={chatContainerRef}
                        sx={{
                            width: "100%",
                            maxWidth: "50em",
                            p: 1,
                            backgroundColor: "#fff",
                            display: "flex",
                            flexDirection: "column",
                            flex: 1, // Ensures it takes up the remaining space dynamically
                            overflowY: "auto", // Enables scrolling if messages overflow
                            maxHeight: showChat ? "calc(100vh - 20em)" : "auto",
                            /* Hide scrollbar */
                            scrollbarWidth: "none", // Firefox
                            "&::-webkit-scrollbar": {
                                display: "none", // Chrome, Safari, Edge
                            },
                        }}
                    >
                        {chatHistory.map((message, index) => {
                            const isLatestMessage = index === chatHistory.length - 1; // ✅ Check if it's the latest message

                            return (
                                <Box key={index} sx={{ width: "100%", mb: 2 }}>
                                    {/* User Query */}
                                    <Typography variant="h5" sx={{ fontWeight: "bold", mb: 1 }}>
                                        {message.query}
                                    </Typography>

                                    {/* 🔴 Show Error Message Only for Latest Message if Error Exists */}
                                    {isLatestMessage && message.response.includes("⚠️ Error") && (
                                        <Box
                                            sx={{
                                                backgroundColor: "#FFEBEE", // Light red background
                                                border: "2px solid #D32F2F", // Red border
                                                borderRadius: "8px",
                                                p: 2,
                                                mt: 1,
                                                display: "flex",
                                                alignItems: "center",
                                                gap: 1,
                                            }}
                                        >

                                            <Typography variant="body1" sx={{ color: "#D32F2F", fontWeight: "bold" }}>
                                                {message.response}
                                            </Typography>
                                        </Box>
                                    )}

                                    {/* ✅ Show Source Section Only if Available or for Latest Loading Message */}
                                    {(message.sources?.length > 0 || (isLatestMessage && loading)) && (
                                        <Box
                                            sx={{
                                                width: "98%",
                                                display: "flex",
                                                justifyContent: "space-between",
                                                alignItems: "center",
                                                p: 2,
                                            }}
                                        >
                                            <Box
                                                sx={{
                                                    display: "flex",
                                                    alignItems: "center",
                                                    justifyContent: "center",
                                                    gap: 1,
                                                    px: 2,
                                                    py: 1,
                                                    backgroundColor: "#E0F7FA",
                                                    borderRadius: "0.5em",
                                                    width: "fit-content",
                                                }}
                                            >
                                                <Typography variant="body1" sx={{ color: "#00757C" }}>
                                                    Source Document
                                                </Typography>
                                                <FindInPageIcon sx={{ color: "#00757C" }} />
                                            </Box>

                                            <Typography variant="body1" sx={{ color: "#00757C" }}>
                                                +{message.sources?.length || "..."} Sources
                                            </Typography>
                                        </Box>
                                    )}

                                    {/* ✅ Source Document Cards (Only for Latest Message when loading) */}
                                    {(message.sources?.length > 0 || (isLatestMessage && loading)) && (
                                        <Box
                                            sx={{
                                                display: "flex",
                                                gap: 2,
                                                overflowX: "auto",
                                                mt: 1,
                                                py: 1,
                                                whiteSpace: "nowrap",
                                                scrollBehavior: "smooth",
                                                scrollbarWidth: "thin",
                                                scrollbarColor: "#aaa transparent",
                                                "&::-webkit-scrollbar": { height: "6px" },
                                                "&::-webkit-scrollbar-thumb": { backgroundColor: "#aaa", borderRadius: "4px" },
                                            }}
                                        >
                                            {isLatestMessage && loading
                                                ? [...Array(3)].map((_, idx) => (
                                                    <Skeleton key={idx} variant="rectangular" width={220} height={70} sx={{ borderRadius: 3 }} />
                                                ))
                                                : message.sources?.map((source, idx) => (
                                                    <Card
                                                        key={idx}
                                                        sx={{
                                                            display: "flex",
                                                            alignItems: "center",
                                                            minWidth: 220,
                                                            maxWidth: 260,
                                                            borderRadius: 3,
                                                            height: 70,
                                                            boxShadow: 1,
                                                            p: 1,
                                                            flex: "0 0 auto",
                                                        }}
                                                    >
                                                        <Box
                                                            sx={{
                                                                width: 50,
                                                                height: 50,
                                                                backgroundColor: "#C4C4C4",
                                                                borderRadius: "10px",
                                                                mr: 2,
                                                            }}
                                                        />
                                                        <CardContent sx={{ p: 0, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                                                            <Typography
                                                                variant="body1"
                                                                sx={{
                                                                    fontWeight: "bold",
                                                                    overflow: "hidden",
                                                                    textOverflow: "ellipsis",
                                                                    whiteSpace: "nowrap",
                                                                    maxWidth: "100%" // Ensure it respects the container width
                                                                }}
                                                            >
                                                                {source.title}
                                                            </Typography>
                                                        </CardContent>
                                                    </Card>
                                                ))}
                                        </Box>
                                    )}

                                    {/* Answer Section */}
                                    <Typography variant="body1" sx={{ color: "#00757C", mt: 2 }}>
                                        MIKR ANSWER
                                    </Typography>

                                    {/* ✅ Skeleton Loader ONLY for Latest Message */}
                                    {isLatestMessage && loading ? (
                                        <Box>
                                            <Skeleton variant="text" width="100%" height={20} />
                                            <Skeleton variant="text" width="100%" height={20} />
                                            <Skeleton variant="text" width="100%" height={20} />
                                            <Skeleton variant="text" width="100%" height={20} />
                                            <Skeleton variant="text" width="100%" height={20} />
                                        </Box>
                                    ) : (
                                        <Typography
                                            variant="body1"
                                            sx={{
                                                color: "black",
                                                wordBreak: "break-word",
                                            }}
                                        >
                                            <ReactMarkdown>{message.response}</ReactMarkdown>
                                        </Typography>

                                    )}
                                    {/* ✅ Buttons only when status is "completed" */}
                                    {message.status === "completed" && (
                                        <Box
                                            sx={{
                                                display: "flex",
                                                justifyContent: "space-between", // ✅ Push "Re-write" left & others right
                                                alignItems: "center",
                                                mt: 1,
                                                p: 1,
                                            }}
                                        >
                                            {/* 🔄 Re-write (Left Side) */}
                                            <IconButton
                                                sx={{
                                                    borderRadius: "8px",
                                                    padding: "6px 12px",
                                                    "&:hover": {
                                                        backgroundColor: "#f0f0f0", // Light grey hover effect
                                                    },
                                                }}
                                            >
                                                <img
                                                    src={rewrite}
                                                    alt="Re-write"
                                                    style={{ width: 20, height: 20, marginRight: 6 }}
                                                />
                                                <Typography variant="body2" sx={{ color: "gray" }}>Re-write</Typography>
                                            </IconButton>

                                            {/* Right-side Buttons in a Row */}
                                            <Box sx={{ display: "flex", gap: 1 }}>
                                                {/* 📋 Copy */}
                                                <IconButton
                                                    sx={{
                                                        borderRadius: "8px",
                                                        padding: "6px 12px",
                                                        "&:hover": {
                                                            backgroundColor: "#f0f0f0",
                                                        },
                                                    }}
                                                >
                                                    <img
                                                        src={copy}
                                                        alt="Copy"
                                                        style={{ width: 20, height: 20, marginRight: 6 }}
                                                    />
                                                    <Typography variant="body2" sx={{ color: "gray" }}>Copy</Typography>
                                                </IconButton>

                                                {/* 📂 Export */}
                                                <IconButton
                                                    sx={{
                                                        borderRadius: "8px",
                                                        padding: "6px 12px",
                                                        "&:hover": {
                                                            backgroundColor: "#f0f0f0",
                                                        },
                                                    }}
                                                >
                                                    <img
                                                        src={export1}
                                                        alt="Export"
                                                        style={{ width: 20, height: 20, marginRight: 6 }}
                                                    />
                                                    <Typography variant="body2" sx={{ color: "gray" }}>Export</Typography>
                                                </IconButton>

                                                {/* ⭐ Bookmark */}
                                                <IconButton
                                                    sx={{
                                                        borderRadius: "8px",
                                                        padding: "6px 12px",
                                                        "&:hover": {
                                                            backgroundColor: "#f0f0f0",
                                                        },
                                                    }}
                                                >
                                                    <img
                                                        src={bookmark}
                                                        alt="Bookmark"
                                                        style={{ width: 20, height: 20, marginRight: 6 }}
                                                    />
                                                    <Typography variant="body2" sx={{ color: "gray" }}>Bookmark</Typography>
                                                </IconButton>
                                            </Box>
                                        </Box>
                                    )}



                                </Box>
                            );
                        })}


                    </Box>
                )}

                {/* Search Box */}
                <Box
                    sx={{
                        width: "100%",
                        maxWidth: "50em",
                        display: "flex",
                        justifyContent: "center", // Ensures alignment
                    }}
                >
                    <animated.div style={{ width: "100%", ...slideAnimation }}>
                        <Box
                            sx={{
                                width: "100%",
                                maxWidth: "50em",
                                border: "1px solid #0A9396",
                                borderRadius: "2em",
                                p: 2,
                                backgroundColor: "#fff",
                                mt: 2,
                            }}
                        >
                            <TextField
                                fullWidth
                                variant="outlined"
                                placeholder="Ask your question here..."
                                multiline
                                value={query}
                                onChange={(e) => setQuery(e.target.value)}
                                onKeyDown={(event) => {
                                    if (event.key === "Enter" && query.trim()) {
                                        event.preventDefault(); // Prevents new line in multiline
                                        handleSendMessage();
                                    }
                                }}
                                minRows={2}
                                sx={{
                                    backgroundColor: "#fff",
                                    borderRadius: "8px",
                                    "& fieldset": { border: "none" },
                                }}
                            />

                            {/* Bottom Controls */}
                            <Grid
                                container
                                alignItems="center"
                                sx={{
                                    mt: 1,
                                    display: "flex",
                                    justifyContent: "space-between", // Push elements to the ends
                                    flexWrap: "nowrap", // Prevent unnecessary wrapping
                                    gap: 2,
                                }}
                            >
                                {/* Left Side Inputs - Category & Date Picker */}
                                <Box
                                    sx={{
                                        display: "flex",
                                        gap: 2,
                                        alignItems: "center",
                                        maxWidth: "50%", // Limits width so it doesn’t stretch too much
                                        flexWrap: "nowrap", // Prevents wrapping
                                    }}
                                >
                                    {/* Category Dropdown */}
                                    <FormControl size="small" sx={{ minWidth: 150 }}>
                                        <InputLabel>Category</InputLabel>
                                        <Select label="Category">
                                            <MenuItem value="category1">Category 1</MenuItem>
                                            <MenuItem value="category2">Category 2</MenuItem>
                                            <MenuItem value="category2">Category 2</MenuItem>
                                        </Select>
                                    </FormControl>

                                </Box>

                                {/* Spacer to push button to right */}
                                <Box sx={{ flexGrow: 1 }} />

                                {/* Right Side - Submit Button */}
                                <Box>
                                    <IconButton
                                        sx={{
                                            bgcolor: "#0A9396",
                                            color: "white",
                                            "&:hover": { bgcolor: "#00757C" },
                                        }}
                                        onClick={handleSendMessage}
                                    >
                                        <img src={vector} alt="Search" />
                                    </IconButton>
                                </Box>
                            </Grid>


                        </Box>
                    </animated.div>
                </Box>


                {/* Trending and Most Accessed */}
                {!showChat && (
                    <Box
                        sx={{
                            width: "100%",
                            display: "flex",
                            maxWidth: "50em",
                            justifyContent: "space-between",
                            alignItems: "center",
                            p: 1, // Padding for spacing
                            borderRadius: 2,
                        }}
                    >
                        {/* Left-aligned text */}
                        <Box
                            sx={{
                                display: "flex",
                                alignItems: "center",
                                justifyContent: "center",
                                gap: 1, // Spacing between text and icon
                                px: 2, // Horizontal padding
                                py: 1, // Vertical padding/ Light blue background
                                borderRadius: "20px", // Rounded edges
                                width: "fit-content",
                            }}
                        >
                            <Typography variant="body1" sx={{ color: "#00757C", fontWeight: "bold" }}>
                                Trending & Most accessed data
                            </Typography>
                            <TrendingUpIcon sx={{ color: "#00757C" }} />
                        </Box>

                        {/* Right-aligned text */}
                        <Typography variant="body1" sx={{ fontWeight: "bold", color: "#00757C" }}>
                            View More
                        </Typography>
                    </Box>

                )}

                {/* Trending Cards */}
                {!showChat && (
                    <Box
                        sx={{
                            display: "flex",
                            gap: 2,
                            overflowX: "auto",
                            py: 1,
                            scrollbarWidth: "thin",
                            scrollbarColor: "#aaa transparent",
                            "&::-webkit-scrollbar": { height: "6px" },
                            "&::-webkit-scrollbar-thumb": { backgroundColor: "#aaa", borderRadius: "4px" },
                        }}
                    >
                        {Array(3)
                            .fill("")
                            .map((_, index) => (
                                <Card
                                    key={index}
                                    sx={{
                                        display: "flex",
                                        alignItems: "center",
                                        minWidth: 220,
                                        maxWidth: 260,
                                        borderRadius: 3,
                                        height: 70, // Reduced height
                                        boxShadow: 1,
                                        bgcolor: "#F8F9FA",
                                        p: 1,
                                    }}
                                >
                                    {/* Left Side - Image / Thumbnail */}
                                    <Box
                                        sx={{
                                            width: 50,
                                            height: 50,
                                            backgroundColor: "#C4C4C4",
                                            borderRadius: "10px",
                                            mr: 2, // Space between image & text
                                        }}
                                    />

                                    {/* Right Side - Details */}
                                    <CardContent sx={{ p: 0 }}>
                                        <Typography variant="body1" sx={{ fontWeight: "bold" }}>
                                            Lorem ipsum dolor
                                        </Typography>
                                        <Typography variant="body2" sx={{ color: "gray" }}>
                                            Lorem ipsum dolor sit
                                        </Typography>
                                    </CardContent>
                                </Card>
                            ))}
                    </Box>
                )}
            </Box>
        </Container>

    );
};

export default HomePage;
