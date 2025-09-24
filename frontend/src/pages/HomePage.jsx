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
  Divider,
  Button,
  Modal,
  Chip,
  Tooltip,
  Radio,
  ToggleButton,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  TableContainer,
  Paper,
  Menu,
  Grid,
  ButtonBase,
  ListItemIcon,
} from "@mui/material";
import PublicIcon from "@mui/icons-material/Public";
import AttachFileIcon from "@mui/icons-material/AttachFile";
import { useSpring, animated } from "react-spring";
import { useMediaQuery, useTheme } from "@mui/material";
import vector from "../assets/images/send.png";
import StopIcon from "@mui/icons-material/Stop";
import attach from "../assets/images/attach-solid.svg"; // new adding attach icon
import Navbar from "../components/Navbar";
import dayjs from "dayjs";
import { AdapterDayjs } from "@mui/x-date-pickers/AdapterDayjs";
import { LocalizationProvider } from "@mui/x-date-pickers/LocalizationProvider";
import { DatePicker } from "@mui/x-date-pickers/DatePicker";
import TrendingUpIcon from "@mui/icons-material/TrendingUp";
import Skeleton from "@mui/material/Skeleton";
import { useDispatch, useSelector } from "react-redux";
import { useMutation } from "@tanstack/react-query";
import { useQuery } from "@tanstack/react-query";
import FindInPageIcon from "@mui/icons-material/FindInPage";
import {
  fetchChatResponse,
  fetchAnswerFromExternalSource,
  fetchAnsOnclickQue,
  fetchModules,
  fetchWebsites,
} from "../apiServices/chatService";
import {
  addMessage,
  clearChatHistory,
  addMsgExternalSource,
  updateLastMessage,
  updateSources,
  updateExternalSources,
  setLoading,
  setExternalLoading,
  setError,
  clearError,
  updateMessageStatus,
  setSelectedModule,
  setSelectedWeb,
  setImageGenerating,
  setShowChat,
  setIsResponding,
  setIsStreaming,
  selectedFocusCode,
  setSelectedFocusCode,
  selectedContext,
  setSelectedContext,
} from "../redux/chatSlice";
import { useQueryClient } from "@tanstack/react-query";
import ReactMarkdown from "react-markdown";
import WarningAmberIcon from "@mui/icons-material/WarningAmber";
import rewrite from "../assets/images/rewrite.png";
import bookmark from "../assets/images/bookmark.png";
import export1 from "../assets/images/export.png";
import copy from "../assets/images/copy.png";
import { fetchPdfFile, fetchPdfByName } from "../apiServices/documentOpenApi";
import pdfImage from "../assets/images/pdf 1.png";
import excelImage from "../assets/images/excel.png";
import pptImage from "../assets/images/ppt 1.png";
import docxImage from "../assets/images/docx.png";
import txtImage from "../assets/images/txt.png";
import CloseIcon from "@mui/icons-material/Close";
import CollectionModal from "../features/Modals/bookmarkchat";
import CreateCollectionModal from "../features/Modals/newCollection";
import remarkGfm from "remark-gfm";
import * as XLSX from "xlsx";
import { addSidebarQuestionUI } from "../redux/sidebarSlice";

import axios from "axios";
import CenterFocusStrongIcon from "@mui/icons-material/CenterFocusStrong";
import FlashOnIcon from "@mui/icons-material/FlashOn";
import ArrowDropDownIcon from "@mui/icons-material/ArrowDropDown";
import TuneIcon from "@mui/icons-material/Tune";
import StarBorderIcon from "@mui/icons-material/StarBorder";
import SchoolIcon from "@mui/icons-material/School"; // For 'Academic'
import LanguageIcon from "@mui/icons-material/Language";
import AccountBalanceIcon from "@mui/icons-material/AccountBalance";
import InsertChartIcon from "@mui/icons-material/InsertChart";
import TimelineIcon from "@mui/icons-material/Timeline";
import PieChartIcon from "@mui/icons-material/PieChart";
// import { Snackbar, Alert } from '@mui/material';
import { Apps, Book, Code, Settings } from "@mui/icons-material"; // example icons

import { toast } from "react-toastify";

