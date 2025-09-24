import { useQuery } from "@tanstack/react-query";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import axios from "axios";
import { useDispatch, useSelector } from "react-redux";
import { setDocumentsRepo } from "../redux/documentRepositorySlice";

import { fetchDocuments,deleteDocument } from '../apiServices/documentRepoService';


// const fetchDocuments = (token) => async () => {
//     console.log("going inside the fetchDocuments api block")


//     // const response = await axios.get("http://192.168.1.33:4990/api/dms/list-folder/"); // Update API URL
//     const response = await axios.get("http://192.168.1.40:8700/api/dms/list-folder/", {

//         headers: {
//             'Authorization': `Bearer ${token}`
//         }
//     }); // Update API URL
//     console.log("response.data", response.data)

//     return response.data;

// };

// const deleteDocument = async (fileName, token) => {

//     console.log("going inside the delete api block")
//     // const { data } = await axios.delete(`http://192.168.1.36:4990/api/dms/delete-by-name/${fileName}`);
//     const { data } = await axios.delete(`http://192.168.1.40:8700/api/dms/delete-by-name/${fileName}`, {
//         headers: {
//             'Authorization': `Bearer ${token}`
//         }
//     });

//     return data;
// };


export const useDocuments = () => {
    const dispatch = useDispatch();
    const cachedDocuments = useSelector((state) => state.documentRepo.documents);
    const token = useSelector((state) => state.auth.token);
    return useQuery({
        queryKey: ["documents"],
        queryFn: fetchDocuments(token),
        initialData: cachedDocuments.length > 0 ? cachedDocuments : undefined, // ✅ Use cached data
        staleTime: 1000 * 60 * 2, // ✅ 2 minutes before refetching
        onSuccess: (data) => {
            dispatch(setDocumentsRepo(data)); // Store documents in Redux
        },
    });
};



export const useDeleteDocument = () => {

    const dispatch = useDispatch();
    const queryClient = useQueryClient();
    const token = useSelector((state) => state.auth.token);

    console.log("tokennn")

    return useMutation({


        mutationFn: (fileName)=>deleteDocument(fileName,token), // ✅ Define mutation function properly
        onMutate: async (fileName) => {
            console.log("inside the delete mutation")

            await queryClient.cancelQueries(["documents"]); // ✅ Cancel ongoing queries

            // Get current cached documents, ensuring it's an array
            const previousDocuments = queryClient.getQueryData(["documents"]) || [];

            // ✅ Ensure `previousDocuments` is an array before filtering
            if (Array.isArray(previousDocuments)) {
                dispatch(setDocumentsRepo(previousDocuments.filter(doc => doc.Document_Name !== fileName)));
            }

            return { previousDocuments }; // Store previous state for rollback
        },
        onSuccess: () => {
            queryClient.invalidateQueries(["documents"]); // ✅ Ensure fresh data
        },
        onError: (error, _, context) => {
            console.error("Error deleting document:", error);

            // ✅ Rollback Redux state if deletion fails
            if (context?.previousDocuments && Array.isArray(context.previousDocuments)) {
                dispatch(setDocumentsRepo(context.previousDocuments));
            }
        },
    });
};
