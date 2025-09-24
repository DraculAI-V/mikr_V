import React, { useState, useEffect } from "react";
import {
  Box,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Button,
  Typography,
  CircularProgress,
  IconButton,
  Menu,
  MenuItem,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
} from "@mui/material";
import HomeIcon from "@mui/icons-material/Home";
import NewChat from "../assets/images/New_Chat.svg";
import CreateIcon from "@mui/icons-material/Create";
import SearchIcon from "@mui/icons-material/Search";
import BookmarkBorderIcon from "@mui/icons-material/BookmarkBorder";
import EditIcon from "@mui/icons-material/Edit";
import MoreVertIcon from "@mui/icons-material/MoreVert";
import { useDispatch, useSelector } from "react-redux";
import {
  addSidebarQuestionToDB,
  addSidebarQuestionUI,
  clearSidebarQuestions,
  setSelectedItem,
  setSelectedQuestion,
  setSessionId,
  setVisitorCount,
} from "../redux/sidebarSlice";

import expandIcon from "../assets/images/arrow.png";
import collapseIcon from "../assets/images/arrowsvg.svg";
import { logout } from "../redux/authSlice";
import bel from "../assets/images/bel.png";
import BookmarksIcon from "@mui/icons-material/Bookmarks";
import { useNavigate } from "react-router-dom";
// import { useQuery } from "react-query";
import axios from "axios";
import logo from "../assets/images/Frame 115.svg";
import {
  fetchSidebarQuestions,
  fetchSidebarQuestionsAPI,
  startNewChatSession,
  visitorsCount,
  deleteChatSession,
} from "../apiServices/sidebarService";
import { logoutApi } from "../apiServices/authentication";
import {
  setShowChat,
  clearChatHistory,
  setSelectedWeb,
  setSelectedModule,
  setIsResponding,
  setIsStreaming,
  resetChatState,
} from "../redux/chatSlice"; // path as per your folder structure
import { persistor, store } from "../../src/redux/store";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import CountUp from "react-countup";
import DeleteIcon from "@mui/icons-material/Delete";
import { red } from "@mui/material/colors";