const HomePage = () => {
  const lastMessageRef = useRef(null);
  const chatContainerRef = useRef(null);
  const [isAtBottom, setIsAtBottom] = useState(true);
  const [userInterruptedScroll, setUserInterruptedScroll] = useState(false);
  // const [selectedWeb, setSelectedWeb] = useState(false);
  const queryClient = useQueryClient();

  const [query, setQuery] = useState("");
  const dispatch = useDispatch();
  const chatHistory = useSelector((state) => state.chat.chatHistory);

  const error = useSelector((state) => state.chat.error);
  const loading = useSelector((state) => state.chat.loading); // ✅ Get loading from Redux
  const externalLoading = useSelector((state) => state.chat.externalLoading); // ✅ Get loading from Redux

  // const streamOver = useSelector((state) => state.chat.stream)

  const [selectedPdf, setSelectedPdf] = useState(null);

  const [selectedFile, setSelectedFile] = useState(null);
  const [openModal, setOpenModal] = useState(false);
  const [openBookmarkModal, setOpenBookmarkModal] = useState(false);
  const [openCreateBookmarkModal, setOpenCreateBookmarkModal] = useState(false);

  const [files, setFiles] = useState([]);
  const [anchorEl, setAnchorEl] = useState(null);
  const [focusAnchorEl, setFocusAnchorEl] = useState(null);
  const [speedAnchorEl, setSpeedAnchorEl] = useState(null);
  const [selectedFocus, setSelectedFocus] = useState("All");
  const [selectedSpeed, setSelectedSpeed] = useState("Speed");
  const [abortController, setAbortController] = useState(null);
  const [focusOptions, setFocusOptions] = useState([]);
  //for snack bar
  // const [errorOpen, setErrorOpen] = useState(false);
  // const [errorMessage, setErrorMessage] = useState('');

  // const [requestId, setRequestId] = useState(null);

  const isResponding = useSelector((state) => state.chat.isResponding);

  const token = useSelector((state) => state.auth.token);
  const userid = useSelector((state) => state.auth.userid);

  const [answer, setAnswer] = useState("");

  const selectedQuestion = useSelector(
    (state) => state.sidebar.selectedQuestion
  );
  // const imageGenerating = useSelector((state) => state.chat.setImageGenerating);
  console.log("................... homepage...........", selectedQuestion);
  console.log("Current chat history.................:", chatHistory);

  const sessionId = useSelector((state) => state.sidebar.sessionId);

  console.log(sessionId);

  const showChat = useSelector((state) => state.chat.showChat);
  console.log("showChat status is showingggggg", showChat);
  const [logoError, setLogoError] = useState(false);

  const sidebarQuestions = useSelector(
    (state) => state.sidebar.sidebarQuestions || {}
  );
  const selectedModule = useSelector((state) => state.chat.selectedModule);
  const selectedWeb = useSelector((state) => state.chat.selectedWeb);
  const selectedFocusCode = useSelector(
    (state) => state.chat.selectedFocusCode
  );
  const selectedContext = useSelector((state) => state.chat.selectedContext);

  // const handleCloseSnackbar = () => {
  //     setErrorOpen(false);
  // };

  const options = [
    {
      label: "Speed",
      icon: <FlashOnIcon sx={{ color: "orange", fontSize: 20 }} />,
      description: "Prioritize speed and get the quickest possible answer",
    },
    {
      label: "Balanced",
      icon: <TuneIcon sx={{ color: "green", fontSize: 20 }} />,
      description: "Find the right balance between speed and accuracy",
    },
    {
      label: "Quality",
      icon: <StarBorderIcon sx={{ color: "green", fontSize: 20 }} />,
      description: "Get the most thorough and accurate answer",
      // disabled: true,
    },
  ];

  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down("sm")); // ✅ detect mobile

  // const [moduleList, setModuleList] = useState([]);

  // useEffect(() => {
  //     if (!token) {
  //         console.warn("Token is not available yet. Skipping fetch.");
  //         return;
  //     }

  //     const getModules = async () => {
  //         const modules = await fetchModules(token);
  //         setModuleList(modules);
  //     };

  //     getModules();

  // }, [token]);

  const {
    data: moduleList = [],
    isLoading,
    error: queryError,
  } = useQuery({
    queryKey: ["modules", token],
    queryFn: () => fetchModules(token),
    enabled: !!token, // ✅ Only fetch when token is available
    refetchOnWindowFocus: false, // disable refetch on tab/window focus
    refetchInterval: false, // don't refetch periodically
  });
  useEffect(() => {
    if (moduleList.length > 0) {
      dispatch(setSelectedModule(moduleList[0]));
    }
  }, [moduleList, dispatch]);

  const ExcelViewer = ({ fileBlob, highlightRow }) => {
    const [rows, setRows] = React.useState([]);
    const [columns, setColumns] = React.useState([]);
    const [isLoading, setIsLoading] = React.useState(true);
    const tableRef = React.useRef(null);

    React.useEffect(() => {
      const readExcel = async () => {
        try {
          const arrayBuffer = await fileBlob.arrayBuffer();
          const workbook = XLSX.read(arrayBuffer, { type: "array" });
          const sheetName = workbook.SheetNames[0];
          const worksheet = workbook.Sheets[sheetName];

          const data = XLSX.utils.sheet_to_json(worksheet, {
            header: 1,
            defval: "",
          });

          if (data.length === 0 || !data[0]) {
            setIsLoading(false);
            return;
          }

          setColumns(data[0]);
          setRows(data.slice(1)); // exclude header
          setIsLoading(false);
        } catch (error) {
          console.error("❌ Error reading Excel file:", error);
          setIsLoading(false);
        }
      };

      if (fileBlob) readExcel();
    }, [fileBlob?.size]);

    // Scroll to the highlighted row once it's rendered
    React.useEffect(() => {
      if (!isLoading && highlightRow) {
        const rowIndex = highlightRow; // subtract 1 for header, another 1 for 0-based index, + 1 (hidden row)
        console.log(
          ` Scrolling to row-${rowIndex} for Excel row ${highlightRow}`
        );
        console.log(
          "Highlighting Excel row:",
          highlightRow,
          "=> row index:",
          rowIndex
        ); // ✅ Add this log

        const targetRow = tableRef.current?.querySelector(`#row-${rowIndex}`);
        if (targetRow) {
          targetRow.scrollIntoView({ behavior: "smooth", block: "center" });
        }
      }
    }, [isLoading, highlightRow]);

    if (isLoading) {
      return <Typography>Loading Excel data...</Typography>;
    }

    return (
      <TableContainer
        component={Paper}
        sx={{ mt: 2, maxHeight: "100%", overflow: "auto" }}
      >
        <Table ref={tableRef} stickyHeader>
          <TableHead>
            <TableRow>
              {columns.map((col, idx) => (
                <TableCell
                  key={idx}
                  sx={{
                    fontWeight: "bold",
                    backgroundColor: "#f5f5f5",
                    border: "1px solid #ccc",
                  }}
                >
                  {col}
                </TableCell>
              ))}
            </TableRow>
          </TableHead>
          <TableBody>
            {rows.map((row, rIdx) => {
              const excelRowNumber = rIdx; // Excel row index (1-based + header+hiddenrow)
              const isHighlighted = highlightRow === excelRowNumber;

              return (
                <TableRow
                  key={rIdx}
                  id={`row-${rIdx}`}
                  sx={{
                    backgroundColor: isHighlighted ? "#e3f2fd" : "inherit",
                  }}
                >
                  {columns.map((_, cIdx) => (
                    <TableCell key={cIdx} sx={{ border: "1px solid #ccc" }}>
                      {row[cIdx]}
                    </TableCell>
                  ))}
                </TableRow>
              );
            })}
          </TableBody>
        </Table>
      </TableContainer>
    );
  };

  useEffect(() => {
    if (chatHistory.length > 0) {
      const latestMessage = chatHistory[chatHistory.length - 1];

      // ✅ Only add user-typed questions to the sidebar
      if (
        latestMessage.sender === "user" &&
        latestMessage.query &&
        !latestMessage.selectedQuestion
      ) {
        const questionAlreadyExists = Object.values(sidebarQuestions).some(
          (category) =>
            category.some((item) => item.question === latestMessage.query)
        );

        if (!questionAlreadyExists) {
          // dispatch(addSidebarQuestionUI(latestMessage.query));
          dispatch(
            addSidebarQuestionUI({
              question: latestMessage.query,
              session_id: sessionId,
            })
          );
        }
      }
    }
  }, [chatHistory]);
  // useEffect(() => {
  //     if (chatHistory.length > 0) {
  //         const latestMessage = chatHistory[chatHistory.length - 1];
  //         if (latestMessage.sender === "user" && latestMessage.query && !latestMessage.selectedQuestion) {
  //             dispatch(addSidebarQuestionUI({
  //                 question: latestMessage.query,
  //                 session_id: sessionId
  //             }));
  //         }
  //     }
  // }, [chatHistory]);

  const handleAddFile = (event) => {
    const selectedFiles = Array.from(event.target.files);
    if (files.length + selectedFiles.length > 5) {
      alert("You can upload a maximum of 5 files.");
      return;
    }
    setFiles([...files, ...selectedFiles]);
  };

  const handleRemoveFile = (index) => {
    const updatedFiles = files.filter((_, i) => i !== index);
    setFiles(updatedFiles);
  };

  // File Type Icons
  const fileIcons = {
    pdf: pdfImage,
    docx: docxImage,
    xlsx: excelImage,
    csv: excelImage,
    pptx: pptImage,
    ppt: pptImage,
    txt: txtImage,
    default: "/icons/file-icon.png",
  };

  // Function to get the file icon based on extension
  const getFileIcon = (fileName) => {
    const ext = fileName?.split(".").pop().toLowerCase();
    return fileIcons[ext] || fileIcons.default;
  };

  // const pdfByNameMutation = useMutation({
  //     mutationFn: fetchPdfByName,
  //     onSuccess: (data, variables) => {
  //         try {
  //             const pdfBlob = new Blob([data], { type: "application/pdf" });
  //             let pdfUrl = URL.createObjectURL(pdfBlob);

  //             // Check if it's a PDF and label is Page
  //             if (
  //                 variables?.filename?.toLowerCase().endsWith(".pdf") &&
  //                 variables?.label?.toLowerCase() === "page" &&
  //                 variables?.position
  //             ) {
  //                 pdfUrl += `#page=${variables.position}`;
  //             }

  //             setSelectedPdf(pdfUrl);
  //             setOpenModal(true);
  //         } catch (error) {
  //             console.error("Error displaying the PDF:", error);
  //         }
  //     },
  //     onError: (error) => {
  //         console.error("Failed to fetch the PDF by name:", error);
  //     },
  // });

  const pdfByNameMutation = useMutation({
    mutationFn: fetchPdfByName,
    onSuccess: (data, variables) => {
      try {
        // Ensure that the filename is provided, and if it's a PDF, default to page 1
        let fileUrl = "";
        const extension = variables?.filename?.split(".").pop().toLowerCase();
        const mimeType = getMimeType(extension);

        const blob = new Blob([data], { type: mimeType });
        fileUrl = URL.createObjectURL(blob);

        // If the file is a PDF and no page is provided, default to page 1
        if (extension === "pdf" && !variables.page) {
          fileUrl += "#page=1"; // Default to page 1
        } else if (variables.page) {
          // Append page number if provided
          fileUrl += `#page=${variables.page}`;
        }

        // Set the selected file state for opening the modal
        setSelectedFile({
          fileType: extension,
          filePath: fileUrl,
          fileName: variables?.filename,
          fileBlob: blob, // Needed for ExcelViewer
          row: variables.row || null,
        });

        console.log("🧾 selectedFile:", selectedFile);

        // Open the modal to display the PDF
        setOpenModal(true);
      } catch (error) {
        console.error("Error displaying the file:", error);
      }
    },
    onError: (error) => {
      console.error("Failed to fetch the file:", error);
      if (error.response && error.response.status === 404) {
        // setErrorMessage("❌ File not found (404).");
        toast.error("File not found");
      } else {
        // setErrorMessage("⚠️ An unexpected error occurred.");
        toast.error("Network error");
      }
      // setErrorOpen(true);
    },
  });

  const getMimeType = (extension) => {
    switch (extension) {
      case "pdf":
        return "application/pdf";
      case "doc":
        return "application/msword";
      case "docx":
        return "application/vnd.openxmlformats-officedocument.wordprocessingml.document";
      case "xls":
        return "application/vnd.ms-excel";
      case "xlsx":
        return "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";
      case "csv":
        return "text/csv";
      case "txt":
        return "text/plain";
      default:
        return "application/octet-stream";
    }
  };

  const pdfMutation = useMutation({
    mutationFn: fetchPdfFile, // API function to fetch the PDF
    onSuccess: (data, variables) => {
      try {
        // Convert received binary data (Blob) into a URL
        const pdfBlob = new Blob([data], { type: "application/pdf" });
        let pdfUrl = URL.createObjectURL(pdfBlob);

        // Append page number if provided
        if (variables.page) {
          pdfUrl += `#page=${variables.page}`;
        }

        // Set the PDF URL and open the modal
        setSelectedPdf(pdfUrl);
        setOpenModal(true);
      } catch (error) {
        console.error("Error processing PDF:", error);
      }
    },
    onError: (error) => {
      console.error("Failed to fetch the PDF file:", error);
    },
  });

  const handleOpenPdf = (source) => {
    pdfMutation.mutate({
      pdfName: source.title,
      page: source.page,
      source_documents: {
        [source.title]: [
          {
            content: source.content,
            page: source.page,
          },
        ],
      },
    });
  };

  const handleOpenPdfName = (filename) => {
    const payload = {
      filename,
    };

    // if (label && position !== undefined) {
    //     payload[label.toLowerCase()] = position; // example: { page: 7 }
    // } else if (filename?.toLowerCase().endsWith('.pdf')) {
    //     payload.page = 1; // default to page 1 for PDFs
    // }

    pdfByNameMutation.mutate(payload);

    // pdfByNameMutation.mutate({
    //     filename,  // ✅ only sent to

    //     // page       // ✅ used only for frontend page navigation
    //     [label.toLowerCase()]: position  // example: { page: 3 } or { row: 5 }
    // });

    // pdfByNameMutation.mutate({
    //     filename,
    //     label,     // e.g. "Page", "Row", or "Line"
    //     position,  // number (e.g., 3, 45, etc.)
    // });
  };

  const handleCloseModal = () => {
    setOpenModal(false);
    setSelectedPdf(null);
  };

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
  // const [showChat, setShowChat] = useState(false);
  // const [showChat, setShowChat] = useState(chatHistory.length > 0);
  // useEffect(() => {
  //     console.log("Query Client:", queryClient);
  // },[])
  useEffect(() => {
    if (chatContainerRef.current) {
      chatContainerRef.current.scrollTop =
        chatContainerRef.current.scrollHeight;
    }
  }, [chatHistory]);

  const handleRewrite = (queryToRewrite) => {
    if (!queryToRewrite) return; // Prevent empty queries

    // Dispatch the mutation to re-send the query
    mutation.mutate(queryToRewrite);
  };

  console.log("slideAnimation showChat:", showChat);
  // const slideAnimation = useSpring({
  //   transform: showChat ? `translateY(-0.5em)` : "translateY(0em)",
  //   config: { mass: 1, tension: 120, friction: 26 },

  //   // ✅ give plain CSS values (based on isMobile)
  //   position: "fixed",
  //   bottom: showChat ? (isMobile ? 0 : "auto") : isMobile ? 0 : "auto",
  //   marginBottom: showChat ? (isMobile ? "0.5em" : 0) : isMobile ? "0.5em" : 0,
  //   width: isMobile ? "100%" : "auto",
  // //   maxWidth: isMobile ? "100%" : "52em",
  // });

  const layoutStyles = {
    position: "fixed",
    bottom: showChat ? (isMobile ? 0 : "auto") : isMobile ? 0 : "auto",
    marginBottom: showChat
      ? isMobile
        ? "3.5em"
        : "0.5em"
      : isMobile
      ? "3.5em"
      : null,
    width: showChat ? (isMobile ? "80%" : "63%") : isMobile ? "80%" : "40%",
    maxWidth: showChat ? "52em" : null,
  };

  const slideAnimation = useSpring({
    transform: showChat ? `translateY(-0.5em)` : "translateY(0em)",
    config: { mass: 1, tension: 120, friction: 26 },
    //   position: showChat ? "absolute" : "relative" , // Fix it to the bottom
    //   bottom: showChat ? 0 :null , // Ensure it's at the bottom
    //   marginBottom: showChat ? "0.5em" : null ,
    //   width: showChat ? "100%" : null,
    //   maxWidth: showChat ? "52em" : null ,
  });

  // without image
  // const mutation = useMutation({
  //     mutationFn: (question) => {
  //         const module = selectedModule;
  //         dispatch(setLoading(true));
  //         return new Promise((resolve, reject) => {
  //             fetchChatResponse(question, module, token,(data) => {
  //                 console.log(token);
  //                 if (data.status === "streaming") {
  //                     dispatch(setLoading(false));

  //                     if (data.source) {
  //                         const formattedSources = Object.entries(data.source).flatMap(([fileName, contents]) =>
  //                             contents.map(content => ({
  //                                 title: fileName,
  //                                 content: content.content,  // Store content
  //                                 page: content.page         // Store page number
  //                             }))
  //                         );

  //                         dispatch(updateSources(formattedSources));
  //                     } else if (data.answer) {
  //                         dispatch(updateLastMessage(data.answer));
  //                     }
  //                 } else if (data.status === "complete") {
  //                     dispatch(updateMessageStatus("completed")); // ✅ Update status to "completed"
  //                     resolve();
  //                 }
  //             }).catch((error) => {
  //                 reject(error);
  //             });
  //         }).finally(() => {
  //             dispatch(setLoading(false));
  //         });
  //     },
  //     onError: () => {
  //         dispatch(setLoading(false));
  //         dispatch(updateLastMessage("⚠️ Error: Something went wrong. Please try again later."));
  //     },
  // });

  const normalizeResponse = (data) => {
    const response = [];

    if (data.answer) {
      response.push({ type: "text", content: data.answer });
    }

    if (data.image) {
      const imageData = data.image.startsWith("data:image")
        ? data.image
        : `data:image/png;base64,${data.image}`;

      response.push({ type: "image", content: imageData });
    }

    return response;
  };

  useEffect(() => {
    // Dispatch the selected question (so that the user sees it on the sidebar)
    if (selectedQuestion) {
      // setShowChat(true);
      dispatch(setShowChat(true));

      // Dispatch loading and clear previous errors
      dispatch(setLoading(true));
      dispatch(clearError());

      // Create a new message object
      // const newMessage = {
      //     query: selectedQuestion,
      //     selectedQuestion: true,              //  a flag to identify source

      //     sender: "user",
      //     response: [],
      //     image: " "
      //     // response: "",  // Placeholder for response
      //     // sources: [],
      // };
      
      dispatch(clearChatHistory()); // <-- You need to define this action in your slice

      // Add the message to chat history
      // dispatch(addMessage(newMessage));

      mutationAnsOnSideBar.mutate(selectedQuestion);
    }
    // Create a new message object
  }, [selectedQuestion]); // Runs every time the selectedQuestion changes

  const mutationAnsOnSideBar = useMutation({
    mutationFn: async (selectedQuestion) => {
      const module = selectedModule;
      dispatch(setLoading(true));

      try {
        const data = await fetchAnsOnclickQue(selectedQuestion, token, userid); // Await the result

        console.log(selectedQuestion);

        console.log("homepage answer starting in the method------", data);

        // if (data.status === "streaming") {
        dispatch(setLoading(false));
        // dispatch(updateLastMessage({ type: "text", content: data.answer }));

        console.log(
          "homepage answer starting in the method------",
          data.chat_entries?.[0]?.answer
        );
        const entries = data.chat_entries || [];

        for (const entry of entries) {
          // 1. Dispatch the user message with query
          const newMessage = {
            query: entry.question || selectedQuestion,
            selectedQuestion: true,
            sender: "user",
            response: [],
            image: "",
          };
          dispatch(addMessage(newMessage));

          // Handle sources, if provided
          if (entry.source) {
            const formattedSources = Object.entries(entry.source).flatMap(
              ([fileName, contents]) =>
                contents.map((content) => ({
                  title: fileName,
                  content: content.content, // Store content
                  page: content.page, // Store page number
                }))
            );
            dispatch(updateSources(formattedSources));
          }

          // if (data && (data.answer || data.image)) {
          if (entry.answer || entry.image) {
            const normalizedResponse = normalizeResponse(entry);
            dispatch(updateLastMessage(normalizedResponse));
            dispatch(updateMessageStatus("completed"));
          }
        }
        dispatch(updateMessageStatus("completed"));
      } catch (error) {
        // Catch any errors from the fetch or processing
        console.error("Error fetching answer:", error);
        dispatch(
          updateLastMessage({
            type: "text",
            content: "⚠️ Error: Something went wrong. Please try again later.",
          })
        );
        dispatch(updateMessageStatus("completed"));
      } finally {
        dispatch(setLoading(false)); // Always set loading to false in finally
      }
    },
    onError: (error) => {
      console.error("Mutation error:", error);
      dispatch(setLoading(false));
      dispatch(
        updateLastMessage({
          type: "text",
          content: "⚠️ Error: Something went wrong. Please try again later.",
        })
      );
      dispatch(updateMessageStatus("completed"));
    },
  });

  //with image render logic
  const mutation = useMutation({
    mutationFn: ({ question, signal }) => {
      const module = selectedModule;
      dispatch(setLoading(true));
      const session_id = selectedQuestion ? selectedQuestion : sessionId;

      return new Promise((resolve, reject) => {
        fetchChatResponse(
          question,
          module,
          token,
          session_id,
          userid,
          (data) => {
            // ✅ Handle execution_started even if answer is empty
            if (data.status == "execution_started") {
              dispatch(setImageGenerating(true));
              dispatch(
                updateLastMessage({
                  type: "code",
                  content: data.answer || "",
                })
              );
            }

            if (data.status === "streaming") {
              dispatch(setLoading(false));

              if (data.source) {
                // const formattedSources = Object.entries(data.source).flatMap(([fileName, contents]) =>
                //     contents.map(content => ({
                //         title: fileName,
                //         content: content.content,
                //         page: content.page
                //     }))
                // );
                let formattedSources;

                if (Array.isArray(data.source)) {
                  // If it's an array of file names (strings), just assign title
                  formattedSources = data.source.map((fileName) => ({
                    title: fileName,
                    content: "", // optional, or a placeholder if you want
                    page: null,
                  }));
                } else {
                  // original format where source is an object with fileName: [{content, page}]
                  formattedSources = Object.entries(data.source).flatMap(
                    ([fileName, contents]) =>
                      contents.map((content) => ({
                        title: fileName,
                        content: content.content,
                        page: content.page,
                      }))
                  );
                }

                dispatch(updateSources(formattedSources));
              }

              if (data.answer) {
                dispatch(
                  updateLastMessage({ type: "text", content: data.answer })
                );
              }
            } else if (data.status === "image_generated") {
              const base64Image = data.image.startsWith(
                "data:image/png;base64,"
              )
                ? data.image
                : "data:image/png;base64," + data.image;
              dispatch(setImageGenerating(false));

              dispatch(
                updateLastMessage({ type: "image", content: base64Image })
              );
            } else if (data.status === "code_error") {
              dispatch(setImageGenerating(false)); // Stop loading spinner if there's an error

              dispatch(
                updateLastMessage({
                  type: "error",
                  content:
                    data.error ||
                    "⚠️ Failed to generate image. Please try again.",
                })
              );
              dispatch(updateMessageStatus("error"));
            }

            // else if (data.status === "complete") {
            else if (data.status === "stream_complete") {
              dispatch(updateMessageStatus("completed"));
              resolve();
            }
          },
          signal
        ).catch((error) => {
          // reject(error);
          if (error.name === "AbortError") {
            // expected: user clicked Stop
            resolve(); // silently succeed
          } else {
            reject(error); // actual network or server error
          }
        });
      }).finally(() => {
        dispatch(setLoading(false));
      });
    },

    onError: (error) => {
      dispatch(setLoading(false));

      dispatch(
        updateLastMessage({
          type: "text",
          content: "⚠️ Error: Something went wrong. Please try again later.",
        })
      );

      if (error.name === "AbortError") return; // Don't show error UI
    },
  });

  // const handleUserQuery = (userInput) => {
  //     dispatch(addMessage({ text: userInput, type: "user" }));
  //     dispatch(addMessage({ text: "", type: "bot" })); // Placeholder for bot message
  //     mutation.mutate(userInput);
  // };
  const handleStop = async () => {
    if (abortController) {
      abortController.abort();
      dispatch(setIsResponding(false));
      setAbortController(null);

      dispatch(setIsStreaming(false));
      dispatch(setLoading(false));
    }
  };

  const handleSendMessage = () => {
    if (!query.trim()) return;

    const controller = new AbortController();
    setAbortController(controller);

    // const requestId = crypto.randomUUID();
    // setRequestId(requestId);

    dispatch(setIsStreaming(true));
    dispatch(setIsResponding(true)); // for controller

    // setShowChat(true);
    dispatch(setShowChat(true));

    // Dispatch loading and clear previous errors
    dispatch(setLoading(true));
    dispatch(clearError());

    // Create a new message object
    const newMessage = {
      query: query,
      sender: "user",
      response: [],
      externalsources: selectedWeb ? [] : undefined, // Only set if using external
      // response: "",  // Placeholder for response
      sources: [],
    };
    // dispatch(clearChatHistory()); // <-- You need to define this action in your slice
    // Add the message to chat history
    dispatch(addMessage(newMessage));

    const cleanup = () => {
      dispatch(setIsResponding(false));
      dispatch(setIsStreaming(false)); // 🔓 re-enable UI
      // setRequestId(null); // ✅ reset after done
    };
    // Trigger API Call for Streaming Response
    // mutation.mutate(query);

    // Trigger appropriate API
    if (selectedWeb) {
      mutationExtSource.mutate(
        { question: query, signal: controller.signal },

        {
          onSuccess: cleanup,
          onError: cleanup,
          // meta: { signal: controller.signal }, // 👈 inject signal via meta or directly
        }
      );
    } else {
      mutation.mutate(
        { question: query, signal: controller.signal },

        {
          onSuccess: cleanup,
          onError: cleanup,
        }
      );
    }
    // Clear input fields
    setQuery("");
    setFiles([]);
  };

  const handleModuleChange = (event) => {
    // dispatch(setSelectedModule(event.target.value)); // ✅ Update Redux state when selecting a module
    // console.log("Selected Module:", event.target.value);
    const newModule = event.target.value; // ✅ define newModule properly

    dispatch(setSelectedModule(newModule)); // Update Redux state
    console.log("Selected Module:", newModule);

    if (newModule !== "") {
      setSelectedWeb(false); // Reset external source toggle
    }
  };

  const mutationExtSource = useMutation({
    mutationFn: ({ question, signal }) => {
      dispatch(setLoading(true));
      // dispatch(setExternalLoading(true));

      return new Promise((resolve, reject) => {
        fetchAnswerFromExternalSource(
          question,
          sessionId,
          token,
          userid,
          selectedSpeed,
          selectedFocusCode,
          selectedContext,
          (data) => {
            console.log("selected focus code", selectedFocusCode);
            // console.log(token);
            if (data.status == "execution_started") {
              dispatch(setImageGenerating(true));
              dispatch(
                updateLastMessage({
                  type: "code",
                  content: data.answer || "",
                })
              );
            }

            if (data.status === "streaming") {
              dispatch(setLoading(false));
              // dispatch(setExternalLoading(false));

              if (data.source) {
                // Split the comma-separated string and trim whitespace
                // const sourceUrls = data.source.split(",").map(url => url.trim());

                // // Format sources to match expected structure
                // const formattedSources = sourceUrls.map(url => ({
                //     title: url,
                //     content: "",  // Optional if you don’t need to display content
                //     page: null    // Optional if you don’t have page info
                // }));
                const urls = data.source.urls
                  .split("\n") // split by newline
                  .map((line) => line.replace(/^####\s*/, "").trim()) // remove "#### " prefix and trim
                  .filter((url) => url.startsWith("http")); // only keep valid http/https URLs

                const titles = data.source.titles
                  .split("####")
                  .map((t) => t.trim())
                  .filter(Boolean);

                const descriptions = data.source.description
                  ? data.source.description
                      .split("####")
                      .map((desc) => desc.trim())
                      .filter(Boolean)
                  : [];
                const logos = data.source.logo
                  ? data.source.logo.split(",").map((logo) => logo.trim())
                  : [];
                const formattedSources = urls.map((url, index) => ({
                  title: titles[index] || url,
                  url: url,
                  content: descriptions[index] || "",
                  logo: logos[index] || "", // ✅ Pull logo from parsed list

                  page: null,
                }));

                dispatch(updateExternalSources(formattedSources));
                console.log("Formatted Sources:", formattedSources);
              }

              if (data.answer) {
                // dispatch(updateLastMessage(data.answer));
                dispatch(
                  updateLastMessage({ type: "text", content: data.answer })
                );
              }
            } else if (data.status === "image_generated") {
              const base64Image = data.image.startsWith(
                "data:image/png;base64,"
              )
                ? data.image
                : "data:image/png;base64," + data.image;
              dispatch(setImageGenerating(false));

              dispatch(
                updateLastMessage({ type: "image", content: base64Image })
              );
            } else if (data.status === "code_error") {
              dispatch(setImageGenerating(false)); // Stop loading spinner if there's an error

              dispatch(
                updateLastMessage({
                  type: "error",
                  content:
                    data.error ||
                    "⚠️ Failed to generate image. Please try again.",
                })
              );
              dispatch(updateMessageStatus("error"));
            }

            // else if (data.status === "complete") {
            else if (data.status === "stream_complete") {
              dispatch(updateMessageStatus("completed")); // ✅ Update status to "completed"
              dispatch(setIsResponding(false)); // ✅ stop icon goes back to send

              resolve();
            }
          },
          signal
        ).catch((error) => {
          // reject(error);
          if (error.name === "AbortError") {
            // expected: user clicked Stop
            resolve(); // silently succeed
          } else {
            reject(error); // actual network or server error
          }
        });
      }).finally(() => {
        dispatch(setLoading(false));
        // dispatch(setExternalLoading(false));
      });
    },
    onError: (error) => {
      dispatch(setLoading(false));

      dispatch(
        updateLastMessage({
          type: "text",
          content: "⚠️ Error: Something went wrong. Please try again later.",
        })
      );

      if (error.name === "AbortError") return; // Don't show error UI
    },
  });

  // const mutationExtSource = useMutation({
  //     mutationFn: (question) => {
  //         dispatch(setLoading(true));

  //         return new Promise((resolve, reject) => {
  //             fetchAnswerFromExternalSource(question, (data) => {
  //                 handleStreamUpdate(data, dispatch, true);

  //                 if (data.status === "complete") {
  //                     resolve();
  //                 }
  //             }).catch((error) => {
  //                 reject(error);
  //             });
  //         }).finally(() => {
  //             dispatch(setLoading(false));
  //         });
  //     },
  //     onError: () => {
  //         dispatch(setLoading(false));
  //         dispatch(updateLastMessage({ type: "text", content: "⚠️ Error: Something went wrong. Please try again later." }));
  //     },
  // });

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
          overflow: "hidden",
        }}
      >
        {!showChat && (
          <Typography
            variant="h4"
            sx={{
              mb: 3,
              textAlign: "center",
              mt: { xs: 7, xl: 8 }, // Adjusts margin dynamically
              fontSize: {
                xs: "1.2rem",
                sm: "2rem",
              },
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
              // maxWidth: "50em",
              maxWidth: { xs: "100%", sm: "90%", md: "70%", lg: "50em" },

              p: 1,
              backgroundColor: "#fff",
              display: "flex",
              flexDirection: "column",
              flex: 1, // Ensures it takes up the remaining space dynamically
              overflowY: "auto", // Enables scrolling if messages overflow
              maxHeight: showChat ? "calc(100vh - 20em)" : "auto",
             
              minHeight:"20vh",
              /* Hide scrollbar */
              scrollbarWidth: "none", // Firefox
              "&::-webkit-scrollbar": {
                display: "none", // Chrome, Safari, Edge
              },
            }}
           >
            {chatHistory.map((message, index) => {
              const isLatestMessage = index === chatHistory.length - 1; // ✅ Check if it's the latest message
              // const isErrorMessage = message.response.includes("⚠️ Error"); // Check for error in the response
              // const base64ImageRegex = /^data:image\/(png|jpeg|jpg|gif);base64,/;
              const isErrorMessage =
                Array.isArray(message.response) &&
                message.response.some((part) =>
                  part.content.includes("⚠️ Error")
                ); // Check for error in the response
              console.log("Message response:", message.response); // Log message.response here

              return (
                <Box key={index} sx={{ width: "100%", mb: 2 }}>
                  {/* User Query */}
                  <Typography variant="h5" sx={{ fontWeight: "bold", 
                    mb: 1,mt: { xs: 3.5, xl: 0},   }}>
                    {message.query}
                  </Typography>

                  {/*  Show Error Message Only for Latest Message if Error Exists */}
                  {/* {isLatestMessage && message.response.includes("⚠️ Error") && ( */}
                  {isLatestMessage && isErrorMessage && (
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
                      <Typography
                        variant="body1"
                        sx={{ color: "#D32F2F", fontWeight: "bold" }}
                      >
                        {/* {message.response} */}
                        {
                          message.response.find((part) =>
                            part.content.includes("⚠️ Error")
                          ).content
                        }
                      </Typography>
                    </Box>
                  )}

                  {/* ✅ Show ExternalSource Section Only if Available or for Latest Loading Message */}
                  {(message.externalsources?.length > 0 ||
                    (isLatestMessage && externalLoading)) && (
                    <>
                      {/* Header Section */}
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
                          <Typography variant="body1" sx={{ color: "black" }}>
                            External Sources
                          </Typography>
                          <FindInPageIcon sx={{ color: "#00757C" }} />
                        </Box>

                        <Typography variant="body1" sx={{ color: "#00757C" }}>
                          {message.externalsources?.length || "Loading"} Sources
                        </Typography>
                      </Box>

                      {/* Source Cards Section */}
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
                          "&::-webkit-scrollbar-thumb": {
                            backgroundColor: "#aaa",
                            borderRadius: "4px",
                          },
                        }}
                      >
                        {isLatestMessage && externalLoading
                          ? [...Array(3)].map((_, idx) => (
                              <Skeleton
                                key={idx}
                                variant="rectangular"
                                width={220}
                                height={70}
                                sx={{ borderRadius: 3 }}
                              />
                            ))
                          : message.externalsources?.map((source, idx) => (
                              <Tooltip
                                key={idx}
                                title={source.content || ""}
                                arrow
                                placement="bottom"
                                componentsProps={{
                                  tooltip: {
                                    sx: {
                                      backgroundColor: "black",
                                      color: "white",
                                      fontSize: "0.75rem",
                                      borderRadius: "4px",
                                      boxShadow: "0px 2px 8px rgba(0,0,0,0.15)",
                                      maxWidth: 220,
                                      p: 1.2,
                                    },
                                    className: "custom-tooltip", // optional if you want to override with CSS too
                                  },
                                  arrow: {
                                    sx: {
                                      color: "#f9f9f9", // Match tooltip background
                                    },
                                  },
                                }}
                              >
                                <Card
                                  sx={{
                                    display: "flex",
                                    flexDirection: "column",
                                    justifyContent: "flex-start",
                                    // minWidth: 150,
                                    maxWidth: 180,
                                    maxHeight: 50,
                                    borderRadius: 3,
                                    boxShadow: 1,
                                    overflow: "hidden",
                                    p: 2,
                                    flex: "0 0 auto",
                                    cursor: "pointer",
                                    backgroundColor: "#f5f5f5",
                                    textDecoration: "none",
                                  }}
                                  component="a"
                                  href={source.url}
                                  target="_blank"
                                  rel="noopener noreferrer"
                                >
                                  {/* Title */}
                                  <Typography
                                    variant="body1"
                                    sx={{
                                      fontWeight: "bold",
                                      display: "-webkit-box",
                                      WebkitBoxOrient: "vertical",
                                      WebkitLineClamp: 2,
                                      overflow: "hidden",
                                      textOverflow: "ellipsis",
                                      whiteSpace: "normal",
                                      color: "black",
                                      mb: 1,
                                    }}
                                  >
                                    {source.title}
                                  </Typography>

                                  {/* Icon + Hostname */}
                                  <Box
                                    sx={{
                                      display: "flex",
                                      alignItems: "center",
                                      gap: 1,
                                    }}
                                  >
                                    {source.logo &&
                                    source.logo.trim() !== "" ? (
                                      <img
                                        src={source.logo}
                                        alt="logo"
                                        width={16}
                                        height={16}
                                        style={{
                                          borderRadius: "2px",
                                          objectFit: "contain",
                                        }}
                                        onError={(e) => {
                                          e.target.style.display = "none";
                                        }} // fallback if logo fails
                                      />
                                    ) : (
                                      <PublicIcon
                                        sx={{ fontSize: 16, color: "#00757C" }}
                                      />
                                    )}
                                    {/* <PublicIcon sx={{ fontSize: 16, color: "#00757C" }} /> */}
                                    <Typography
                                      variant="caption"
                                      sx={{ color: "#00757C", fontWeight: 500 }}
                                    >
                                      {/* {new URL(source.url).hostname.replace("www.", "")} */}
                                      {(() => {
                                        try {
                                          return new URL(
                                            source.url
                                          ).hostname.replace("www.", "");
                                        } catch {
                                          return "Invalid URL";
                                        }
                                      })()}
                                    </Typography>
                                  </Box>
                                </Card>
                              </Tooltip>
                            ))}
                      </Box>
                    </>
                  )}

                  {/* ✅ Show Source Section Only if Available or for Latest Loading Message */}
                  {(message.sources?.length > 0 ||
                    (isLatestMessage && loading)) && (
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
                          Source Documents
                        </Typography>
                        <FindInPageIcon sx={{ color: "#00757C" }} />
                      </Box>

                      <Typography variant="body1" sx={{ color: "#00757C" }}>
                        {message.sources?.length || "Loading"} Sources
                      </Typography>
                    </Box>
                  )}

                  {/* ✅ Source Document Cards (Only for Latest Message when loading) */}
                  {(message.sources?.length > 0 ||
                    (isLatestMessage && loading)) && (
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
                        "&::-webkit-scrollbar-thumb": {
                          backgroundColor: "#aaa",
                          borderRadius: "4px",
                        },
                      }}
                    >
                      {isLatestMessage && loading
                        ? [...Array(3)].map((_, idx) => (
                            <Skeleton
                              key={idx}
                              variant="rectangular"
                              width={220}
                              height={70}
                              sx={{ borderRadius: 3 }}
                            />
                          ))
                        : message.sources?.map((source, idx) => (
                            <Card
                              key={idx}
                              sx={{
                                display: "flex",
                                alignItems: "center",
                                // minWidth: 220,
                                 minWidth: { xs: 160, sm: 220 }, // smaller cards on mobile
                                maxWidth: 260,
                                borderRadius: 3,
                                height: "100%",
                                boxShadow: 1,
                                p: 1,
                                flex: "0 0 auto",
                                cursor: "pointer",
                                backgroundColor: "#f5f5f5",
                              }}
                              // onClick={() => handleOpenPdf(source)}
                              onClick={() => handleOpenPdfName(source.title)}
                            >
                              <Box
                                // component="img"
                                // src={getFileIcon(source.title)}
                                // alt="File Icon"
                                sx={{
                                  width: "auto",
                                  height: "auto",
                                  borderRadius: "10px",
                                  objectFit: "contain",
                                  mr: 2,
                                }}
                              />
                              <CardContent
                                sx={{
                                  display: "flex",
                                  alignItems: "center", // ✅ Centers text vertically
                                  height: "100%", // ✅ Ensures full height alignment
                                  p: 0,
                                  flex: 1,
                                  overflow: "hidden",
                                }}
                                >
                                <Typography
                                  variant="body1"
                                  sx={{
                                    fontWeight: "bold",
                                    display: "-webkit-box",
                                    WebkitBoxOrient: "vertical",
                                    WebkitLineClamp: 2, // Allows max 2 lines
                                    overflow: "hidden",
                                    textOverflow: "ellipsis",
                                    whiteSpace: "normal",
                                    maxWidth: "100%",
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
                      {/* <ReactMarkdown>{message.response}</ReactMarkdown> */}
                      {/* <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
            table: ({ node, ...props }) => (
                <TableContainer component={Paper} sx={{ my: 2 }}>
                    <Table {...props} />
                </TableContainer>
            ),
            thead: ({ node, ...props }) => <TableHead {...props} />,
            tbody: ({ node, ...props }) => <TableBody {...props} />,
            tr: ({ node, ...props }) => <TableRow {...props} />,
            th: ({ node, ...props }) => (
                <TableCell sx={{ fontWeight: "bold", backgroundColor: "#f5f5f5" }} {...props} />
            ),
            td: ({ node, ...props }) => <TableCell {...props} />,
        }}
     >
        {message.response}
             </ReactMarkdown> */}
                      {Array.isArray(message.response) ? (
                        message.response.map((part, i) =>
                          part.type === "text" ? (
                            <Typography
                              key={i}
                              variant="body1"
                              component="span"
                            >
                              <ReactMarkdown
                                remarkPlugins={[remarkGfm]}
                                components={{
                                  table: ({ node, ...props }) => (
                                    <TableContainer
                                      component={Paper}
                                      sx={{ my: 2 }}
                                    >
                                      <Table {...props} />
                                    </TableContainer>
                                  ),
                                  thead: ({ node, ...props }) => (
                                    <TableHead {...props} />
                                  ),
                                  tbody: ({ node, ...props }) => (
                                    <TableBody {...props} />
                                  ),
                                  tr: ({ node, ...props }) => (
                                    <TableRow {...props} />
                                  ),
                                  th: ({ node, ...props }) => (
                                    <TableCell
                                      sx={{
                                        fontWeight: "bold",
                                        backgroundColor: "#f5f5f5",
                                      }}
                                      {...props}
                                    />
                                  ),
                                  td: ({ node, ...props }) => (
                                    <TableCell {...props} />
                                  ),
                                  a: ({ href, children }) => {
                                    const childArray =
                                      React.Children.toArray(children);
                                    const linkText = childArray
                                      .map((child) => {
                                        if (typeof child === "string")
                                          return child;
                                        if (typeof child === "number")
                                          return child.toString();
                                        if (child?.props?.children) {
                                          return React.Children.toArray(
                                            child.props.children
                                          ).join("");
                                        }
                                        return "";
                                      })
                                      .join("");

                                    const match = linkText.match(
                                      /(.+\.(pdf|docx?|xlsx?|txt|csv))(?:\s*-\s*(Page|Row|Line)\s*(\d+))?/i
                                    );

                                    if (match) {
                                      const fileName = match[1];
                                      const fileType = match[2];
                                      const label = match[3];
                                      const position = parseInt(match[4]);

                                      const handleClick = (e) => {
                                        e.preventDefault();
                                        console.log(
                                          "📄 Clicked reference link"
                                        );
                                        console.log("📁 fileName:", fileName);
                                        console.log("📄 fileType:", fileType);
                                        handleOpenPdfName(
                                          fileName,
                                          label,
                                          position
                                        );
                                      };

                                      return (
                                        <span
                                          onClick={handleClick}
                                          style={{
                                            color: "blue",
                                            textDecoration: "underline",
                                            cursor: "pointer",
                                          }}
                                        >
                                          {linkText}
                                        </span>
                                      );
                                    }

                                    return (
                                      <a
                                        href={href}
                                        target="_blank"
                                        rel="noopener noreferrer"
                                      >
                                        {children}
                                      </a>
                                    );
                                  },
                                }}
                              >
                                {part.content}
                              </ReactMarkdown>
                            </Typography>
                          ) : part.type === "error" ? (
                            <Box
                              key={i}
                              sx={{
                                color: "#D32F2F",
                                fontWeight: "bold",
                                mt: 1,
                              }}
                            >
                              {part.content}
                            </Box>
                          ) : part.type === "image" ? (
                            <Box key={i} sx={{ mt: 2 }}>
                              <img
                                src={part.content}
                                alt="Generated visual"
                                style={{ maxWidth: "100%" }}
                              />
                            </Box>
                          ) : part.type === "code" ? (
                            <Box
                              key={i}
                              sx={{
                                display: "inline-block",
                                mt: 1,
                                px: 1,
                                py: 1,
                                borderRadius: 1,
                                background:
                                  "linear-gradient(90deg,rgba(41, 40, 40, 0.17) 75%,rgba(180, 180, 180, 0.11) 50%,rgb(2, 1, 1) 25%)",
                                backgroundSize: "200% auto",
                                WebkitBackgroundClip: "text",
                                WebkitTextFillColor: "transparent",
                                animation: "shimmerText 2s linear infinite",
                                fontStyle: "italic",
                                fontWeight: 500,
                              }}
                            >
                              {message.imageGenerating &&
                                "Generating Charts..."}
                              {/* {imageGenerating && <CircularProgress size={16} sx={{ ml: 1 }} />} */}
                            </Box>
                          ) : null
                        )
                      ) : (
                        // fallback if response is plain string
                        <Typography variant="body1">
                          {message.response}
                        </Typography>
                      )}
                    </Typography>
                  )}
                  {/* ✅ Buttons only when status is "completed" */}
                  {console.log("message status", message.status)}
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
                        // onClick={() => handleRewrite(message.query)}
                      >
                        <img
                          src={rewrite}
                          alt="Re-write"
                          style={{ width: 20, height: 20, marginRight: 6 }}
                        />
                        <Typography variant="body2" sx={{ color: "gray" }}>
                          Re-write
                        </Typography>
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
                          <Typography variant="body2" sx={{ color: "gray" }}>
                            Copy
                          </Typography>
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
                          <Typography variant="body2" sx={{ color: "gray" }}>
                            Export
                          </Typography>
                        </IconButton>

                        {/* ⭐ Bookmark */}
                        <IconButton
                          onClick={() => setOpenBookmarkModal(true)}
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
                          <Typography variant="body2" sx={{ color: "gray" }}>
                            Bookmark
                          </Typography>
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
            maxWidth: { xs: "100%", sm: "52em" },
            display: "flex",
            justifyContent: "center", // Ensures alignment
          }}
        >
          <animated.div
            style={{
              width: "100%",
              ...slideAnimation,
              ...layoutStyles,
            }}
          >
            <Box
              sx={{
                width: "100%",
                // maxWidth: "50em",
                maxWidth: { xs: "100%", sm: "52em" },
                border: "1px solid #0A9396",
                borderRadius: "2em",
                display: "flex",
                flexDirection: "column",
                // height: "100%",
                minWidth: 0,
                p: { xs: 1.5, sm: 2 },
                backgroundColor: "#fff",
                mt: 0.1,
                overflow: "hidden",
     
              }}
             >
              {/* File Previews (Above Input) */}
              {files.length > 0 && (
                <Box sx={{ display: "flex", flexWrap: "wrap", gap: 1, mb: 1 }}>
                  {files.length > 0 && (
                    <Box
                      sx={{ display: "flex", flexWrap: "wrap", gap: 1, mb: 1 }}
                    >
                      {files.map((file, index) => (
                        <Card
                          key={index}
                          sx={{
                            display: "flex",
                            alignItems: "center",
                            minWidth: 100,
                            maxWidth: 220,
                            borderRadius: 3,
                            height: 50,
                            boxShadow: 1,
                            p: 0.2,
                            flex: "0 0 auto",
                            backgroundColor: "#f5f5f5",
                          }}
                        >
                          {/* File Type Icon */}
                          <Box
                            component="img"
                            src={getFileIcon(file.name)}
                            alt="File Icon"
                            sx={{
                              width: 40,
                              height: 40,
                              borderRadius: "10px",
                              objectFit: "contain",
                              mr: 2,
                            }}
                          />

                          {/* File Name */}
                          <CardContent
                            sx={{
                              display: "flex",
                              alignItems: "center",
                              height: "100%",
                              p: 0,
                              flex: 1,
                              overflow: "hidden",
                            }}
                          >
                            <Tooltip title={file.name}>
                              <Typography
                                variant="body1"
                                sx={{
                                  fontWeight: "bold",
                                  display: "-webkit-box",
                                  WebkitBoxOrient: "vertical",
                                  WebkitLineClamp: 2, // Limits to 2 lines
                                  overflow: "hidden",
                                  textOverflow: "ellipsis",
                                  whiteSpace: "normal",
                                  maxWidth: "100%",
                                }}
                              >
                                {file.name}
                              </Typography>
                            </Tooltip>
                          </CardContent>

                          {/* Remove Button */}
                          <IconButton
                            size="small"
                            sx={{
                              ml: 1,
                              bgcolor: "#ff0000",
                              color: "white",
                              "&:hover": { bgcolor: "#cc0000" },
                            }}
                            onClick={() => handleRemoveFile(index)}
                          >
                            <CloseIcon sx={{ fontSize: 16 }} />
                          </IconButton>
                        </Card>
                      ))}
                    </Box>
                  )}
                </Box>
              )}

              <TextField
                fullWidth
                variant="outlined"
                placeholder="Ask your question here..."
                multiline
                value={query}
                disabled={isResponding} // disables typing
                onChange={(e) => setQuery(e.target.value)}
                onKeyDown={(event) => {
                  if (event.key === "Enter" && query.trim()) {
                    event.preventDefault(); // Prevents new line in multiline
                    // handleSendMessage();
                    if (!isResponding && query.trim()) {
                      handleSendMessage(); // Only sends if not responding
                    }
                  }
                }}
                minRows={2}
                sx={{
                  backgroundColor: "#fff",
                  borderRadius: "8px",
                  "& fieldset": { border: "none" },
                  width: "100%", // makes it always fit parent 
                  maxWidth: "100%", //prevents overflow
                  boxSizing: "border-box", //  ensures padding/border don’t cut width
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
                  // sx={{
                  //   display: "flex",
                  //   gap: 2,
                  //   alignItems: "center",
                  //   maxWidth: "50%", // Limits width so it doesn’t stretch too much
                  //   flexWrap: "nowrap", // Prevents wrapping
                  // }}
                  sx={{
                    display: "flex",
                    flexDirection: { xs: "row", sm: "row" }, // stack vertically on mobile, row on tablet/desktop
                    gap: { xs: 0.5, sm: 2 }, // smaller gap on mobile
                    alignItems: { xs: "center", sm: "center" }, // full width on mobile, center align on larger
                    width: { xs: "auto", sm: "auto" }, // full width on mobile
                    maxWidth: { xs: "43%", sm: "80%", md: "60%", lg: "50%" }, // control max width on larger screens
                    flexWrap: "nowrap",
                  }}
                >
                  <FormControl
                    size="small"
                    // fullWidth={true} // ✅ will take full width on mobile because of Box styles
                    onClick={() => dispatch(setSelectedWeb(false))} // ✅ Toggle off external
                    sx={{
                      // minWidth: 150,
                      "& .MuiOutlinedInput-root": {
                        //target the outer container of select input
                        backgroundColor: !selectedWeb ? "#f5f5f5" : "#fff", // selected background
                        // borderColor: !selectedWeb ? '#00757C' : '#ccc',      // selected border

                        // ✅ Thicker border
                        transition: "all 0.2s ease",
                        "&:hover": {
                          backgroundColor: "#f0f0f0", // ✅ Hover bg here only for full root i/p area
                        },
                        "&:hover .MuiOutlinedInput-notchedOutline": {
                          borderColor: "#00757C",
                          borderWidth: "1px", //  Hover effect specifically on the border layer
                        },
                        "&.Mui-focused .MuiOutlinedInput-notchedOutline": {
                          borderColor: "#00757C",
                          // borderWidth: '1px',                          // focused border while click on select
                          borderWidth: !selectedWeb ? "3px" : "1px",
                        },
                      },
                      "& .MuiOutlinedInput-notchedOutline": {
                        borderColor: !selectedWeb ? "#00757C" : "#ccc", // border by default
                        borderWidth: !selectedWeb ? "3px" : "1px",
                      },
                      "& .MuiInputLabel-root": {
                        color: !selectedWeb ? "#00757C" : "rgba(0, 0, 0, 0.6)",
                        fontWeight: !selectedWeb ? "bold" : "normal",
                      },
                    }}
                  >
                    <InputLabel>Module</InputLabel>
                    <Select
                      label="Category"
                      value={selectedModule}
                      // value={selectedModule || ''}
                      onChange={(e) => {
                        handleModuleChange(e); // your existing handler
                        dispatch(setSelectedWeb(false)); //  force highlight on change
                      }}
                      displayEmpty
                      disabled={selectedWeb} // disable select when selectedWeb is true
                   
                    >
                      {moduleList.length === 0 ? (
                        <MenuItem disabled>Loading...</MenuItem>
                      ) : (
                        moduleList.map((moduleName) => (
                          <MenuItem key={moduleName} value={moduleName}>
                            {moduleName}
                          </MenuItem>
                        ))
                      )}
                    </Select>
                  </FormControl>

                  {/* {External Search} */}
                  <Tooltip
                    title="Search from Web"
                    arrow
                    componentsProps={{
                      tooltip: {
                        sx: {
                          backgroundColor: "#004b5c", // dark teal background
                          color: "#fff", // white text
                          fontSize: "14px", // adjust text size
                          padding: "8px 12px", // space inside tooltip
                          borderRadius: "8px", // rounded corners
                          boxShadow: 3, // elevation
                          "& .MuiTooltip-arrow": {
                            color: "#004b5c", // ✅ Correct way to style the arrow
                          },
                        },
                      },
                    }}
                  >
                    <ToggleButton
                      value="external"
                      selected={selectedWeb}
                      onChange={async () => {
                        dispatch(setSelectedWeb(!selectedWeb));
                        if (!selectedWeb && focusOptions.length === 0) {
                          try {
                            const data = await fetchWebsites();

                            const iconMap = {
                              all: <PublicIcon />,
                              google_scholar: <SchoolIcon />,
                              world_bank: <AccountBalanceIcon />,
                              wits: <InsertChartIcon />,
                              imf: <TimelineIcon />,
                              mospi: <PieChartIcon />,
                            };

                            const mappedOptions = data.map((item) => ({
                              code: item.code,
                              name: item.name,
                              description: item.description,
                              icon: iconMap[item.code] || <PublicIcon />,
                            }));

                            setFocusOptions(mappedOptions); // ✅ store for future
                            // ✅ Set first item as default
                            if (mappedOptions.length > 0) {
                              setSelectedFocus(mappedOptions[0].name);
                              dispatch(
                                setSelectedFocusCode(mappedOptions[0].code)
                              );
                            }
                          } catch (error) {
                            console.error(
                              "Error fetching focus options:",
                              error
                            );
                          }
                        } else if (selectedWeb) {
                          // If Search is disabled
                          setSelectedFocus(null);
                          dispatch(setSelectedFocusCode(null));
                          dispatch(setSelectedContext(null));
                          setFocusOptions([]); // optional: reset list
                        }
                      }}
                      // onChange={handleToggleChangeExternal}
                      sx={{
                        display: "flex",
                        alignItems: "center",
                        gap: 1.5,
                        borderRadius: "50px", // ✅ Fully rounded corners
                        px: 2,
                        py: 1,
                        border: selectedWeb
                          ? "3px solid #00757C"
                          : "1px solid #ccc",
                        backgroundColor: selectedWeb
                          ? "#e0f7fa"
                          : "transparent", // match FormControl active

                        "&:hover": {
                          border: "1px solid #00757C",
                          backgroundColor: "#f0f0f0", // match FormControl hover
                        },
                      }}
                    >
                      {/* 🌐 Web Icon */}
                      <PublicIcon
                        sx={{ color: selectedWeb ? "#00757C" : "#555" }}
                      />

                      {/* Text */}
                      <Box
                        sx={{
                          fontWeight: "bold",
                          color: selectedWeb ? "#00757C" : "#333",
                          display: { xs: "none", sm: "none", md: "block " }, // 👈 hide on mobile
                        }}
                      >
                        Search
                      </Box>

                      {/* Expanded section inside the same button */}

                      {/* Hidden Radio */}
                      <Radio checked={selectedWeb} sx={{ display: "none" }} />
                    </ToggleButton>
                  </Tooltip>

                  {selectedWeb && answer && (
                    <Box mt={2} sx={{ fontStyle: "italic", color: "#333" }}>
                      Answer: {answer}
                    </Box>
                  )}
                </Box>

                {selectedWeb && (
                  <>
                    <Box sx={{ flexGrow: 100 }} />
                    <Box display="flex" alignItems="center" gap={1}>
                      <Tooltip
                        title="FOCUS"
                        arrow
                        componentsProps={{
                          tooltip: {
                            sx: {
                              backgroundColor: "#004b5c", // dark teal background
                              color: "#fff", // white text
                              fontSize: "14px", // adjust text size
                              padding: "8px 12px", // space inside tooltip
                              borderRadius: "8px", // rounded corners
                              boxShadow: 3, // elevation
                              "& .MuiTooltip-arrow": {
                                color: "#004b5c", // ✅ Correct way to style the arrow
                              },
                            },
                          },
                        }}
                      >
                        <Box
                          sx={{
                            display: "flex",
                            alignItems: "center",
                            gap: 1,
                            // border: selectedFocus ? "2px solid #00757C" : "1px solid #ccc",
                            border: "none",
                            cursor: "pointer",
                            // bgcolor: selectedFocus ? "#e0f7fa" : "#fff"
                          }}
                          onClick={(e) => setFocusAnchorEl(e.currentTarget)}
                          // onClick={handleFocusClick}
                        >
                          <CenterFocusStrongIcon
                            sx={{
                              fontSize: 18,
                              color: "#00757C",
                              ml: { xs: 1, sm: 2, md: 3 },
                            }}
                          />
                          <Typography
                            variant="body2"
                            sx={{ color: "#00757C", fontWeight: "bold" }}
                          >
                            Focus
                          </Typography>
                        </Box>
                      </Tooltip>
                    </Box>
                    <Box
                      onClick={(e) => {
                        e.stopPropagation();
                        setAnchorEl(e.currentTarget);
                      }}
                      sx={{
                        display: "flex",
                        alignItems: "center",
                        cursor: "pointer",
                      }}
                    >
                      {/* <Tooltip
                                                title="SPEED"
                                                arrow
                                                componentsProps={{
                                                    tooltip: {
                                                        sx: {
                                                            backgroundColor: '#004b5c',   // dark teal background
                                                            color: '#fff',                // white text
                                                            fontSize: '14px',             // adjust text size
                                                            padding: '8px 12px',          // space inside tooltip
                                                            borderRadius: '8px',          // rounded corners
                                                            boxShadow: 3,                 // elevation
                                                            '& .MuiTooltip-arrow': {
                                                                color: '#004b5c', // ✅ Correct way to style the arrow
                                                            },
                                                        },

                                                    },
                                                }}
                                            >
                                                <Box
                                                    onClick={(e) => setSpeedAnchorEl(e.currentTarget)}
                                                    sx={{ display: "flex", alignItems: "center", cursor: "pointer" }}
                                                >
                                                    <FlashOnIcon sx={{ fontSize: 18, color: "orange" }} />
                                                    <ArrowDropDownIcon sx={{ color: "#00757C" }} />

                                                </Box>
                                            </Tooltip> */}
                    </Box>
                  </>
                )}
                <Menu
                  anchorEl={focusAnchorEl}
                  open={Boolean(focusAnchorEl)}
                  onClose={() => setFocusAnchorEl(null)}
                  anchorOrigin={{ vertical: "bottom", horizontal: "center" }}
                  transformOrigin={{ vertical: "top", horizontal: "center" }}
                  sx={{
                    // Optional: style the paper of the menu itself
                    "& .MuiPaper-root": {
                      borderRadius: "12px", // More rounded corners for the menu box
                      boxShadow: "0px 4px 20px rgba(0, 0, 0, 0.1)", // Softer shadow
                      maxWidth: 500, // Adjust min-width to accommodate grid
                      // maxHeight:420,
                      padding: "16px", // Padding inside the menu box
                    },
                  }}
                >
                  <Grid container spacing={1}>
                    {" "}
                    {/* Use Grid for the layout */}
                    {focusOptions.length > 0 ? (
                      focusOptions.map((option) => (
                        <Grid item xs={4} sm={6} md={4} key={option.name}>
                          {" "}
                          {/* 3 columns: 12 / 3 = 4 */}
                          <ButtonBase // Use ButtonBase for clickable, well-behaved items
                            sx={{
                              display: "flex",
                              flexDirection: "column",
                              alignItems: "flex-start", // Align content to the left
                              justifyContent: "flex-start",
                              textAlign: "left",
                              width: "100%", // Take full width of the grid item
                              padding: "12px",
                              borderRadius: "8px",
                              border: `1px none ${
                                selectedFocus === option.name
                                  ? "#00757C"
                                  : "#e0e0e0"
                              }`, // Highlight selected
                              backgroundColor:
                                selectedFocus === option.name
                                  ? "#e0f7fa"
                                  : "#fff", // Selected background
                              boxShadow:
                                selectedFocus === option.name
                                  ? "0 2px 8px rgba(0, 117, 124, 0.2)"
                                  : "none", // Subtle shadow for selected
                              transition: "all 0.2s ease-in-out",
                              "&:hover": {
                                borderColor: "#00757C",
                                backgroundColor: "#f5f5f5",
                              },
                            }}
                            onClick={() => {
                              setSelectedFocus(option.name);
                              // dispatch(setSelectedFocusCode(option.code));   // For API
                              dispatch(setSelectedContext(option.description));
                              console.log(
                                " setSelectedFocusCode",
                                selectedFocusCode
                              );
                              setFocusAnchorEl(null); // Close menu on selection
                            }}
                          >
                            <Box
                              sx={{
                                display: "flex", // This makes children (icon and name) display side-by-side
                                alignItems: "center", // Vertically centers the icon and text
                                gap: 1, // Adds space between the icon and text
                                mb: 0.5, // Margin-bottom to separate from the description below
                              }}
                            >
                              <ListItemIcon
                                sx={{
                                  minWidth: "auto", // ✅ Fixed width ensures all icons align vertically
                                  justifyContent: "center", // Optional: center icon within the space
                                }}
                              >
                                {" "}
                                {/* Adjust icon spacing */}
                                {React.cloneElement(option.icon, {
                                  sx: {
                                    color:
                                      selectedFocus === option.name
                                        ? "#00757C"
                                        : "#555",
                                    fontSize: 15, // Icon size
                                  },
                                })}
                              </ListItemIcon>
                              <Typography
                                variant="subtitle2"
                                sx={{
                                  fontWeight: "bold",
                                  color:
                                    selectedFocus === option.name
                                      ? "#00757C"
                                      : "#333",
                                }}
                              >
                                {option.name}
                              </Typography>
                            </Box>
                            <Typography
                              variant="caption"
                              color="text.secondary"
                            >
                              {option.description}
                            </Typography>
                          </ButtonBase>
                        </Grid>
                      ))
                    ) : (
                      <Grid item xs={12}>
                        <Typography variant="body2" color="text.secondary">
                          No focus options found.
                        </Typography>
                      </Grid>
                    )}
                  </Grid>
                </Menu>
                {/* <Menu
                                    anchorEl={anchorEl}
                                    open={Boolean(anchorEl)}
                                    onClose={() => setAnchorEl(null)}
                                    PaperProps={{
                                        sx: {
                                            width: 280, //  Adjust dropdown width here
                                            maxWidth: "100%",
                                        },
                                    }}
                                >
                                    {options.map((option) => (
                                        <MenuItem
                                            key={option.label}
                                            selected={selectedSpeed === option.label}
                                            // disabled={option.includes("Soon")}
                                            disabled={option.disabled}

                                            onClick={() => {
                                                setSelectedSpeed(option.label);
                                                setSpeedAnchorEl(null);
                                            }}
                                            sx={{ alignItems: "flex-start", gap: 1, py: 1.5 }}
                                        >
                                            {option.icon}
                                            <Box>
                                                <Typography variant="subtitle2" sx={{ fontWeight: "bold" }}>
                                                    {option.label}
                                                </Typography>
                                                <Typography variant="body2" color="text.secondary"
                                                    sx={{
                                                        whiteSpace: "normal", //  allows wrapping
                                                        wordBreak: "break-word", //  prevents long words from overflowing
                                                    }}>
                                                    {option.description}
                                                </Typography>
                                            </Box>
                                        </MenuItem>
                                    ))}
                                </Menu> */}
                {/* Spacer to push button to right */}
                <Box sx={{ flexGrow: 1 }} />

                <Box>
                  {/* Attach Button */}
                  <IconButton
                    component="label"
                    sx={{
                      color: "black",
                      "&:hover": { bgcolor: "#00757C" },
                    }}
                  >
                    <AttachFileIcon />
                    <input
                      type="file"
                      multiple
                      hidden
                      onChange={handleAddFile}
                    />
                  </IconButton>
                </Box>

                {/* Right Side - Submit Button */}
                {/* <Box>
                                    <IconButton

                                        onClick={handleSendMessage}
                                    >
                                        <img src={vector} alt="Search" />
                                    </IconButton>
                                </Box> */}
                <Box>
                  <IconButton
                    onClick={isResponding ? handleStop : handleSendMessage}
                  >
                    {isResponding ? (
                      <StopIcon
                        sx={{
                          backgroundColor: "#005F73",
                          color: "#fff",
                          borderRadius: "50%",
                          padding: "4px",
                          fontSize: "24px",
                        }}
                      />
                    ) : (
                      <img src={vector} alt="Send" />
                    )}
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
              <Typography
                variant="body1"
                sx={{ color: "#00757C", fontWeight: "bold" }}
              >
                {/*  Trending & Most accessed data */}
              </Typography>
              {/* <TrendingUpIcon sx={{ color: "#00757C" }} /> */}
            </Box>

            {/* Right-aligned text */}
            <Typography
              variant="body1"
              sx={{ fontWeight: "bold", color: "#00757C" }}
            >
              {/*   View More */}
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
              "&::-webkit-scrollbar-thumb": {
                backgroundColor: "#aaa",
                borderRadius: "4px",
              },
            }}
          >
            {/*  {Array(3)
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
                                   */}{" "}
            {/* Left Side - Image / Thumbnail */}
            {/*    <Box
                                        sx={{
                                            width: 50,
                                            height: 50,
                                            backgroundColor: "#C4C4C4",
                                            borderRadius: "10px",
                                            mr: 2, // Space between image & text
                                        }}
                                    />
 */}
            {/* Right Side - Details */}
            {/*     <CardContent sx={{ p: 0 }}>
                                        <Typography variant="body1" sx={{ fontWeight: "bold" }}>
                                            Lorem ipsum dolor
                                        </Typography>
                                        <Typography variant="body2" sx={{ color: "gray" }}>
                                            Lorem ipsum dolor sit
                                        </Typography>
                                    </CardContent>
                                </Card>
                            ))} */}
          </Box>
        )}
        <Modal open={openModal} onClose={handleCloseModal}>
          <Box
            sx={{
              position: "absolute",
              top: "50%",
              left: "50%",
              transform: "translate(-50%, -50%)",
              width: "50%",
              height: "90%",
              bgcolor: "gray",
              boxShadow: 24,
              p: 2,
              borderRadius: 2,
              display: "flex",
              flexDirection: "column", // Use flexbox to control child elements
            }}
          >
            <Typography variant="h6" sx={{ mb: 2 }}>
              Reference Content
            </Typography>

            {/* Display FileViewer based on file type */}
            {selectedFile?.filePath && selectedFile?.fileType ? (
              selectedFile.fileType === "pdf" ? (
                <iframe
                  src={selectedFile.filePath}
                  width="100%"
                  height="90%"
                  title="PDF Viewer"
                />
              ) : selectedFile.fileType === "xlsx" ||
                selectedFile.fileType === "xls" ? (
                <ExcelViewer
                  fileBlob={selectedFile.fileBlob}
                  highlightRow={selectedFile.row}
                />
              ) : (
                <Typography>Unsupported file format</Typography>
              )
            ) : (
              <Typography>Loading Document...</Typography>
            )}
          </Box>
        </Modal>
      </Box>
      <CollectionModal
        open={openBookmarkModal}
        onClose={() => setOpenBookmarkModal(false)}
        onOpenCreate={() => setOpenCreateBookmarkModal(true)} // Open Create Modal
      />

      <CreateCollectionModal
        open={openCreateBookmarkModal}
        onClose={() => setOpenCreateBookmarkModal(false)}
      />
     
    </Container>
  );
};

export default HomePage;
