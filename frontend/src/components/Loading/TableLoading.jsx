import Lottie from "lottie-react";
import loadingAnimation from "../../assets/lottie/tableLoading.json"; // Add your Lottie file

const LoadingAnimation = () => {
    return (
        <div style={{ display: "flex", justifyContent: "center", alignItems: "center", height: "100%" , width:'100%' }}>
            <Lottie animationData={loadingAnimation} loop />
        </div>
    );
};

export default LoadingAnimation;