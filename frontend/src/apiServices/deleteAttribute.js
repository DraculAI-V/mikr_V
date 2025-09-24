import axios from "../api/axiosInstance"; // Import your Axios instance

export const deleteAttributeAPI = async ({ fileName, fieldName }) => {
    try {
        const response = await axios.delete(`/delete-attribute`, {
            data: {
                hard_delete: true, // ✅ Ensuring hard delete
                field_name: fieldName, // ✅ Field name to delete
            },
            params: { file_name: fileName }, // ✅ Passing fileName as a query parameter
        });

        return response.data; // ✅ Return API response
    } catch (error) {
        console.error("Error deleting attribute:", error);
        throw error; // ✅ Ensure proper error handling
    }
};
