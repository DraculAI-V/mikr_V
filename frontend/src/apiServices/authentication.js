import axios from "axios";
import { loginSuccess, loginFailure, logout } from "../redux/authSlice";
import {
  registerStart,
  registerSuccess,
  registerFailure,
} from "../redux/registrationSlice";
import { encryptText } from "../features/credintialsEncryption/credentialsEncryption";
import { LOGIN, VERIFY, REGISTER, LOGOUT } from "../constants/APIUrl";
import { startNewChatSession } from "../apiServices/sidebarService";
import { startRefreshScheduler } from "../api/refreshscheduler";
import api from "../api/clienthttp";
import { setSelectedWeb } from "../redux/chatSlice"; // adjust path as needed
import { globalLogout } from "../redux/globalLogut";

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL;

export const handleLogin = async (
  dispatch,
  email,
  password,
  rememberMe,
  navigate
) => {
  console.log(API_BASE_URL);

  try {
    const payload = {
      username: email,
      password: password,
    };

    console.log("Login Payload:", payload);

    // First API call: Get Access Token
    // const response = await axios.post(`${API_BASE_URL}/api/auth/login`, payload);
    // const response = await axios.post(LOGIN, payload,
    //   {withCredentials: true});

    const response = await api.POST(LOGIN, payload);

    console.log(response.data.access_token);
    if (response.status === 200 && response.data.access_token) {
      const accessToken = response.data.access_token;
      const accessToken_Time = response.data.access_token_time;
      const refreshToken = response.data.refresh_token;
      const refreshToken_Time = response.data.refresh_token_time;

      // Second API call: Get User Role (only if access token is available)
      // const userResponse = await axios.post(`${API_BASE_URL}/api/auth/verify`, {},
      // const userResponse = await axios.post(VERIFY, {},

      dispatch(
        loginSuccess({
          token: accessToken,
          refreshToken,
          // email,
          password,
          // isSuperUser: false,
          // userid: null,
          // name: "",
          // designation: "",
          // remember: rememberMe,
        })
      );

      const userResponse = await api.POST(
        VERIFY,
        {}

        // {
        //   headers: {
        //     Authorization: `Bearer ${accessToken}`,
        //   },
        // }
      );
      //  const data=userResponse.data;
      //  console.log("data",data);
      const userid = userResponse.data.user.id;
      console.log("userid", userid);

      const name = userResponse.data.user.fullname;
      console.log("name", name);

      const designation = userResponse.data.user.designation;
      console.log("userid", designation);

      const email = userResponse.data.user.email;
      console.log("email", email);

      const isAdmin = userResponse.data.user.is_superuser;
      console.log("isAdmin", isAdmin);

      // Dispatch Redux action
      dispatch(
        loginSuccess({
          token: accessToken,
          refreshToken: refreshToken,
          email: email,
          password,
          isSuperUser: isAdmin,
          userid: userid,
          name: name,
          designation: designation,
          remember: rememberMe,
        })
      );

      // startRefreshScheduler(accessToken_Time, refreshToken_Time);

      // Redirect based on user role
      // navigate(isAdmin ? "/Admin" : "/dashboard");
      navigate(isAdmin ? "/Admin" : "/chatbot");

      // 👇 Reset selectedWeb to false after login
      dispatch(setSelectedWeb(false));

      // ✅ Start a new chat session on login
      dispatch(startNewChatSession(accessToken));
    } else {
      throw new Error("Authentication failed");
    }
  } catch (error) {
    console.error("Login error:", error.response.data);
    let errorMessage =
      "Invalid username/password or User token is missing. Please try again.";
    
    //   if (error.response && error.response.data ) {
    //   errorMessage = error.response.data;
    // }

    dispatch(loginFailure(errorMessage));
  }
};

export const logoutApi =
  (token, reason = "manual") =>
  async (dispatch) => {
    try {
      // const response = await axios.post(
      const response = await api.POST(
        LOGOUT,
        // "http://192.168.1.50:8500/api/auth/logout", // ✅ Your new endpoint
        {}
        // {
        //   headers: {
        //     Authorization: `Bearer ${token}`, // 🔐 Include auth token
        //   },
        // }
      );

      console.log(response.data);
      // ✅ Clear Redux state
      // dispatch(logout());
      // dispatch(logout(reason));
      // Instead of only auth.logout, call full cleanup
      await dispatch(globalLogout(reason));

      return response.data; // Optional: return session ID or response data
    } catch (error) {
      //alreading doing error in interceptors no need to do dispatch logout
      // if (error.response?.status === 401 || error.response?.status === 403) {
      //   // Token is expired
      //   dispatch(logout("expired"));
      // } else {
      //   // Other errors can be handled here
      //   console.error("Logout failed:", error);
      // }
      throw error;
    }
  };

export const handleRegistration = (formData) => async (dispatch) => {
  dispatch(registerStart());

  try {
    // Ensure the payload structure matches the expected API format
    const payload = {
      email: formData.email,
      password: formData.password,
      fullname: formData.fullname,
      organization: formData.organization,
      designation: formData.designation,
      confirm_password: formData.confirm_password,
      security_question: formData.security_question,
      security_answer: formData.security_answer,
    };

    console.log("Payload being sent:", payload); // Debugging

    // const response = await axios.post(
    //   `${API_BASE_URL}/api/user/register`,
    // const response = await axios.post(
    const response = await api.POST(REGISTER, JSON.stringify(payload), {
      headers: { "Content-Type": "application/json" },
    });

    console.log("Registration Success:", response.data); // Debugging
    // dispatch(registerSuccess(response.data));
    if (response.status === 200 || response.status === 201) {
      dispatch(registerSuccess(response.data));
    }
  } catch (error) {
    console.error("Registration Error:", error.response?.data || error.message);

    dispatch(
      registerFailure(
        error.response?.data?.message ||
          "Registration failed. Please try again."
      )
    );
  }
};
