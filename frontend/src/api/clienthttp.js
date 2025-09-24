import axios from "axios";

const httpClient = axios.create({
  // baseURL: process.env.REACT_APP_API_BASE_URL,
  timeout: 10000, //"Server is taking too long. Please try again later."(To prevent hanging requests.)
  // withCredentials: true,
});

// 🧱 Default headers for JSON
const axiosConfig = {
  headers: {
    "Content-Type": "application/json",
    // 'Access-Control-Allow-Origin': '*',
  },
};

//later integrate this api
//start
// 🧾 For multipart/form-data (e.g. file upload)
// const configData = {
//   headers: {
//     'Content-Type': 'multipart/form-data',
//     'Access-Control-Allow-Origin': '*',
//   },
// };
// ⬇️ Download headers
// const downloadHeader = {
//   headers: {
//     Accept: 'text/csv',
//     'Access-Control-Allow-Origin': '*',
//   },
// };

// const downloadHeaderPDF = {
//   headers: {
//     Accept: 'application/pdf',
//     'Access-Control-Allow-Origin': '*',
//   },
// };

// const downloadHeaderEXCEL = {
//   headers: {
//     Accept: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
//     'Access-Control-Allow-Origin': '*',
//   },
// };
//end

class Api {
  GET(url, config = axiosConfig) {
    return httpClient.get(url, config).catch((error) => {
      throw error;
    });
  }

  POST(url, payload = {}, config = axiosConfig) {
    return httpClient.post(url, payload, config).catch((error) => {
      throw error;
    });
  }

  PUT(url, payload = {}, config = axiosConfig) {
    return httpClient.put(url, payload, config).catch((error) => {
      throw error;
    });
  }

  DELETE(url, config = axiosConfig) {
    return httpClient.delete(url, config).catch((error) => {
      throw error;
    });
  }
}
export default new Api();
export { httpClient }; //raw axios instance

//later integration start
// 🌐 Multipart (file upload, etc.)
//   POSTDATA(url, payload = {}, config = configData) {
//     return httpClient.post(url, payload, config).catch((error) => error);
//   }

//   PUTDATA(url, payload = {}, config = configData) {
//     return httpClient.put(url, payload, config).catch((error) => error);
//   }

//   // ⬇️ Download endpoints
//   DOWNLOADDATA(url, payload = {}, config = downloadHeader) {
//     return httpClient.post(url, payload, config).catch((error) => error);
//   }

//   DOWNLOADGETCSV(url, config = downloadHeader) {
//     return httpClient.get(url, config).catch((error) => error);
//   }

//   DOWNLOADGETPDF(url, config = downloadHeaderPDF) {
//     return httpClient.get(url, config).catch((error) => error);
//   }

//   DOWNLOADGETEXCEL(url, config = downloadHeaderEXCEL) {
//     return httpClient.get(url, config).catch((error) => error);
//   }
//end
