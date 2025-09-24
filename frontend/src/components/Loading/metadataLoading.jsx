import React from "react";
import Skeleton from "@mui/material/Skeleton";
import Box from "@mui/material/Box";

const VerticalSkeleton = () => {
  return (
    <Box width={300} height={400} display="flex" flexDirection="column">
      {/* Top half */}
      <Skeleton variant="rectangular" width="50%" height="100%" animation="wave" />
      
      {/* Bottom half */}
      <Skeleton variant="rectangular" width="50%" height="100%" animation="wave" />
    </Box>
  );
};

export default VerticalSkeleton;
