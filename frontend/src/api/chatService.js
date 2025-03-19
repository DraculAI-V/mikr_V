export const fetchChatResponse = async (question, onStreamUpdate) => {
    const payload = {
        question,
        module: "ALL_DOCUMENTS", // Hardcoded module
        profile: "REFERENCES", // Hardcoded profile
    };

    const response = await fetch("http://192.168.1.46:8002/api/chat/chatbot/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
    });

    if (!response.body) throw new Error("No response body");

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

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
                // 🔹 Call the callback function to update Redux
                onStreamUpdate(parsedData);
            } catch (e) {
                console.error("Error parsing JSON chunk:", e);
            }
        }
    }
};
