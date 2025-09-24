import React, { useState, useEffect } from "react";
import { useSelector } from "react-redux";
import {
  Grid,
  Typography,
  Divider,
  TextField,
  Button,
  Paper,
  Link,
  Menu,
  MenuItem,
  IconButton,
  Checkbox,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  FormControl,
  InputLabel,
  Select,
} from "@mui/material";
import ExpandMoreIcon from "@mui/icons-material/ExpandMore";
import { DataGrid } from "@mui/x-data-grid";
import TuneIcon from "@mui/icons-material/Tune";
import CreateNewFolderOutlinedIcon from "@mui/icons-material/CreateNewFolderOutlined";
import SearchIcon from "@mui/icons-material/Search";
import DeleteOutlineOutlinedIcon from "@mui/icons-material/DeleteOutlineOutlined";
import MoreVertIcon from "@mui/icons-material/MoreVert";
import AdminNavbar from "../../components/admin/adminNavbar";
import axios from "axios";

const DirectoryManagement = () => {
  const [rows, setRows] = useState([]);//for dummy data
  const [selectedRows, setSelectedRows] = useState([]);//show no of rows selected
  const [currentCategory, setCurrentCategory] = useState("");
  // State to manage expanded category
  const [expanded, setExpanded] = useState(false);//accordian 
  const [anchorEl, setAnchorEl] = useState(null); // For the three dots menu
  const [selectedItems, setSelectedItems] = useState([]);//checkbox
  const [expandedMenuIndex, setExpandedMenuIndex] = useState(null); // To track which category's menu is expanded moreverticon
  const [filterVisible, setFilterVisible] = useState(false);//toggle for filter button
  const [selectedCategory, setSelectedCategory] = useState("");//category dropdown
  const [selectedFileType, setSelectedFileType] = useState("");//file type dropdown
  const [value, setValue] = React.useState([null, null]); //to store date
  const token = useSelector((state) => state.auth.token);

  // Handle the checkbox change for category
  const handleCheckboxChange = (event) => {
    const value = event.target.value;
    setSelectedItems((prevSelected) =>
      prevSelected.includes(value)
        ? prevSelected.filter((item) => item !== value)
        : [...prevSelected, value]
    );
  };
  // Handle opening the category menu
  const handleMenuClick = (event, categoryIndex) => {
    setAnchorEl(event.currentTarget);
    setExpanded(true);//accordian
    setExpandedMenuIndex(categoryIndex); // Open the menu for the clicked category
  };
  // Handle selected table rows 
  const handleRowSelection = (newSelection) => {
    setSelectedRows(newSelection);
  };
  // Handle closing the menu MoreVertIcon
  const handleMenuClose = () => {
    setAnchorEl(null);
    setExpandedMenuIndex(null); // Close the menu accordian
  };
  //To change the state variable of category
  const handleAccordionChange = (category) => {
    setExpanded(expanded === category ? false : category); // Toggle the category //accordian
  };

  const selectedItem = useSelector(
    (state) => state.adminSidebar.adminselectedItem
  );
  console.log(selectedItem);

  
    const fetchFolders = async () => {
      console.log("going inside the fetchDocuments api block");

      try {
        const response = await axios.get("http://192.168.1.33:8700/api/dms/recursive-folders-list", {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });
        console.log("response.data", response.data);
      } catch (error) {
        console.error("Error fetching folders:", error);
      }
    };

    const [hasFetchedFolders, setHasFetchedFolders] = useState(false);

  useEffect(() => {
    if (selectedItem === "Directorymanagement" && !hasFetchedFolders) {
      console.log("Directorymanagement");
      fetchFolders();
      setHasFetchedFolders(true);
    } else if (selectedItem !== "Directorymanagement") {
      // Reset the flag if user navigates away
      setHasFetchedFolders(false);
    }
  }, [selectedItem, hasFetchedFolders]);


  const categories = [
    {
      name: "Category 1",
      subcategories: ["Subcategory 1", "Subcategory 2"],
    },
    {
      name: "Category 2",
      subcategories: ["Subcategory 1", "Subcategory 2"],
    },
    {
      name: "Category 3",
      subcategories: ["Subcategory 1", "Subcategory 2"],
    },
  ];

  const columns = [
    {
      field: "Document_Name",
      headerName: "Document Name",
      width: 200,
      sortable: true,
    },
    {
      field: "Date_Uploaded",
      headerName: "Date Uploaded",
      width: 150,
      sortable: true,
    },
    { field: "Document_Type", headerName: "Document Type", width: 150 },
    {
      field: "action",
      headerName: "Action",
      width: 180,
      renderCell: (params) => {
        return (
          <Link
            // href={`${params.id}`}
            color="primary"
            underline="hover"
            sx={{ textDecoration: "none" }}
          >
            Open File
          </Link>
        );
      },
    },
  ];
  // Fetch table data (dummy API)
  useEffect(() => {
    const fetchData = () => {
      const dummyData = [
        {
          id: 1,
          Document_Name: "Maritime Safety Report",
          Date_Uploaded: "01-Mar-2025",
          Document_Type: "PDF",
        },
        {
          id: 2,
          Document_Name: "Port Efficiency Analysis",
          Date_Uploaded: "27-Feb-2025",
          Document_Type: "DOCX",
        },
        {
          id: 3,
          Document_Name: "Oceanic Research Findings",
          Date_Uploaded: "15-Feb-2025",
          Document_Type: "XLSX",
        },
        {
          id: 4,
          Document_Name: "Cargo Logistics Handbook",
          Date_Uploaded: "22-Feb-2025",
          Document_Type: "PDF",
        },
        {
          id: 5,
          Document_Name: "Climate Impact Study",
          Date_Uploaded: "10-Feb-2025",
          Document_Type: "DOCX",
        },
        {
          id: 6,
          Document_Name: "Ship Maintenance Guide",
          Date_Uploaded: "18-Feb-2025",
          Document_Type: "PDF",
        },
        {
          id: 7,
          Document_Name: "Maritime Trade Report",
          Date_Uploaded: "05-Mar-2025",
          Document_Type: "XLSX",
        },
        {
          id: 8,
          Document_Name: "International Shipping Laws",
          Date_Uploaded: "29-Feb-2025",
          Document_Type: "PDF",
        },
      ];
      setRows(dummyData);
    };
    fetchData();
  }, []);

  //category list
  const categorieslist = [
    {
      id: 1,
      name: "Category 1",
      subcategories: [
        { id: 11, name: "Subcategory 1.1" },
        { id: 12, name: "Subcategory 1.2" },
      ],
    },
    {
      id: 2,
      name: "Category 2",
      subcategories: [
        { id: 21, name: "Subcategory 2.1" },
        { id: 22, name: "Subcategory 2.2" },
      ],
    },
    {
      id: 3,
      name: "Category 2",
      subcategories: [
        { id: 21, name: "Subcategory 2.1" },
        { id: 22, name: "Subcategory 2.2" },
      ],
    },
    {
      id: 4,
      name: "Category 2",
      subcategories: [
        { id: 21, name: "Subcategory 2.1" },
        { id: 22, name: "Subcategory 2.2" },
      ],
    },
    {
      id: 5,
      name: "Category 2",
      subcategories: [
        { id: 21, name: "Subcategory 2.1" },
        { id: 22, name: "Subcategory 2.2" },
      ],
    },
  ];

  return (
    <>
      <Grid container direction="column" mt={2}>
        <AdminNavbar />

        {/* Start of Management Title */}
        <Grid container justifyContent="center" alignItems="center" sx={{ marginTop: { xs: "150px", sm: "60px", md: "0px", lg: "0px" } }}>
          <Grid item>
            <Typography variant="h4" sx={{
              mb: 2, textAlign: "center",
              fontSize: { xs: "20px" }
            }}>
              <span style={{ color: "#00a69c" }}>Directory</span> Management
              System
            </Typography>
          </Grid>
        </Grid>
        {/* End of Management Title */}

        {/* Start of sub menu */}
        <Grid container spacing={2}>
          <Grid item md={4} sm={4} xs={12}>{/* Select and Delete Grid item */}
            <Grid container pl={3} pr={3} mb={2}>
              <Grid item md={6} xs={6} display="flex">
                <Typography variant="h6">{selectedRows.length}</Typography>
                <Typography variant="h6">Selected</Typography>
              </Grid>
              <Grid item md={6} xs={6} display="flex" alignItems="center" justifyContent="flex-end">
                <Button
                  variant="contained"
                  startIcon={<DeleteOutlineOutlinedIcon />}
                  sx={{
                    backgroundColor: "#b30000",
                    color: "#fff",
                    borderRadius: "8px",
                    marginLeft: "auto",
                  }}
                >
                  Delete
                </Button>
              </Grid>
            </Grid>
          </Grid>
          <Grid item md={4} sm={4} xs={12}>{/* Search Grid item */}
            <TextField
              placeholder="Find folder by category name, author name..."
              variant="outlined"
              InputProps={{
                startAdornment: <SearchIcon sx={{ color: "#000", mr: 2, fontSize: 20 }} />,
              }}
              fullWidth
              sx={{

                height: "45px",
                "& .MuiOutlinedInput-root": {
                  borderRadius: "10px",
                  height: "100%",
                },
                "& .MuiInputBase-root": {
                  padding: "0 10px", // Optional: Add padding to the input text for better spacing
                },
              }}
            />
          </Grid>

          <Grid item md={4} sm={4} xs={12} display="flex" alignItems="center" >{/* Filter and AddNewFile Grid item */}

            <Button
              variant="contained"
              justifyContent="flex-start"
              startIcon={<TuneIcon />}
              onClick={() => setFilterVisible(!filterVisible)} // Toggle visibility
              sx={{
                backgroundColor: "#0A9396",
                color: "#fff",
                borderRadius: "8px",
                marginRight: "20px",
                // fontSize:"10px"
              }}
            >Filter</Button>

            <Button
              justifyContent="flex-end"
              variant="contained"
              endIcon={<CreateNewFolderOutlinedIcon />}
              sx={{
                backgroundColor: "#005F73",
                color: "#fff",
                borderRadius: "8px",
                textTransform: "none",
                "&:hover": { backgroundColor: "#009688" },
                marginLeft: "auto",
                marginRight: 3
              }}
            >
              Add new file
            </Button>
          </Grid>
        </Grid>

        {/* Start of Filter sub categories */}
        {filterVisible && (
          <Grid container spacing={2} alignItems="center" sx={{ mt: 0 }}>
            <Grid item md={4} xs={12}></Grid>

            {/* Middle Section with Date Range Picker and Dropdowns */}
            <Grid item md={6} xs={12}>
              <Grid container spacing={2} alignItems="center">
                {/* DateRangePicker */}
                <Grid item xs={12} sm={6} md={7}>
                  <Grid container spacing={2}>
                    <Grid item xs={6}>
                      <TextField
                        label="Start Date"
                        type="date"
                        value={value?.[0] || ''}
                        onChange={(e) => setValue([e.target.value, value?.[1]])}
                        InputLabelProps={{
                          shrink: true,
                        }}
                        fullWidth
                      />
                    </Grid>
                    <Grid item xs={6}>
                      <TextField
                        label="End Date"
                        type="date"
                        value={value?.[1] || ''}
                        onChange={(e) => setValue([value?.[0], e.target.value])}
                        InputLabelProps={{
                          shrink: true,
                        }}
                        fullWidth
                      />
                    </Grid>
                  </Grid>
                </Grid>

                {/* Category Dropdown */}
                <Grid item xs={6} sm={3} md={2.5}>
                  <FormControl fullWidth variant="outlined" size="small" sx={{ height: "100%" }}>
                    <InputLabel>Category</InputLabel>
                    <Select
                      value={selectedCategory}
                      onChange={(e) => setSelectedCategory(e.target.value)}
                      label="Category"
                      sx={{ height: "100%" }}
                    >
                      {categorieslist.map((category) => (
                        <MenuItem key={category.id} value={category.name}>
                          {category.name}
                        </MenuItem>
                      ))}
                    </Select>
                  </FormControl>
                </Grid>

                {/* File Type Dropdown */}
                <Grid item xs={6} sm={3} md={2.5}>
                  <FormControl fullWidth variant="outlined" size="small" sx={{ height: "100%" }}>
                    <InputLabel>File Type</InputLabel>
                    <Select
                      value={selectedFileType}
                      onChange={(e) => setSelectedFileType(e.target.value)}
                      label="File Type"
                      sx={{ height: "100%" }}
                    >
                      {["PDF", "DOCX", "XLSX", "PPTX", "TXT"].map((type) => (
                        <MenuItem key={type} value={type}>
                          {type}
                        </MenuItem>
                      ))}
                    </Select>
                  </FormControl>
                </Grid>
              </Grid>
            </Grid>
            <Grid item md={2} xs={12}></Grid>
          </Grid>
        )}
        {/* End of Filter sub categories */}

        <Divider sx={{ mb: 2, mt: 3 }} />
        {/* End  of sub menu */}

        {/*Start of Category and Table layout */}
        <Grid container sx={{ pl: 2, pr: 2 }} spacing={2}>
          <Grid item md={4} lg={4} xs={12}
            sx=
            {{ height: "400px", overflowY: "auto", overflowX: "hidden", borderRight: "1px solid #cfcaca", marginTop: "10px", paddingRight: "20px" }}
          >
            {categories.map((category, index) => (
              <Accordion
                key={index}
                expanded={expanded === index}
                onChange={() => handleAccordionChange(index)}
              >
                <AccordionSummary
                  expandIcon={<ExpandMoreIcon />}
                  aria-controls={`panel-${index}-content`}
                  id={`panel-${index}-header`}
                  sx={{
                    flexDirection: "row-reverse",
                  }}
                >
                  <Checkbox
                    value={category.name}
                    checked={selectedItems.includes(category.name)}
                    onChange={handleCheckboxChange}
                  />
                  <Typography sx={{ mt: 1, fontSize: "14px" }}>
                    {category.name}
                  </Typography>
                  <IconButton
                    edge="end"
                    aria-label="more"
                    onClick={(event) => {
                      event.stopPropagation();
                      handleMenuClick(event, index);
                    }}
                    size="small"
                    style={{ marginLeft: "auto" }}
                  >
                    <MoreVertIcon />
                  </IconButton>
                </AccordionSummary>
                <AccordionDetails>
                  {category.subcategories.map((subcategory, subIndex) => (
                    <AccordionSummary
                      key={subIndex}
                      expandIcon={<ExpandMoreIcon />}
                      aria-controls={`panel-${index}-content`}
                      id={`panel-${index}-header`}
                      sx={{
                        display: "flex",
                        flexDirection: "row-reverse",
                        alignItems: "center",
                        marginLeft: "20px",
                        minHeight: "30px",
                        overflow: "hidden",
                      }}
                    >
                      <Checkbox
                        value={subcategory}
                        checked={selectedItems.includes(subcategory)}
                        onChange={handleCheckboxChange}
                      />
                      <Typography sx={{ fontSize: "13px" }}>
                        {subcategory}
                      </Typography>
                      <IconButton
                        edge="end"
                        aria-label="more"
                        onClick={(event) => {
                          event.stopPropagation();
                          handleMenuClick(event, subIndex);
                        }}
                        size="small"
                        style={{ marginLeft: 20 }}
                      >
                        <MoreVertIcon />
                      </IconButton>
                    </AccordionSummary>
                  ))}
                </AccordionDetails>
              </Accordion>
            ))}
            {/* Dropdown menu for three dots */}
            <Menu
              anchorEl={anchorEl}
              open={expandedMenuIndex !== null}
              onClose={handleMenuClose}
              anchorOrigin={{
                vertical: "top",
                horizontal: "left",
              }}
              transformOrigin={{
                vertical: "top",
                horizontal: "right",
              }}
            >
              <MenuItem onClick={handleMenuClose}>New Folder</MenuItem>
              <MenuItem onClick={handleMenuClose}>Move</MenuItem>
              <MenuItem onClick={handleMenuClose}>Rename</MenuItem>
              <MenuItem onClick={handleMenuClose}>Delete</MenuItem>
            </Menu>
          </Grid>
          <Grid item xs={12} lg={8} md={8}>
            {/* Table Section */}
            <Paper sx={{ border: "1px solid #ccc", borderRadius: "5px" }}>
              <DataGrid
                rows={rows}
                columns={columns}
                pageSize={5}
                rowsPerPageOptions={[5]}
                checkboxSelection
                onRowSelectionModelChange={handleRowSelection}
                disableSelectionOnClick
                pagination
                disableColumnFilter={false}
                disableColumnMenu={false}
                sortingOrder={["asc", "desc"]}
                sx={{
                  boxShadow: 2,
                  border: "none",
                  height: 500,
                  width: "100%",
                }}
              />
            </Paper>
          </Grid>
        </Grid>
        {/*End of Table layout */}
      </Grid>
      <Divider sx={{ mt: 1 }} />
    </>
  );
};

export default DirectoryManagement;


