import React from "react";
import Lottie from "lottie-react";
import errorAnimation from "../assets/lottie/errorPageLoad.json"; // Lottie animation JSON

class ErrorBoundary extends React.Component {
    constructor(props) {
        super(props);
        this.state = { hasError: false };
    }

    static getDerivedStateFromError(error) {
        return { hasError: true };
    }

    componentDidCatch(error, errorInfo) {
        console.error("Error in Suspense Component:", error, errorInfo);
    }

    render() {
        if (this.state.hasError) {
            return (
                <div style={styles.container}>
                    <Lottie animationData={errorAnimation} style={styles.animation} />
                    <p style={styles.text}></p>
                </div>
            );
        }
        return this.props.children;
    }
}

const styles = {
    container: {
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        height: "100vh", // Full viewport height
        padding: "20px",
        textAlign: "center",
        boxSizing: "border-box",
    },
    animation: {
        width: "60%", // Default size for larger screens (increase size)
        maxWidth: "500px", // Maximum width of the animation
    },
    text: {
        fontSize: "1.5rem",
        marginTop: "20px",
        color: "#333",
    },
};

// Responsive Styles using inline `@media` query through `@media (max-width: 600px)`
const responsiveStyles = `
    @media (max-width: 600px) {
        .error-text { font-size: 1.2rem; } 
        .error-animation { width: 80%; max-width: 300px; } 
    }
    @media (max-width: 1024px) {
        .error-animation { width: 50%; max-width: 400px; } 
    }
`;

// Inject CSS into the page
const styleTag = document.createElement("style");
styleTag.innerHTML = responsiveStyles;
document.head.appendChild(styleTag);

export default ErrorBoundary;
