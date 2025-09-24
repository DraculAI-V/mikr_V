import axios from "axios";
import {NUM_LOGGEDIN} from '../constants/APIUrl';
import api from "../api/clienthttp";

export const activeUsers = async () => {


    try {
        // const response = await axios.get(
                const response = await api.GET(
  
            NUM_LOGGEDIN,
            // "http://192.168.1.50:8500/api/auth/num_loggedin",

        );
        console.log(response.data)
        return response.data; // { status, count, message }


    } catch (error) {
        console.error("❌ Error fetching visitor count:", error.message);

        return { message: "Error" }; // fallback
    }
};
