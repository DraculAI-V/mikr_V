import axios from "axios";
import {OPEN_DOC} from '../constants/APIUrl';
import api from "../api/clienthttp";

export const fetchPdfFile = async ({ pdfName, source_documents }) => {
    const payload = {
        profile: "CORPORATE_STANDARDS",
        module: "ALL_DOCUMENTS",
        pdfName,
        source_documents
    };

    const response = await axios.post("http://192.168.1.43:8005/api/file/download_pdf", payload, {
        responseType: "blob" // Ensure binary data is handled correctly
    });

    return response.data; // Return blob data
};

export const fetchPdfByName = async (payload) => {

  try {
      // const response = await axios.post(
            const response = await api.POST(

        OPEN_DOC, // Replace with your actual endpoint
        { filename: payload.filename },
        {
          responseType: "blob", // Ensures PDF binary data is handled correctly
        }
      );
      console.log('response', response);
      return response.data; // Blob response
    } catch (error) {
      console.error("Failed to fetch PDF:", error);
      throw error;
    }
  };
  