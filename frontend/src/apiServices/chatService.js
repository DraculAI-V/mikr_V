import axios from "axios";
import {
  SAVE_QUESTIONS,
  SCRAPE_EXTERNALSOURCES,
  FETCH_ANS_DB,
  CHATBOT_QUERY,
  FETCH_MODULES,
  WEBSITES,
} from "../constants/APIUrl";
import { fetchWithAuth } from "../api/fetchWarperInterceptor";
import api from "../api/clienthttp";

export const fetchChatResponse = async (
  question,
  module,
  token,
  sessionid,
  userid,
  onStreamUpdate,
  signal
) => {
  const payload = {
    question,
    module,
    profile: "literature",
    session_id: sessionid,
    // request_id:requestId,
    // user_id: userid
  };

    // const response = await fetch(CHATBOT_QUERY, {
  const response = await fetchWithAuth(CHATBOT_QUERY, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },

    body: JSON.stringify(payload),
    signal: signal,
  //     headers: {
  //   testHeader: "debug-check"
  // }
  });

  if (!response.body) throw new Error("No response body");

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  let fullAnswer = "";
  let sources = {};
  let image = null;

  const handleParsedChunk = (parsedData) => {
    const { status, answer, source, image: imageData } = parsedData;

    if (status === "streaming") {
      if (answer) fullAnswer += answer;
      if (source) {
        for (const [doc, entries] of Object.entries(source)) {
          if (!sources[doc]) sources[doc] = [];
          sources[doc] = [...sources[doc], ...entries];
        }
      }
    } else if (status === "image_generated") {
      image = imageData;
    }

    // Always push update to UI
    onStreamUpdate(parsedData);
  };

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });

    let boundary;
    while ((boundary = buffer.indexOf("}{")) !== -1) {
      const jsonChunk = buffer.substring(0, boundary + 1);
      buffer = buffer.substring(boundary + 1);

      try {
        const parsedData = JSON.parse(jsonChunk);
        handleParsedChunk(parsedData);
      } catch (e) {
        console.error("Error parsing JSON chunk:", e);
      }
    }
  }

  // Final chunk
  if (buffer) {
    try {
      const parsedData = JSON.parse(buffer);
      handleParsedChunk(parsedData);
    } catch (e) {
      console.error("Error parsing final chunk:", e);
    }
  }

  // ✅ Save full response to DB
  // try {
  //     await fetch(SAVE_QUESTIONS, {
  //         method: "POST",
  //         headers: {
  //             "Content-Type": "application/json",
  //             Authorization: `Bearer ${token}`,
  //         },
  //         body: JSON.stringify({
  //             // profile: "literature",
  //             // module,
  //             question,
  //             // session_id:"683edab271337e6784c87603",
  //             session_id: sessionid,
  //             answer: fullAnswer,
  //             image: image || null,
  //             source: Object.keys(sources).length ? sources : null,
  //         }),
  //     });

  //     console.log("🧠 Answer saved:", fullAnswer);
  //     if (image) console.log("🖼️ Image saved");
  //     if (Object.keys(sources).length) console.log("📚 Sources saved");
  // } catch (e) {
  //     console.error("❌ Failed to save chat to DB:", e);
  // }
};

