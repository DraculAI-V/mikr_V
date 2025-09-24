import logo from "./logo.svg";
import AppRoutes from "./routes/routes";
import { ToastContainer } from "react-toastify";
import "react-toastify/dist/ReactToastify.css";
import { useNavigate} from "react-router-dom";
import { setNavigator } from "./utilis/navigateHelper";
import { useEffect,useState  } from "react";

function App() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true); // loading state for SSO

  useEffect(() => {
    setNavigator(navigate); // ✅ set global navigation function
  }, [navigate]);

  // useEffect(() => {
  
  //   window.opener?.postMessage(
  //     { type: "READY_FOR_TOKEN" },
  //     "http://192.168.1.40:4200"
  //   );

  //   const handleMessage = (event) => {
  //       console.log("full event",event)
  //     if (event.origin !== "http://192.168.1.40:4200") return;

  //     if (event.data.type === "AUTH_TOKEN") {
  //       console.log("✅ Got token from Angular:", event.data.token);
  //       localStorage.setItem("authToken", event.data.token);
  //     }
  //   };

  //   window.addEventListener("message", handleMessage);
  //   return () => window.removeEventListener("message", handleMessage);
  // }, []);

  
// useEffect(() => {
//   const params = new URLSearchParams(window.location.search);
//   const code = params.get("code");

//   if (!code) {
//     // Redirect to CAS
//     const redirectUri = encodeURIComponent(window.location.href);
//     const clientId = "react_client";
//     const casAuthorizeUrl = `http://localhost:8001/authorize?client_id=${clientId}&redirect_uri=${redirectUri}&response_type=code`;
//     window.location.href = casAuthorizeUrl;
//   } else {
//     // Exchange code for token
//     fetch(`http://localhost:3001/api/token?code=${code}`)
//       .then((res) => res.json())
//       .then((data) => {
//         localStorage.setItem("authToken", data.access_token);
//         setLoading(false);
//       })
//       .catch((err) => console.error(err));
//   }
// }, []);


//   if (loading) {
//     return <p>Loading React app...</p>; // can replace with a spinner
//   }


  return (
    <>
      <AppRoutes />

      <ToastContainer
        position="top-right"
        autoClose={3000}
        hideProgressBar={false}
        newestOnTop={false}
        closeOnClick
        pauseOnHover
        draggable
      />
    </>
  );
}

export default App;
