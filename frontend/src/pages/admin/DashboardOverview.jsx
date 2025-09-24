import React, { useState, useEffect, useRef } from "react";
import Grid2 from "@mui/material/Grid2"; 
import {
  Box,
  Button,
  FormControl,
  FormControlLabel,
  FormHelperText,
  IconButton,
  InputLabel,
  MenuItem,
  Select,
  Typography,
} from "@mui/material";
import NotificationsNoneIcon from "@mui/icons-material/NotificationsNone";
import { PieChart } from "@mui/x-charts/PieChart";
import { BarChart } from "@mui/x-charts/BarChart";

import { ReceiptRounded } from "@mui/icons-material";
import { Bar, Doughnut, Line, Scatter } from "react-chartjs-2";
import { Chart as ChartJs, defaults, LineElement } from "chart.js/auto";
import {
  Chart as ChartJS,
  Title,
  Tooltip,
  Legend,
  ScatterController,
  CategoryScale,
  LinearScale,
  PointElement,
} from "chart.js";

import userchartData from "../../assets/sourceData/userchartData.json";
import activeUserData from "../../assets/sourceData/activeUserData.json";
import searchedkeywords from "../../assets/sourceData/searchedkeywords.json";

import Switch from "@mui/material/Switch";
import { styled } from "@mui/material/styles";
import { Heatmap } from "@mui/x-charts-pro";
import { format } from 'd3-format';

import AdminNavbar from "../../components/admin/adminNavbar";
import { mt } from "date-fns/locale";


ChartJS.register(
  Title,
  Tooltip,
  Legend,
  ScatterController,
  CategoryScale,
  LinearScale,
  PointElement
);