export const fetchAnswerFromExternalSource = async (
  question,
  sessionid,
  token,
  userid,
  selectedSpeed,
  selectedFocusCode,
  selectedContext,
  onStreamUpdate,
  signal
) => {
  const payload = {
    keyword: question,
    session_id: sessionid,
    context_suffix: selectedContext,
    max_results: 3,
    priority_websites: ["all"],
    enable_fallback: true,
    use_question_history: false,
    num_links: 3,
    // user_id: userid
  };

  try {
    // const response = await fetch("http://192.168.1.43:8003/api/chatbot/scrape", {
    // const response = await fetch(SCRAPE_EXTERNALSOURCES, {
    const response = await fetchWithAuth(SCRAPE_EXTERNALSOURCES, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        // "Accept": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(payload),
      signal: signal,
    });

    if (!response.body) throw new Error("No response body");

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    let fullAnswer = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });

      let boundary;
      while ((boundary = buffer.indexOf("}{")) !== -1) {
        const jsonChunk = buffer.substring(0, boundary + 1);
        buffer = buffer.substring(boundary + 1);

        try {
          const parsedData = JSON.parse(jsonChunk);
          const answerPart = parsedData?.answer || "";
          fullAnswer += answerPart;

          if (onStreamUpdate) onStreamUpdate(parsedData);
        } catch (e) {
          console.error("Error parsing streamed chunk:", e);
        }
      }
    }

    // Handle the remaining buffer
    if (buffer) {
      try {
        const parsedData = JSON.parse(buffer);
        const answerPart = parsedData?.answer || "";
        fullAnswer += answerPart;

        if (onStreamUpdate) onStreamUpdate(parsedData);
      } catch (e) {
        console.error("Error parsing final chunk:", e);
      }
    }

    return fullAnswer;
  } catch (error) {
    console.error("Error fetching streamed external source:", error);
    throw error;
  }
};

export const fetchAnsOnclickQue = async (question, token, userid) => {
  const payload = {
    // question:question,
    session_id: question,
    // user_id: userid
  };
  console.log(token);

  // const response = await fetch(FETCH_ANS_DB, {

  //     method: "POST",
  //     headers: {
  //         "Content-Type": "application/json",
  //         Authorization: `Bearer ${token}`, // 🔐 Add token here
  //     },
  //     body: JSON.stringify(payload),
  // });
  //Ensure response is in JSON format (non-streamed)
  // const data = await response.json();
  try {
    // const response = await axios.post(FETCH_ANS_DB, payload, {
    const response = await api.POST(FETCH_ANS_DB, payload, {

    //   headers: {
    //     "Content-Type": "application/json",
    //     Authorization: `Bearer ${token}`, // 🔐 Add token here
    //   },
    });
    const data = response.data;

    console.log(data.answer);
    console.log(data.image);
    if (!data) {
      throw new Error("No response data from the server");
    }

    return data;
  } catch (error) {
    console.error("Error fetching answer:", error);
    throw error;
  }
};

// export const fetchModules = async (token) => {
//   const response = await fetch(FETCH_MODULES, {
//     headers: {
//       Authorization: `Bearer ${token}`,
//     },
//   });
//   if (!response.ok) {
//     throw new Error("Failed to fetch modules");
//   }
//   const data = await response.json();
//   console.log(data);
//   return data;

//   // setModuleList(data); // API should return { modules: ["DOCUMENTS", "MoU", ...] }
// };

export const fetchModules = async (token) => {
  try {
    // const response = await axios.get(FETCH_MODULES, {
    const response = await api.GET(FETCH_MODULES, {
   
    //   headers: {
    //     Authorization: `Bearer ${token}`,
    //   },
    });

    const data = response.data;
    console.log(data);
    return data;
  } catch (error) {
    console.error("Failed to fetch modules:", error);
    throw new Error("Failed to fetch modules");
  }
};

// export const fetchWebsites = async (token) => {
//   const response = await fetch(
//     WEBSITES
//     // headers: {
//     //     Authorization: `Bearer ${token}`,
//     // },
//   );
//   if (!response.ok) {
//     throw new Error("Failed to fetch modules");
//   }
//   const data = await response.json();
//   console.log(data);
//   return data.websites; // ✅ return the array directly
// };

export const fetchWebsites = async (token) => {
  try {
    // const response = await axios.get(WEBSITES, {
    const response = await api.GET(WEBSITES, {

    //   headers: {
    //     Authorization: `Bearer ${token}`,
    //   },
    });
    console.log(response.data);
    return response.data.websites; // ✅ return the array directly
  } catch (error) {
    throw new Error("Failed to fetch modules");
  }
};