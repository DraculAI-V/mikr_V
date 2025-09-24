import {
  requestResetToken,
  requestResetTokenSuccess,
  requestResetTokenFailure,
  resetPassword,
  resetPasswordSuccess,
  resetPasswordFailure,
} from "../redux/forgotPasswordSlice";
import axios from "axios";
import { FORGOT_PASSWORD, RESET_PASSWORD } from "../constants/APIUrl";
import api from "../api/clienthttp";

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || "";

console.log(API_BASE_URL);

export const requestResetTokenAsync = (payload) => async (dispatch) => {
  dispatch(requestResetToken());
  try {
    // Ensure the payload matches the API's expected format
    const formattedPayload = {
      email: payload.email,
      security_question: payload.question, // Correct key
      security_answer: payload.answer, // Correct key
    };

    // const response = await axios.post(FORGOT_PASSWORD

    const response = await api.POST(FORGOT_PASSWORD, formattedPayload);
    dispatch(requestResetTokenSuccess(response.data.reset_token));
  } catch (error) {
    dispatch(
      requestResetTokenFailure(error.response?.data || "An error occurred")
    );
  }
};

export const resetPasswordAsync = (payload) => async (dispatch) => {
  dispatch(resetPassword());
  try {
    const formattedPaylod = {
      token: payload.token,
      password: payload.newPassword,
    };
    // await axios.post(RESET_PASSWORD, formattedPaylod);
    await api.POST(RESET_PASSWORD, formattedPaylod);
    dispatch(resetPasswordSuccess());
  } catch (error) {
    dispatch(resetPasswordFailure(error.response.data));
  }
};
