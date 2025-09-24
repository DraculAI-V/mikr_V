import axios from "axios";

import { FETCH_LIST_FOLDER, DELETE_BY_NAME ,FILE_METADATA} from '../constants/APIUrl';


export const fetchDocuments = (token) => async () => {
    console.log("going inside the fetchDocuments api block")


    // const response = await axios.get("http://192.168.1.33:4990/api/dms/list-folder/"); // Update API URL
    const response = await axios.get(FETCH_LIST_FOLDER, {

        headers: {
            'Authorization': `Bearer ${token}`
        }
    }); // Update API URL
    console.log("response.data", response.data)

    return response.data;

};


export const deleteDocument = async (fileName, token) => {

    console.log("going inside the delete api block")
    // const { data } = await axios.delete(`http://192.168.1.36:4990/api/dms/delete-by-name/${fileName}`);
    // const { data } = await axios.delete(`http://192.168.1.40:8700/api/dms/delete-by-name/${fileName}`, {
    const { data } = await axios.delete(`${DELETE_BY_NAME}/${fileName}`, {
      

        headers: {
            'Authorization': `Bearer ${token}`
        }
    });

    return data;
};

export const fetchMetadataAPI = async (document, token) => {
    try {

        if (!token) {
            console.log("token is not passing", token)
        }
        else {
            const response = await axios.get(`${FILE_METADATA}/${document}`, {

                headers: {
                    'Authorization': `Bearer ${token}`
                }
            });


            console.log("API Response:", response.data);
            return response.data;
        }
    } catch (error) {
        console.error("API Error:", error);
        throw error; // Ensures React Query handles the error properly
    }
};



