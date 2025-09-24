import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useDispatch, useSelector } from "react-redux";
import { setDocumentMetadata } from "../redux/documentswitchslice";
import axios from "axios";
import { fetchMetadataAPI } from '../apiServices/documentRepoService';


// API Call Function
// const fetchMetadataAPI = async (document, token) => {
//     try {

//         if (!token) {
//             console.log("token is not passing",token)
//         }
//         else {
//             const response = await axios.get(`http://172.16.69.252:8700/api/dms/file-metadata/${document}`, {

//                 headers: {
//                     'Authorization': `Bearer ${token}`
//                 }
//             });


//             console.log("API Response:", response.data);
//             return response.data;
//         }
//     } catch (error) {
//         console.error("API Error:", error);
//         throw error; // Ensures React Query handles the error properly
//     }
// };

// Custom Hook for Fetching Metadata
export const useFetchMetadata = () => {
    const dispatch = useDispatch(); // ✅ Move useDispatch() here
    const queryClient = useQueryClient();
    const token = useSelector((state) => state.auth.token);
    // console.log("token inside the useFetchMetadata ",token)

    return useMutation({
        // mutationFn: fetchMetadataAPI,
        mutationFn: (document)=>fetchMetadataAPI(document,token),
        onMutate: async (document) => {
            console.log("Fetching metadata for:", document);
        },
        onSuccess: (data) => {
            console.log("Metadata successfully fetched:", data);

            if (data) {
                dispatch(setDocumentMetadata(data)); // ✅ Now dispatch is correctly used
            } else {
                console.warn("Received empty metadata response.");
            }

            console.log("Done fetching metadata");
        },
        onError: (error) => {
            console.error("Error fetching metadata:", error);
        },
    });
};
