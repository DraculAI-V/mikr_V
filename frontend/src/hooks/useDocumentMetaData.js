// import { useQuery } from "react-query";
// import axios from "axios";

// const fetchDocumentMetadata = async (documentId) => {
//     const { data } = await axios.get(`http://192.168.1.39:4990/file-metadata/${fileName}`);
//     return data;
// };

// export const useDocumentMetadata = (documentId, enabled) => {
//     return useQuery(["documentMetadata", documentId], () => fetchDocumentMetadata(documentId), {
//         enabled, // Only fetch when the document ID is available
//     });
// };