const DashboardOverview = () => {
  const Android12Switch = styled(Switch)(({ theme }) => ({
    padding: 8,
    "& .MuiSwitch-track": {
      borderRadius: 22 / 2,
      "&::before, &::after": {
        content: '""',
        position: "absolute",
        top: "50%",
        transform: "translateY(-50%)",
        width: 16,
        height: 16,
      },
      "&::before": {
        backgroundImage: `url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" height="16" width="16" viewBox="0 0 24 24"><path fill="${encodeURIComponent(
          theme.palette.getContrastText(theme.palette.primary.main)
        )}" d="M21,7L9,19L3.5,13.5L4.91,12.09L9,16.17L19.59,5.59L21,7Z"/></svg>')`,
        left: 12,
      },
      "&::after": {
        backgroundImage: `url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" height="16" width="16" viewBox="0 0 24 24"><path fill="${encodeURIComponent(
          theme.palette.getContrastText(theme.palette.primary.main)
        )}" d="M19,13H5V11H19V13Z" /></svg>')`,
        right: 12,
      },
    },
    "& .MuiSwitch-thumb": {
      boxShadow: "none",
      width: 16,
      height: 16,
      margin: 2,
    },
  }));

  // Start of Active User Data Line chart
  const [isMonthly, setIsMonthly] = useState(true); // true for Monthly, false for Weekly

  //Monthly Data: Active Users Over the Last 12 Months
  const monthlyData = {
    labels: [
      'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
      'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'
    ],
    datasets: [
      {
        label: 'Active Users (Monthly)',
        data: [150, 200, 180, 220, 250, 230, 270, 300, 280, 310, 330, 350], // Active users per month
        fill: true,
        borderColor: 'rgba(75, 192, 192, 1)',
        backgroundColor: "rgba(0, 95, 115, 0.5)",
        tension: 0.4,
      },
    ],
  };

  //Weekly Data: Active Users Over the Last 6 Weeks
  const weeklyData = {
    labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Week 5', 'Week 6'],
    datasets: [
      {
        label: 'Active Users (Weekly)',
        data: [120, 180, 160, 190, 210, 240], // Active users per week
        fill: true,
        borderColor: 'rgba(153, 102, 255, 1)',
        tension: 0.4,
      },
    ],
  };

  const handleSwitchChange = (event) => {
    setIsMonthly(event.target.checked);
  };
  // End of Active User Data Line chart

  // Start of User role Distribution Doughnutchart
  const UserRoledata = {
    datasets: [
      {
        label: userchartData.map((data) => data.label),
        data: userchartData.map((data) => data.Value),
        backgroundColor: ["#005F73", "#0AA993", "rgb(46, 150, 255)"],
      },
    ],
    labels: userchartData.map((data) => data.label),
  };
  const options = {
    responsive: true,
    plugins: {
      legend: {
        position: "bottom", // Set legend at the bottom
        align: "start", // Align legend items
      },
      tooltip: {
        callbacks: {
          label: function (tooltipItem) {
            const label = tooltipItem.label || "";
            const value = tooltipItem.raw || 0; // Get data value
            return `${label}: ${value}`; // Format tooltip
          },
        },
      },
    },
  };
  // End of User role Distribution Doughnutchart

  //Start of Heat Map
  const chartContainerRef = useRef(null);
  const [chartWidth, setChartWidth] = useState(0);
  const [selectedYear, setSelectedYear] = useState('2025');

  // Sample heatmap data for different years
  const heatmapDataByYear = {
    2025: [
      { x: 10, y: 20, value: 30 },
      { x: 15, y: 25, value: 50 },
      { x: 20, y: 30, value: 80 },
      { x: 25, y: 35, value: 40 },
      { x: 30, y: 40, value: 60 },
      { x: 35, y: 45, value: 90 },
      { x: 40, y: 50, value: 20 },
      { x: 45, y: 55, value: 75 },
      { x: 50, y: 60, value: 95 },
      { x: 55, y: 65, value: 10 },
      { x: 60, y: 70, value: 60 },
      { x: 65, y: 75, value: 70 },
      { x: 70, y: 80, value: 55 },
      { x: 75, y: 85, value: 30 },
      { x: 80, y: 90, value: 45 }
    ],
    2024: [
      { x: 5, y: 15, value: 25 },
      { x: 10, y: 20, value: 55 },
      { x: 15, y: 25, value: 70 },
      { x: 20, y: 30, value: 90 },
      { x: 25, y: 35, value: 65 },
      { x: 30, y: 40, value: 45 },
      { x: 35, y: 45, value: 75 },
      { x: 40, y: 50, value: 85 },
      { x: 45, y: 55, value: 60 },
      { x: 50, y: 60, value: 95 }
    ],
    2023: [
      { x: 10, y: 20, value: 35 },
      { x: 15, y: 25, value: 60 },
      { x: 20, y: 30, value: 80 },
      { x: 25, y: 35, value: 55 },
      { x: 30, y: 40, value: 40 },
      { x: 35, y: 45, value: 65 },
      { x: 40, y: 50, value: 50 },
      { x: 45, y: 55, value: 70 },
      { x: 50, y: 60, value: 95 }
    ],
    2022: [
      { x: 5, y: 10, value: 20 },
      { x: 10, y: 15, value: 40 },
      { x: 15, y: 20, value: 60 },
      { x: 20, y: 25, value: 30 },
      { x: 25, y: 30, value: 50 },
      { x: 30, y: 35, value: 70 },
      { x: 35, y: 40, value: 80 },
      { x: 40, y: 45, value: 90 }
    ]
  };

  // Function to update chart width on resize
  useEffect(() => {
    const updateChartWidth = () => {
      if (chartContainerRef.current) {
        setChartWidth(chartContainerRef.current.offsetWidth);
      }
    };

    updateChartWidth();
    window.addEventListener('resize', updateChartWidth);

    return () => {
      window.removeEventListener('resize', updateChartWidth);
    };
  }, []);

  // Handle year selection
  const handleYearChange = (event) => {
    setSelectedYear(event.target.value);
  };

  // Map the heatmap data to colors based on value
  const scatterData = heatmapDataByYear[selectedYear].map((dataPoint) => ({
    x: dataPoint.x,
    y: dataPoint.y,
    r: 10, // Set radius of the point
    backgroundColor: dataPoint.value > 50 ? 'red' : 'blue', // Color based on value
  }));

  // Chart data structure
  const data = {
    datasets: [
      {
        label: 'Scatter Dataset',
        data: scatterData,
        backgroundColor: scatterData.map((point) => point.backgroundColor),
      },
    ],
  };

  // Chart options
  const scatteroptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      tooltip: {
        enabled: true,
      },
      legend: {
        display: false,
      },
    },
    scales: {
      x: {
        type: 'linear',
        position: 'bottom',
      },
      y: {
        type: 'linear',
        position: 'left',
      },
    },
  };
  //End of Heat Map

  //Start of search keyword   
  const [selectedPeriod, setSelectedPeriod] = useState('Weekly');
  const [keyworddata, setKeyworddata] = useState(weeklyData);
  // Sample data for both "Daily" and "Weekly"
  const dailyDatakeyword = {
    labels: ['keyword 1', 'keyword 2', 'keyword 3', 'keyword 4'],
    datasets: [
      {
        label: 'Daily Searches',
        data: [20, 40, 60, 80, 100], // Example data for daily searches
        backgroundColor: 'rgba(255, 99, 132, 0.2)',
        borderColor: 'rgba(255, 99, 132, 1)',
        borderWidth: 1,
      },
    ],
  };

  const weeklyDatakeyword = {
    labels: ['keyword 1', 'keyword 2', 'keyword 3', 'keyword 4'],
    datasets: [
      {
        label: 'Weekly Searches',
        data: [150, 200, 250, 300], // Example data for weekly searches
        backgroundColor: 'rgba(54, 162, 235, 0.2)',
        borderColor: 'rgba(54, 162, 235, 1)',
        borderWidth: 1,
      },
    ],
  };

  // Options for the chart (set keywords on the x-axis and numbers on the y-axis)
  const keywordoptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: false,
      },
    },
    indexAxis: "y",
    scales: {
      x: {
        position: 'top', // Position x-axis (keywords) at the top
        title: {
          display: true,
          text: 'Search Count', // X-axis title (Keywords)
        },
        reverse: false, // This ensures that the x-axis labels (keywords) start from the right
        ticks: {
          autoSkip: false, // Ensure all labels are displayed
          maxRotation: 0, // Prevent label rotation
        },
      },
      y: {
        position: 'left', // Y-axis represents the search count
        title: {
          display: true,
          text: 'Keywords', // Y-axis title (Search count)
        },
        ticks: {
          beginAtZero: true, // Start the y-axis at 0
        },
      },
    },
  };
  // Handle dropdown change
  const handlePeriodChange = (event) => {
    const selectedValue = event.target.value;
    setSelectedPeriod(selectedValue);

    // Update the data based on the selected period (Weekly/Daily)
    if (selectedValue === 'Daily') {
      setKeyworddata(dailyDatakeyword); // Set the daily data
    } else {
      setKeyworddata(weeklyDatakeyword); // Set the weekly data
    }
  };
  //End of search keyword

  // Example Pie chart data
  const pieData = [
    { id: 0, value: 10, label: "Category 1" },
    { id: 1, value: 15, label: "Category 2" },
    { id: 2, value: 20, label: "Category 3" },
    { id: 3, value: 25, label: "Category 4" },
  ];

  // Calculate total value for the center tally
  const totalValue = pieData.reduce((acc, item) => acc + item.value, 0);
  //End of pie chart



  return (
    <>
      {/* Start of Dashboard header */}
      <Box mt={3}><AdminNavbar /></Box>
      <Grid2 container pl={3} pr={3} sx={{marginTop: { xs: "130px", sm: "80px", md: "0px", lg: "0px" }}}>
        <Grid2 item size={{ xs: 12, sm: 6, md: 6 }}>
          <Typography variant="h4" sx={{ mb: 3,fontSize:{ xs: "26px"} }}>
            <span style={{ color: "#0A9396" }}>Key Metrics</span> Overview
          </Typography>
        </Grid2>
        <Grid2 item size={{ xs: 12, sm: 6, md: 6 }} display="flex" alignItems="center" justifyContent="flex-end">
          {/* FormControl and IconButton aligned to the right */}
          <Box display="flex" alignItems="center">
            <FormControl
              sx={{
                minWidth: 200,
                marginRight: 2,
                height: 40, // Reduce the height of the FormControl
                "& .MuiInputBase-root": {
                  height: "100%",
                },
                "& .MuiSelect-select": {
                  height: "100%",
                  paddingTop: "6px", // Adjust padding to keep the text aligned
                  paddingBottom: "6px",
                },
              }}
            >
              <InputLabel id="demo-simple-select-label">Monthly</InputLabel>
              <Select
                labelId="demo-simple-select-label"
                id="demo-simple-select"
                label="Monthly"
              // value={month}
              // onChange={handleChange}
              >
                <MenuItem value={10}>Ten</MenuItem>
                <MenuItem value={20}>Twenty</MenuItem>
                <MenuItem value={30}>Thirty</MenuItem>
              </Select>
            </FormControl>

            {/* Reduced size for notification icon */}
            <IconButton>
              <NotificationsNoneIcon fontSize="medium" />{" "}
              {/* Reduced icon size */}
            </IconButton>
          </Box>
        </Grid2>
      </Grid2>
      {/* End of Dashboard header */}

      {/* Start of Card View */}
      <Grid2 container spacing={3} p={3}>
        <Grid2
          item
          size={{ xs: 12, sm: 12, md: 3 }}
          p={2}
          sx={{
            backgroundColor: "#005F73",
            color: "#fff",
            borderRadius: "12px",
          }}
        >
          <Box
            display="flex"
            flexDirection="column"
            height="100%"
            justifyContent="space-between"
          >
            {/* Top elements */}
            <Box display="flex" alignItems="center" mb={5}>
              <ReceiptRounded />
              <Typography ml={1}>Total Documents</Typography>
            </Box>

            {/* Bottom elements with spacing */}
            <Box
              sx={{
                marginTop: 4,
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
              }}
            >
              <Typography sx={{ justifyContent: "flex-start" }}>
                <strong>0,00,000</strong>
              </Typography>
              <Typography sx={{ justifyContent: "flex-end" }}>
                Last Month{" "}
                <span style={{ color: "rgb(135 223 22)" }}>+30%</span>
              </Typography>
            </Box>
          </Box>
        </Grid2>
        <Grid2
          item
          size={{ xs: 12, sm: 12, md: 3 }}
          p={2}
          sx={{
            backgroundColor: "#F4FDFF",
            color: "#000",
            borderRadius: "12px",
          }}
        >
          <Box
            display="flex"
            flexDirection="column"
            height="100%"
            justifyContent="space-between"
          >
            {/* Top elements */}
            <Box display="flex" alignItems="center" mb={5}>
              <ReceiptRounded />
              <Typography ml={1}>Total Users</Typography>
            </Box>

            {/* Bottom elements with spacing */}
            <Box
              sx={{
                marginTop: 4,
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
              }}
            >
              <Typography sx={{ justifyContent: "flex-start" }}>
                <strong>5,000</strong>
              </Typography>
              <Typography sx={{ justifyContent: "flex-end" }}>
                Last Month{" "}
                <span style={{ color: "rgb(135 223 22)" }}>+30%</span>
              </Typography>
            </Box>
          </Box>
        </Grid2>
        <Grid2
          item
          size={{ xs: 12, sm: 12, md: 3 }}
          p={2}
          sx={{
            backgroundColor: "#F4FDFF",
            color: "#000",
            borderRadius: "12px",
          }}
        >
          <Box
            display="flex"
            flexDirection="column"
            height="100%"
            justifyContent="space-between"
          >
            {/* Top elements */}
            <Box display="flex" alignItems="center" mb={5}>
              <ReceiptRounded />
              <Typography ml={1}>AI Queries</Typography>
            </Box>

            {/* Bottom elements with spacing */}
            <Box
              sx={{
                marginTop: 4,
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
              }}
            >
              <Typography sx={{ justifyContent: "flex-start" }}>
                <strong>500K</strong>
              </Typography>
              <Typography sx={{ justifyContent: "flex-end" }}>
                Last Month{" "}
                <span style={{ color: "rgb(135 223 22)" }}>+30%</span>
              </Typography>
            </Box>
          </Box>
        </Grid2>
        <Grid2
          item
          size={{ xs: 12, sm: 12, md: 3 }}
          p={2}
          sx={{
            backgroundColor: "#F4FDFF",
            color: "#000",
            borderRadius: "12px",
          }}
        >
          <Box
            display="flex"
            flexDirection="column"
            height="100%"
            justifyContent="space-between"
          >
            {/* Top elements */}
            <Box display="flex" alignItems="center" mb={5}>
              <ReceiptRounded />
              <Typography ml={1}>System Uptime</Typography>
            </Box>

            {/* Bottom elements with spacing */}
            <Box
              sx={{
                marginTop: 4,
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
              }}
            >
              <Typography sx={{ justifyContent: "flex-start" }}>
                <strong>99.9%</strong>
              </Typography>
              <Typography sx={{ justifyContent: "flex-end" }}>
                Last Month{" "}
                <span style={{ color: "rgb(135 223 22)" }}>+30%</span>
              </Typography>
            </Box>
          </Box>
        </Grid2>
      </Grid2>
      {/* End of Card View */}

      {/* Start of graph View */}
      <Grid2 container spacing={3} p={3}>
        <Grid2 item size={{ xs: 12, sm: 12, md: 8 }}>
          <Grid2 container spacing={3} sx={{ display: 'flex', minHeight: '100%' }}>

            <Grid2
              item
              size={{ xs: 12, sm: 12, md: 6 }}
              p={2}
              sx={{
                backgroundColor: "#F4FDFF",
                display: "flex",
                flexDirection: "column",
                height: "100%",
              }}
            >
              <Box
                sx={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  marginBottom: 2,
                }}
              >
                <Typography variant="h6">Active Users Over Time</Typography>
                <FormControlLabel
                  sx={{ minWidth: 120, height: 40 }}
                  control={<Android12Switch defaultChecked={isMonthly} onChange={handleSwitchChange} />}
                  label={isMonthly ? 'Monthly' : 'Weekly'}
                />
              </Box>
              <Box sx={{ height: "100%" }}>
                <Line
                  data={isMonthly ? monthlyData : weeklyData} // Switch between Monthly and Weekly data
                  options={{
                    elements: {
                      line: {
                        tension: 0.4,
                      },
                    },
                  }}
                />
              </Box>
            </Grid2>

            {/* User Role Distribution Chart */}
            <Grid2
              item
              size={{ xs: 12, sm: 12, md: 6 }}
              p={2}
              sx={{
                backgroundColor: "#F4FDFF",
                display: "flex",
                flexDirection: "column",
                height: "100%",
              }}
            >
              <Box
                sx={{
                  display: "flex",
                  flexDirection: "column",
                  height: "100%",
                  justifyContent: "space-between",
                }}
              >
                <Box>
                  <Typography
                    variant="h6"
                    sx={{
                      textAlign: "center",
                      marginBottom: 3,
                    }}
                  >
                    User Role Distribution
                  </Typography>
                </Box>
                <Box sx={{ flexGrow: 1, display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
                  <Doughnut
                    data={UserRoledata}
                    options={{
                      responsive: true,
                      maintainAspectRatio: false,
                      plugins: {
                        legend: {
                          position: 'bottom',
                        },
                      },
                    }}
                    style={{ height: '100%', width: '100%' }}
                  />
                </Box>
              </Box>
            </Grid2>
            {/* Document Access */}
            <Grid2
              item
              size={{ xs: 12, sm: 12, md: 12 }}
              p={2}
              sx={{
                backgroundColor: "#F4FDFF",
                display: "flex",
                flexDirection: "column",
                height: "100%",
                width: "100%",
              }}
            >
              <Box
                sx={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                }}
              >
                <Typography variant="h6">Document access</Typography>
                <FormControl sx={{ minWidth: 120, height: 40 }}>
                  <InputLabel
                    id="demo-simple-select-helper-label"
                    sx={{ fontSize: "12px" }}
                  >
                    {selectedYear}
                  </InputLabel>
                  <Select
                    labelId="demo-simple-select-helper-label"
                    id="demo-simple-select-helper"
                    label="Year"
                    value={selectedYear}
                    onChange={handleYearChange}
                    sx={{ height: 40 }}
                  >
                    <MenuItem value="2025">2025</MenuItem>
                    <MenuItem value="2024">2024</MenuItem>
                    <MenuItem value="2023">2023</MenuItem>
                    <MenuItem value="2022">2022</MenuItem>
                  </Select>
                </FormControl>
              </Box>
              <Box
                sx={{
                  width: "100%",
                  height: 250,
                }}
                ref={chartContainerRef}
              >
                {/* Scatter chart with dynamic width and height */}
                <Scatter
                  data={data}
                  options={scatteroptions}
                  width={chartWidth}  // Dynamically set width
                  height={250}  // Keep the height fixed
                />
              </Box>

              {/* Labels for the colors */}
              <Box sx={{ display: 'flex', justifyContent: 'flex-end', marginTop: 1 }}>
                <Typography variant="body2" sx={{ paddingRight: 2 }}>
                  <span style={{ color: 'red' }}>●</span> High Value (Red)
                </Typography>
                <Typography variant="body2">
                  <span style={{ color: 'blue' }}>●</span> Low Value (Blue)
                </Typography>
              </Box>

              {/* Selected Year Label */}
              <Box sx={{ display: 'flex', justifyContent: 'flex-start', marginTop: 1 }}>
                <Typography variant="body2">Selected Year: {selectedYear}</Typography>
              </Box>
            </Grid2>
          </Grid2>
        </Grid2>

        <Grid2
          item
          size={{ xs: 12, sm: 12, md: 4 }}
          p={2}
          sx={{
            backgroundColor: "#F4FDFF",
            display: "flex",
            flexDirection: "column",
            height: "100%",
          }}
        >
          {/* Start of Top Searched Keyword */}
          <Box
            sx={{
              display: 'flex',
              flexDirection: 'column',
              height: '100%',
              justifyContent: 'space-between',
            }}
          >
            <Box
              sx={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                marginBottom: 2,
              }}
            >
              <Typography variant="h6">Top Searched Keyword</Typography>
              <FormControl sx={{ minWidth: 120, height: 40 }}>
                <InputLabel
                  id="demo-simple-select-helper-label"
                  sx={{ fontSize: '12px' }}
                >
                  {/* {selectedPeriod} */}
                </InputLabel>
                <Select
                  labelId="demo-simple-select-helper-label"
                  id="demo-simple-select-helper"
                  value={selectedPeriod}
                  onChange={handlePeriodChange}
                  sx={{ height: 40 }}
                >
                  <MenuItem value="Weekly">Weekly</MenuItem>
                  <MenuItem value="Daily">Daily</MenuItem>
                </Select>
              </FormControl>
            </Box>
            <Box sx={{ flexGrow: 1 }}>
              <Bar data={keyworddata} options={keywordoptions} height={200} />
            </Box>
          </Box>
          {/* End of Top Searched Keyword */}
          {/* Start of Document Classification */}
          <Box
            sx={{
              backgroundColor: "#fff",
              color: "#000",
              borderRadius: "12px",
              marginTop: 2,
              padding: 2,
              width: "100%",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              boxSizing: "border-box",
            }}
          >
            <Typography
              variant="h6"
              sx={{
                textAlign: "center",
              }}
            >
              Document Classification
            </Typography>
            <Box sx={{ width: '100%', display: 'flex', justifyContent: 'center' }}>
              <PieChart
                series={[
                  {
                    data: [
                      { id: 0, value: 10, label: "Category 1" },
                      { id: 1, value: 15, label: "Category 2" },
                      { id: 2, value: 20, label: "Category 3" },
                      { id: 3, value: 25, label: "Category 4" },
                    ].map((item) => ({
                      ...item,
                      value: (item.value / 70) * 100,
                    })),
                    innerRadius: 30,
                    outerRadius: 100,
                    paddingAngle: 0,
                    cornerRadius: 5,
                    startAngle: 0,
                    endAngle: 360,
                    cx: 150,
                    cy: 150,

                  },
                ]}
                width={400}
                height={275}
                label={false}
                animate
                animationDuration={500}
              />
            </Box>
          </Box>
          {/* End of Document Classification */}
        </Grid2>
      </Grid2>
      {/*End of graph View*/}
      {/* End of Top Searched Keyword */}
    </>
  );
};

export default DashboardOverview;