const Sidebar = ({ isOpen, toggleSidebar, }) => {
  const dispatch = useDispatch();
  // const [count, setCount] = useState(5000)
  const navigate = useNavigate();
  // const [selectedQuestion, setSelectedQuestion] = useState(null);
  const [currentQuestion, setCurrentQuestion] = useState(null); // Active/current question

  const selectedItem = useSelector((state) => state.sidebar.selectedItem);

  const sidebarQuestionsUI = useSelector(
    (state) => state.sidebar.sidebarQuestionsUI
  );

  const sidebarQuestions = useSelector(
    (state) => state.sidebar.sidebarQuestions || {}
  );
  console.log("sidebarQuestions:", sidebarQuestions);

  const token = useSelector((state) => state.auth.token);
  const module = useSelector((state) => state.chat.selectedModule);
  const selectedQuestion = useSelector(
    (state) => state.sidebar.selectedQuestion
  );
  const queryClient = useQueryClient();
  const selectedWeb = useSelector((state) => state.chat.selectedWeb);
  const count = useSelector((state) => state.sidebar.visitorCount);
  const isStreaming = useSelector((state) => state.chat.isStreaming);

  const visitorRefetchInterval =
    parseInt(process.env.REACT_APP_VISITOR_REFETCH_INTERVAL, 10) || 30000;
  const sidebarRefetchInterval =
    parseInt(process.env.REACT_APP_SIDEBARLIST_REFETCH_INTERVAL, 10) || 120000;
  //for delete
  const [anchorEl, setAnchorEl] = useState(null);
  const [menuSessionId, setMenuSessionId] = useState(null);

  //for deleteconformationbox
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [sessionToDelete, setSessionToDelete] = useState(null);

  console.log("count on siderbar", count);
  console.log("clicked question session id", selectedQuestion);
  console.log("token on side bar", token);

  const {
    Today = [],
    Yesterday = [],
    ["Previous 7 Days"]: Previous7Days = [],
  } = sidebarQuestions || {};
  console.log("sidebarQuestions:", sidebarQuestions);

  console.log("sidebarQuestionsUI:", sidebarQuestionsUI);
  console.log("Today:", Today);

  const { data: visitorData, isSuccess: isVisitorSuccess } = useQuery({
    queryKey: ["visitorCount"],
    queryFn: visitorsCount,
    enabled: !!token, // only call after login
    // refetchInterval: 30000, // 🔁 Poll every 30
    refetchInterval: visitorRefetchInterval,
    refetchIntervalInBackground: true, // ✅ Continue polling even if tab is inactive
  });

  useEffect(() => {
    if (isVisitorSuccess && visitorData?.total_visited !== undefined) {
      dispatch(setVisitorCount(visitorData.total_visited));
    }
  }, [isVisitorSuccess, visitorData, dispatch]);

  const { data, isSuccess } = useQuery({
    queryKey: ["sidebarQuestions", token],
    queryFn: () => fetchSidebarQuestionsAPI(token),
    enabled: !!token, //no need of useeffect because we add token here(no need to fecth api if token is there it will refecth the api)
    // staleTime: 60000,//
    // refetchInterval: 120000, // 🔁 Refresh every 1 minute
    refetchInterval: sidebarRefetchInterval,
    refetchIntervalInBackground: true, // ✅ even if tab is not active
  });
  useEffect(() => {
    if (isSuccess && data) {
      dispatch(clearSidebarQuestions());

      data.today.forEach((q) => {
        dispatch(addSidebarQuestionUI(q));
        dispatch(addSidebarQuestionToDB(q));
      });

      data.yesterday.forEach((q) => {
        dispatch(addSidebarQuestionToDB(q));
      });

      data.last7Days.forEach((q) => {
        dispatch(addSidebarQuestionToDB(q));
      });
    }
  }, [isSuccess, data, dispatch]);

  // Fetch sidebar questions when the component mounts or the token changes
  // useEffect(() => {
  //     if (token) {
  //         // dispatch(fetchSidebarQuestions(token)); // Dispatch action to fetch questions
  //         queryClient.invalidateQueries(['sidebarQuestions', token]);
  //     }
  // }, [token, module, dispatch]);

  const handleItemClick = (item) => {
    if (item === "home") {
      console.log("New Chat clicked");

      // startNewChatSession();
      dispatch(startNewChatSession(token));
      queryClient.invalidateQueries(["sidebarQuestions", token]);

      // dispatch(fetchSidebarQuestions(token));
      dispatch(setSelectedQuestion(null)); // to avoid mismatch between sessionid of prev and new chat
      dispatch(clearChatHistory());
      dispatch(setShowChat(false)); // <- this line ensures Homepage renders the initial UI
      dispatch(setSelectedWeb(false)); // ✅ Turn off external
    }

    dispatch(setSelectedItem(item));
  };

  const handleMenuOpen = (event, clickedquestion) => {
    const sessionId =
      typeof clickedquestion === "object" ? clickedquestion.session_id : null;
    const questionText =
      typeof clickedquestion === "object"
        ? clickedquestion.question
        : clickedquestion;
    setAnchorEl(event.currentTarget);
    setMenuSessionId(sessionId);
  };

  const handleMenuClose = () => {
    setAnchorEl(null);
    setMenuSessionId(null);
  };

  const handleDelete = async (sessionId) => {
    handleMenuClose();
    try {
      await deleteChatSession(sessionId, token);

      // Invalidate query to refresh sidebar list
      queryClient.invalidateQueries(["sidebarQuestions", token]);
    } catch (err) {
      console.error("Delete failed", err);
    }
  };

  const onQuestionCLick = (clickedquestion, index) => {
    // Toggle between selected and unselected question using Redux
    // if (selectedQuestion === clickedquestion) {
    //     dispatch(setSelectedQuestion(null));  // Deselect the question if it's already selected
    // } else {
    console.log("on clicking is happened");
    const sessionId =
      typeof clickedquestion === "object" ? clickedquestion.session_id : null;
    const questionText =
      typeof clickedquestion === "object"
        ? clickedquestion.question
        : clickedquestion;
    console.log("on clicking is happened", clickedquestion);

    dispatch(setSelectedQuestion(sessionId)); // Select the clicked

    // }
  };

  const questions = {
    today: [
      // "Indian stock market forecast",
     ,
    ],
    yesturday: [
      // "Maritime searched query",
     
    ],
    previous7Days: [
      // "Maritime searched query",
    
    ],
  };

  // const handleLogout = async () => {

  //     try {
  //         await dispatch(logoutApi(token,'manual'));
  //     } catch (error) {
  //         if (error.response?.status === 403) {
  //             console.warn("Already logged out or forbidden.");
  //         } else {
  //             console.error("Unexpected logout error:", error);
  //         }
  //         // Don't throw again — just move on
  //     }
  //     // dispatch(logout());
  //     // dispatch({ type: "LOGOUT_USER" });
  //      dispatch(resetChatState()); // 👈 resets chat slice state
  //     // dispatch(setIsStreaming(false));
  //     // dispatch(setIsResponding(false));
  //     // dispatch(clearChatHistory());     //  clears persisted chatHistory
  //     dispatch(setSessionId(null)); // Explicitly reset sessionId
  //     dispatch(setSelectedQuestion(null));
  //     // dispatch(setShowChat(false));  // <- this line ensures Homepage renders the initial UI
  //     // dispatch(setSelectedModule(''));
  //     // Ensure Redux state is flushed to storage
  //     await persistor.flush();

  //     // Purge all persisted data
  //     await persistor.purge();

  //     // navigate("/dashboard");
  //     // navigate("/");
  //     console.log("After logout:", store.getState());

  // };

  const handleLogout = async () => {
    try {
      await dispatch(logoutApi(token, "manual"));
  
    } catch (error) {
      if (error.response?.status === 403) {
        console.warn("Already logged out or forbidden.");
      } else {
        console.error("Unexpected logout error:", error);
      }
    }
  };

  return (
    <Box
      sx={{
        width: isOpen ? 250 : 80,
        transition: "width 0.3s",
        bgcolor: "#F4FDFF",
        color: "white",
        height: "100vh",
        display: "flex",
        flexDirection: "column",
        overflow: "hidden",
        padding: 1,
      }}
    >
      {/* Header - Logo and Collapse Button */}
      <Box
        sx={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          px: 2,
          pb: 2,
        }}
      >
        {isOpen && (
          <Typography
            variant="h6"
            sx={{
              background: "linear-gradient(90deg, #0AA993, #005F73)",
              WebkitBackgroundClip: "text",
              WebkitTextFillColor: "transparent",
              fontWeight: "bold",
            }}
          >
            {/* MIK REPOSITORY */}

            <img src={logo} alt="MIK Logo" />
          </Typography>
        )}
        <Box
          sx={{
            display: { xs: "none", sm: "none", md: "block" }, // Hide on small screens, show on md+
          }}
        >
          <img
            src={isOpen ? expandIcon : collapseIcon}
            alt="Toggle Sidebar"
            style={{
              width: 24,
              height: 24,
              cursor: "pointer",
              transition: "transform 0.4s cubic-bezier(0.4, 0, 0.2, 1)",
              transform: isOpen ? "rotate(0deg)" : "rotate(180deg)",
            }}
            onClick={toggleSidebar}
          />
        </Box>
      </Box>

      {/* "New Thread" Button */}
      {/* <Button
                variant="contained"
                startIcon={<EditIcon />}
                sx={{
                    bgcolor: "#00757C",
                    color: "white",
                    width: "100%",
                    textTransform: "none",
                    fontSize: "1rem",
                    mb: 2,
                    borderRadius: "8px",
                    "&:hover": { bgcolor: "#005F73" },
                }}
            >
                {isOpen && "New thread"}
            </Button> */}

      {/* Sidebar Menu */}
      <List sx={{ flexGrow: 1 }}>
        {[
          /* { text: "Home", icon: <HomeIcon />, id: "home" }, */
          {
            text: "New Chat",
            icon: (
              <img
                src={NewChat}
                alt="New Chat"
                style={{ width: 24, height: 24, filter: "invert(1)" }}
              />
            ),
            id: "home",
            disabled: isStreaming,
          },

          {
            text: "Bookmarks",
            icon: <BookmarksIcon />,
            id: "bookmarks",
            disabled: isStreaming,
          },
        ].map(({ text, icon, id, disabled }) => (
          <ListItem
            button
            key={id}
            onClick={() => !disabled && handleItemClick(id)}
            // onClick={() => {
            //     if (!isStreaming) handleItemClick(id);
            // }}

            disabled={disabled}
            // disabled={isStreaming}

            sx={{
              display: "flex",
              alignItems: "center",
              color: disabled ? "#666" : "rgba(31, 31, 31, 0.50)",
              opacity: disabled ? 0.4 : 1,
              cursor: disabled ? "not-allowed" : "pointer",
              bgcolor: selectedItem === id ? "#005F73" : "transparent",
              borderRadius: "8px",
              "&:hover": disabled ? {} : { bgcolor: "#003F4C", color: "white" },
              mb: 1,
            }}
          >
            <ListItemIcon
              sx={{ color: selectedItem === id ? "white" : "black" }}
            >
              {icon}
            </ListItemIcon>
            {isOpen && (
              <ListItemText
                primary={text}
                sx={{
                  fontWeight: selectedItem === id ? "bold" : "normal",
                  color: selectedItem === id ? "white" : "normal",
                }}
              />
            )}
          </ListItem>
        ))}
      </List>

      {/* 🔹 Scrollable Recent Searches */}
      {isOpen && (
        <Box
          sx={{
            flexGrow: 1,
            overflowY: "auto",
            px: 2,
            mt: 2,
            flexDirection: "column",
            justifyContent: "flex-start", // <-- ensures top alignment
            height: "100%", // ensure height is available to align from top
          }}
        >
          {/* Show "Today" only if questions exist */}
          {/* {questions.today.length > 0 && ( */}
          {/* {sidebarQuestionsUI.length > 0 && ( */}
          {/* {Today.length > 0 && (
                    <>
                        <Typography variant="subtitle1" sx={{ fontWeight: "bold", color: "#000" }}>
                            Today
                        </Typography> */}
          {/* {questions.today.map((question, index) => ( */}

          {/* {sidebarQuestionsUI.slice().reverse().map((question, index) => ( */}
          {/* {Today.slice().reverse().map((question, index) => (

                            <Typography key={index}
                                variant="body2" sx={{
                                    color: "#333", mt: 0.5,
                                    whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis"
                                }}>
                                {question}
                            </Typography>
                        ))}
                    </>
                )} */}
          {/* 
                {(sidebarQuestionsUI.length > 0 || Today.length > 0) && (
                    <>
                        <Typography variant="subtitle1" sx={{ fontWeight: "bold", color: "#000" }}>
                            Today
                        </Typography>

                        {(sidebarQuestionsUI.length > 0 ? sidebarQuestionsUI : Today)
                            .filter(Boolean)
                            .slice()
                            .reverse()
                            .map((item, index) => (
                                // if (!item) return null; // Skip undefined/null items
                                // const questionText = typeof item === 'object' ? item.question : item;

                                <Typography
                                    key={index}
                                    onClick={() => {
                                        onQuestionCLick(item, index)

                                    }}

                                    variant="body2"
                                    sx={{

                                        backgroundColor: (selectedQuestion === item)  // Highlight selected question
                                            ? "#005F73"  // Highlight selected question
                                            : "#E0F7FA", // Default background for unhighlighted
                                        color: (selectedQuestion === item)
                                            ? "white"  // Text is white when highlighted
                                            : "#333",  // Default text color
                                        padding: "8px 12px",
                                        borderRadius: "8px",
                                        cursor: "pointer",
                                        mt: 0.5,
                                        whiteSpace: "nowrap",
                                        overflow: "hidden",
                                        textOverflow: "ellipsis",
                                        "&:hover": {
                                            backgroundColor: (currentQuestion === item || selectedQuestion === item)
                                                ? "#004B5C" // Darker hover for current or selected question
                                                : "#B2EBF2", // Default hover for unselected questions
                                        },
                                    }}
                                >
                                    {/* {item.question || item} fallback to item if it's already a string */}
          {/* {typeof item === 'object' && item !== null ? item.question : item} */}
          {/* {questionText} */}

          {/* </Typography> */}
          {/* ))} */}
          {/* </> */}
          {/* )} */}
          {(sidebarQuestionsUI.length > 0 || Today.length > 0) && (
            <>
              <Typography
                variant="subtitle1"
                sx={{ fontWeight: "bold", color: "#000" }}
              >
                Today
              </Typography>

              {(sidebarQuestionsUI.length > 0 ? sidebarQuestionsUI : Today)
                .filter(Boolean)
                .slice()
                .reverse()
                .map((session, index) => {
                  const firstQuestion = session.questions?.[0]; // Show only the first one
                  if (!firstQuestion) return null;

                  return (
                    <Box
                      key={index}
                      display="flex"
                      alignItems="center"
                      justifyContent="space-between"
                      sx={{
                        backgroundColor:
                          selectedQuestion === firstQuestion
                            ? "#005F73"
                            : "#E0F7FA",
                        color:
                          selectedQuestion === firstQuestion ? "white" : "#333",
                        padding: "8px 12px",
                        borderRadius: "8px",
                        // cursor: "pointer",
                        cursor: isStreaming ? "not-allowed" : "pointer",

                        mt: 0.5,
                        // whiteSpace: "nowrap",
                        // overflow: "hidden",
                        // // textOverflow: "ellipsis",// if the question is long, the ellipsis truncates the whole line
                        // pointerEvents: isStreaming ? "none" : "auto", // Optional: block mouse interaction

                        "&:hover .hover-icon": {
                          visibility: "visible",
                        },
                        "&:hover": {
                          backgroundColor:
                            currentQuestion === firstQuestion ||
                            selectedQuestion === firstQuestion
                              ? "#004B5C"
                              : "#B2EBF2",
                        },
                      }}
                    >
                      <Typography
                        variant="body2"
                        sx={{
                          overflow: "hidden",
                          textOverflow: "ellipsis",
                          whiteSpace: "nowrap",
                          flexGrow: 1,
                        }}
                        onClick={() =>
                          // onQuestionCLick(session, index)
                          {
                            if (!isStreaming) {
                              onQuestionCLick(session, index);
                            }
                          }
                        }
                      >
                        {firstQuestion}
                        {/* Three dots icon */}
                      </Typography>
                      <IconButton
                        size="small"
                        // onClick={(e) => handleMenuOpen(e, session)}
                        onClick={(e) => {
                          if (!isStreaming) {
                            handleMenuOpen(e, session);
                          }
                        }}
                        className="hover-icon"
                        sx={{
                          ml: 1,
                          color: "black",
                          visibility: "hidden", // initially hidden
                        }}
                      >
                        <MoreVertIcon fontSize="small" />
                      </IconButton>
                    </Box>
                  );
                })}

              <Menu
                anchorEl={anchorEl}
                open={Boolean(anchorEl)}
                onClose={handleMenuClose}
                anchorOrigin={{
                  vertical: "bottom",
                  horizontal: "right",
                }}
                transformOrigin={{
                  vertical: "top",
                  horizontal: "right",
                }}
                //to change menu window
                PaperProps={{
                  sx: {
                    borderRadius: 4, // Rounded corners (e.g., 8px)
                    minWidth: 100,
                  },
                }}
              >
           
                <MenuItem
                  onClick={() => {
                    setSessionToDelete(menuSessionId); // set session to delete
                    setConfirmOpen(true); // open confirmation dialog
                    handleMenuClose(); // close the menu
                  }}
                >
                  <DeleteIcon fontSize="small" sx={{ mr: 1, color: "red" }} />
                  Delete
                </MenuItem>
              </Menu>
              <Dialog
                open={confirmOpen}
                onClose={() => setConfirmOpen(false)}
                PaperProps={{
                  sx: {
                    borderRadius: 4, // ✅ Rounded corners (e.g., 16px)
                    padding: 2, // ✅ Optional inner spacing
                    minWidth: 300, // ✅ Optional width
                  },
                }}
              >
                <DialogTitle>Confirm Delete</DialogTitle>
                <DialogContent>
                  <Typography>
                    Are you sure you want to delete this session?
                  </Typography>
                </DialogContent>
                <DialogActions>
                  <Button onClick={() => setConfirmOpen(false)} color="inherit">
                    Cancel
                  </Button>
                  <Button
                    onClick={() => {
                      handleDelete(sessionToDelete); // perform actual delete
                      setConfirmOpen(false); // close dialog
                      setSessionToDelete(null); // clear selection
                    }}
                    variant="contained"
                    color="error"
                  >
                    Delete
                  </Button>
                </DialogActions>
              </Dialog>
            </>
          )}

          {/* {questions.yesturday.length > 0 && ( */}
          {/* {Yesterday.length > 0 && (
                    <>
                        <Typography variant="subtitle1" sx={{ fontWeight: "bold", color: "#000", mt: 2 }}>
                            Yesterday
                        </Typography>
                        {/* {questions.yesturday.map((question, index) => ( */}

          {/* {Yesterday.slice().reverse().map((question, index) => (
                            <Typography
                                key={index}

                                onClick={() => {
                                    onQuestionCLick(question, index)

                                }}
                                variant="body2"
                                sx={{
                                    backgroundColor: (selectedQuestion === question)  // Highlight selected question
                                        ? "#005F73"  // Highlight selected question
                                        : "#E0F7FA", // Default background for unhighlighted
                                    color: (selectedQuestion === question)
                                        ? "white"  // Text is white when highlighted
                                        : "#333",  // Default text color
                                    padding: "8px 12px",
                                    borderRadius: "8px",
                                    cursor: "pointer",
                                    mt: 0.5,
                                    whiteSpace: "nowrap",
                                    overflow: "hidden",
                                    textOverflow: "ellipsis",
                                    "&:hover": {
                                        backgroundColor: (selectedQuestion === question)
                                            ? "#004B5C" // Darker hover for current or selected question
                                            : "#B2EBF2", // Default hover for unselected questions
                                    },
                                }}>
                                {question}
                            </Typography>
                        ))}
                    </>
                )}  */}

          {Yesterday.length > 0 && (
            <>
              <Typography
                variant="subtitle1"
                sx={{ fontWeight: "bold", color: "#000", mt: 2 }}
              >
                Yesterday
              </Typography>

              {Yesterday.filter(Boolean)
                .slice()
                .reverse()
                .map((item, index) => (
                  <Box
                    key={index}
                    display="flex"
                    alignItems="center"
                    justifyContent="space-between"
                    sx={{
                      backgroundColor:
                        selectedQuestion === item ? "#005F73" : "#E0F7FA",
                      color: selectedQuestion === item ? "white" : "#333",
                      padding: "8px 12px",
                      borderRadius: "8px",
                      // cursor: "pointer",
                      cursor: isStreaming ? "not-allowed" : "pointer",
                      mt: 0.5,
                      // whiteSpace: "nowrap",
                      // overflow: "hidden",
                      // textOverflow: "ellipsis",
                      // pointerEvents: isStreaming ? "none" : "auto", // Optional: block mouse interaction
                      "&:hover .hover-icon": {
                        visibility: "visible",
                      },
                      "&:hover": {
                        backgroundColor:
                          currentQuestion === item || selectedQuestion === item
                            ? "#004B5C"
                            : "#B2EBF2",
                      },
                    }}
                  >
                    <Typography
                      onClick={() =>
                        // onQuestionCLick(item, index)
                        {
                          if (!isStreaming) {
                            onQuestionCLick(item, index);
                          }
                        }
                      }
                      variant="body2"
                      sx={{
                        overflow: "hidden",
                        textOverflow: "ellipsis",
                        whiteSpace: "nowrap",
                        flexGrow: 1,
                      }}
                    >
                      {typeof item === "object" && item !== null
                        ? item.question
                        : item}
                    </Typography>
                    <IconButton
                      size="small"
                      // onClick={(e) => handleMenuOpen(e, item)}
                      onClick={(e) => {
                        if (!isStreaming) {
                          handleMenuOpen(e, item);
                        }
                      }}
                      className="hover-icon"
                      sx={{
                        ml: 1,
                        color: "black",
                        visibility: "hidden", // initially hidden
                      }}
                    >
                      <MoreVertIcon fontSize="small" />
                    </IconButton>
                  </Box>
                ))}
              <Menu
                anchorEl={anchorEl}
                open={Boolean(anchorEl)}
                onClose={handleMenuClose}
                anchorOrigin={{
                  vertical: "bottom",
                  horizontal: "right",
                }}
                transformOrigin={{
                  vertical: "top",
                  horizontal: "right",
                }}
                //to change menu window
                PaperProps={{
                  sx: {
                    borderRadius: 4, // Rounded corners (e.g., 8px)
                    minWidth: 100,
                  },
                }}
              >
      
                <MenuItem
                  onClick={() => {
                    setSessionToDelete(menuSessionId); // set session to delete
                    setConfirmOpen(true); // open confirmation dialog
                    handleMenuClose(); // close the menu
                  }}
                >
                  <DeleteIcon fontSize="small" sx={{ mr: 1, color: "red" }} />
                  Delete
                </MenuItem>
              </Menu>
              <Dialog
                open={confirmOpen}
                onClose={() => setConfirmOpen(false)}
                PaperProps={{
                  sx: {
                    borderRadius: 4, // ✅ Rounded corners (e.g., 16px)
                    padding: 2, // ✅ Optional inner spacing
                    minWidth: 300, // ✅ Optional width
                  },
                }}
              >
                <DialogTitle>Confirm Delete</DialogTitle>
                <DialogContent>
                  <Typography>
                    Are you sure you want to delete this session?
                  </Typography>
                </DialogContent>
                <DialogActions>
                  <Button onClick={() => setConfirmOpen(false)} color="inherit">
                    Cancel
                  </Button>
                  <Button
                    onClick={() => {
                      handleDelete(sessionToDelete); // perform actual delete
                      setConfirmOpen(false); // close dialog
                      setSessionToDelete(null); // clear selection
                    }}
                    variant="contained"
                    color="error"
                  >
                    Delete
                  </Button>
                </DialogActions>
              </Dialog>
            </>
          )}

          {/* {questions.previous7Days.length > 0 && ( */}
          {/* {Previous7Days.length > 0 && (
                    <>
                        <Typography variant="subtitle1" sx={{ fontWeight: "bold", color: "#000", mt: 2 }}>
                            Previous 7 days
                        </Typography>
                        {/* {questions.previous7Days.map((question, index) => ( */}

          {/* {Previous7Days.slice().reverse().map((question, index) => (
                            <Typography
                                key={index}
                                onClick={() => {
                                    onQuestionCLick(question, index)


                                }}
                                variant="body2"
                                sx={{
                                    backgroundColor: (selectedQuestion === question)  // Highlight selected question
                                        ? "#005F73"  // Highlight selected question
                                        : "#E0F7FA", // Default background for unhighlighted
                                    color: (selectedQuestion === question)
                                        ? "white"  // Text is white when highlighted
                                        : "#333",  // Default text color
                                    padding: "8px 12px",
                                    borderRadius: "8px",
                                    cursor: "pointer",
                                    mt: 0.5,
                                    whiteSpace: "nowrap",
                                    overflow: "hidden",
                                    textOverflow: "ellipsis",
                                    "&:hover": {
                                        backgroundColor: (selectedQuestion === question)
                                            ? "#004B5C" // Darker hover for current or selected question
                                            : "#B2EBF2", // Default hover for unselected questions
                                    },
                                }}>
                                {question}
                            </Typography>
                        ))}
                    </>
                )}  */}

          {Previous7Days.length > 0 && (
            <>
              <Typography
                variant="subtitle1"
                sx={{ fontWeight: "bold", color: "#000", mt: 2 }}
              >
                Previous 7 Days
              </Typography>

              {Previous7Days.filter(Boolean)
                .slice()
                .reverse()
                .map((item, index) => (
                  <Box
                    key={index}
                    display="flex"
                    alignItems="center"
                    justifyContent="space-between"
                    sx={{
                      backgroundColor:
                        selectedQuestion === item ? "#005F73" : "#E0F7FA",
                      color: selectedQuestion === item ? "white" : "#333",
                      padding: "8px 12px",
                      borderRadius: "8px",
                      // cursor: "pointer",
                      cursor: isStreaming ? "not-allowed" : "pointer",

                      mt: 0.5,
                      // whiteSpace: "nowrap",
                      // overflow: "hidden",
                      // textOverflow: "ellipsis",
                      // pointerEvents: isStreaming ? "none" : "auto", // Optional: block mouse interaction
                      "&:hover .hover-icon": {
                        visibility: "visible",
                      },
                      "&:hover": {
                        backgroundColor:
                          currentQuestion === item || selectedQuestion === item
                            ? "#004B5C"
                            : "#B2EBF2",
                      },
                    }}
                  >
                    <Typography
                      onClick={() =>
                        //  onQuestionCLick(item, index)

                        {
                          if (!isStreaming) {
                            onQuestionCLick(item, index);
                          }
                        }
                      }
                      variant="body2"
                      sx={{
                        overflow: "hidden",
                        textOverflow: "ellipsis",
                        whiteSpace: "nowrap",
                        flexGrow: 1,
                      }}
                    >
                      {typeof item === "object" && item !== null
                        ? item.question
                        : item}
                    </Typography>
                    <IconButton
                      size="small"
                      // onClick={(e) => handleMenuOpen(e, item)}
                      onClick={(e) => {
                        if (!isStreaming) {
                          handleMenuOpen(e, item);
                        }
                      }}
                      className="hover-icon"
                      sx={{
                        ml: 1,
                        color: "black",
                        visibility: "hidden", // initially hidden
                      }}
                    >
                      <MoreVertIcon fontSize="small" />
                    </IconButton>
                  </Box>
                ))}
              <Menu
                anchorEl={anchorEl}
                open={Boolean(anchorEl)}
                onClose={handleMenuClose}
                anchorOrigin={{
                  vertical: "bottom",
                  horizontal: "right",
                }}
                transformOrigin={{
                  vertical: "top",
                  horizontal: "right",
                }}
                //to change menu window
                PaperProps={{
                  sx: {
                    borderRadius: 4, // Rounded corners (e.g., 8px)
                    minWidth: 100,
                  },
                }}
              >

                <MenuItem
                  onClick={() => {
                    setSessionToDelete(menuSessionId); // set session to delete
                    setConfirmOpen(true); // open confirmation dialog
                    handleMenuClose(); // close the menu
                  }}
                >
                  <DeleteIcon fontSize="small" sx={{ mr: 1, color: "red" }} />
                  Delete
                </MenuItem>
              </Menu>
              <Dialog
                open={confirmOpen}
                onClose={() => setConfirmOpen(false)}
                PaperProps={{
                  sx: {
                    borderRadius: 4, // ✅ Rounded corners (e.g., 16px)
                    padding: 2, // ✅ Optional inner spacing
                    minWidth: 300, // ✅ Optional width
                  },
                }}
              >
                <DialogTitle>Confirm Delete</DialogTitle>
                <DialogContent>
                  <Typography>
                    Are you sure you want to delete this session?
                  </Typography>
                </DialogContent>
                <DialogActions>
                  <Button onClick={() => setConfirmOpen(false)} color="inherit">
                    Cancel
                  </Button>
                  <Button
                    onClick={() => {
                      handleDelete(sessionToDelete); // perform actual delete
                      setConfirmOpen(false); // close dialog
                      setSessionToDelete(null); // clear selection
                    }}
                    variant="contained"
                    color="error"
                  >
                    Delete
                  </Button>
                </DialogActions>
              </Dialog>
            </>
          )}
        </Box>
      )}
      {/* Footer - Login & Sign Up */}
      {isOpen && (
        <Box
          sx={{ display: "flex", flexDirection: "column", gap: 1, p: 2, mb: 5 }}
        >
          <Button
            onClick={handleLogout}
            variant="outline"
            sx={{
              border: "2px solid #00757C",
              color: "#00757C",
              fontWeight: "bold",
              width: "100%",
              textTransform: "none",
              "&:hover": { bgcolor: "#005F73", color: "white" },
            }}
          >
            Log Out
          </Button>
          <Box
            sx={{
              display: "flex",
              justifyContent: "center",
              border: "2px solid white",
              p: 2,
              borderRadius: "1em",
              backgroundColor: "white",
            }}
          >
            <Typography
              variant="body1"
              sx={{ color: "black", fontWeight: "bold" }}
            >
              {/* {count}+ Visitors */}
              <CountUp end={count} duration={1.5} separator="," />+ Visitors
            </Typography>
          </Box>
          <Box
            sx={{
              display: "flex",
              justifyContent: "center",
            }}
          >
            <img src={bel} />
          </Box>
          {/* <Button
                    variant="outlined"
                    sx={{
                        color: "#00A69C",
                        borderColor: "#00A69C",
                        width: "100%",
                        textTransform: "none",
                        "&:hover": { borderColor: "#00757C", color: "#00757C" },
                    }}
                >
                    Sign up
                </Button> */}
        </Box>
      )}
    </Box>
  );
};

export default Sidebar;
