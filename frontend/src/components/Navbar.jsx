import { Box, Typography, Avatar } from "@mui/material";
import { useSelector, useDispatch } from "react-redux";
import user from "../assets/images/user.svg";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { activeUsers } from "../apiServices/navBarServices";
import React, { useState, useEffect } from "react";
import { setactiveUsersCount } from "../redux/navBarSlice";

const Navbar = () => {
  const dispatch = useDispatch();

  const UsersCount = useSelector((state) => state.navbar.activeUsersCount);
  const Name = useSelector((state) => state.auth.name);
  const token = useSelector((state) => state.auth.token);
  const loginUsersRefetchInterval =
    parseInt(process.env.REACT_APP_LOGINUSERS_REFETCH_INTERVAL, 10) || 30000;

  console.log(Name);
  console.log(UsersCount);

  const Designation = useSelector((state) => state.auth.designation);
  const auth = useSelector((state) => state.auth);
  console.log("Full auth state:", auth);

  const getInitials = (name) => {
    if (!name) return "";
    const nameParts = name.trim().split(" ");
    if (nameParts.length === 1) return nameParts[0][0].toUpperCase();
    return nameParts[0][0].toUpperCase() + nameParts[1][0].toUpperCase();
  };

  const { data: activeUser, isSuccess: isActiveUserSuccess } = useQuery({
    queryKey: ["activeuser"],
    queryFn: activeUsers,
    enabled: !!token, // only call after login
    // refetchInterval: 30000, // 🔁 Poll every 30 seconds
    refetchInterval: loginUsersRefetchInterval,
    refetchIntervalInBackground: true, // ✅ Continue polling even if tab is inactive
  });

  useEffect(() => {
    if (isActiveUserSuccess && activeUser?.loggin_users !== undefined) {
      // if (isActiveUserSuccess && activeUser?.logged_in_users !== undefined) {
      // dispatch(setVisitorCount(visitorData.total_visited));
      dispatch(setactiveUsersCount(activeUser.loggin_users));
      //dispatch(setactiveUsersCount(activeUser.logged_in_users));
    }
  }, [isActiveUserSuccess, activeUser, dispatch]);

  return (
    <>
      {/* Navbar Container */}
      <Box
        sx={{
          position: "absolute",
          top: 0,
          left: 0,
          right: 0,
          // zIndex: 1000, // ensures it stays on top
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          p: 0.2,
          bgcolor: "background.default",
          flexWrap: "wrap", // ✅ allows wrapping on small screens
        }}
      >
        {/* Left: Active Users Count */}
        <Box
          sx={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            // px: 2,
            px: { xs: 5, sm: 2 }, // reduce horizontal padding on small screens
            // minWidth: { xs: "3rem", sm: "auto" }, // prevent it from being too wide
          }}
        >
          <Typography
            sx={{
              fontWeight: "bold",
              fontSize: { xs: "1rem", md: "1.5rem", lg: "1.5rem" },
              color: "#0AA993",
            
            }}
          >
            {UsersCount}
          </Typography>
          <Typography
            sx={{
              fontSize: { xs: "0.7rem", sm: "0.8rem" },
              fontWeight: "bold",
              }}
          >
            Active Users
          </Typography>
        </Box>

        {/* Centered Title */}
        <Typography
          variant="h6"
          sx={{
            flexGrow: 1,
            textAlign: "center",
            fontWeight: "bold", // Makes text fully bold
            color: "transparent",
            background: "linear-gradient(90deg, #0AA993, #005F73)", // Sea green gradient
            WebkitBackgroundClip: "text",
            WebkitTextFillColor: "transparent",
            fontSize: { xs: "1rem", sm: "1.3rem", md: "1.5rem" }, // ✅ responsive font size
            mx: { xs: 1, sm: 3 },
            whiteSpace: "nowrap",
            overflow: "hidden",
            textOverflow: "ellipsis",
          }}
        >
          <Box component="span" sx={{ display: { xs: "none", sm: "inline" } }}>
            Maritime Interactive Knowledge Repository
          </Box>
          <Box component="span" sx={{ display: { xs: "inline", sm: "none" } }}>
            MIKR
          </Box>
        </Typography>

        {/* <Typography variant="h6" sx={{ flexGrow: 1, textAlign: "center", fontWeight: "bold" }}>
                    MIK
                </Typography>
                 */}
        {/* User Info at the Right End */}
        <Box sx={{ display: "flex", alignItems: "center", gap: 1.5 }}>
          {/* Circular Avatar Box */}
          <Avatar
            sx={{
              bgcolor: "#009688",
              width: { xs: 32, sm: 40, md: 48, lg: 56 }, // changes with screen
              height: { xs: 32, sm: 40, md: 48, lg: 56 },
            }}
          >
            {getInitials(Name)}
          </Avatar>

          {/* <img src={user}
                            alt="MIK Logo">

                        </img> */}

          {/* Name & Designation */}
          <Box sx={{ display: { xs: "none", sm: "block" } }}>
            {/* <Typography variant="h6">Name</Typography> */}
            <Typography variant="h6">{Name}</Typography>

            <Typography variant="body2" sx={{ color: "#7A7A7A" }}>
              {Designation}
            </Typography>
          </Box>
        </Box>
      </Box>

      {/* Horizontal Line */}
      <Box
        sx={{
          width: "100%",
          height: "2px",
          backgroundColor: "#CACACA",
          mt: 4, // Adjust margin to place it below the header
          mb: 4,
          display: { xs: "none", sm: "none", md: "block" },
        }}
      />
    </>
  );
};

export default Navbar;
