
const API_BASE_URL =
    process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

// Common API request handler
async function request(endpoint, options = {}) {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, options);

    let data;

    try {
        data = await response.json();
    } catch {
        data = null;
    }

    if (!response.ok) {
        const message =
            data?.detail || data?.message || "Something went wrong.";

        throw new Error(
            typeof message === "string" ? message : JSON.stringify(message)
        );
    }

    return data;
}

// Chat API
export async function sendChatMessage(question, conversationId = null) {
    return request("/api/chat", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({
            question,
            conversation_id: conversationId,
        }),
    });
}

// Conversation APIs
export async function getConversations() {
    return request("/api/conversations");
}

export async function getConversation(conversationId) {
    return request(`/api/conversations/${conversationId}`);
}

export async function deleteConversation(conversationId) {
    return request(`/api/conversations/${conversationId}`, {
        method: "DELETE",
    });
}

// Document APIs
export async function getDocuments() {
    return request("/api/documents");
}

export async function uploadDocument(file) {
    const formData = new FormData();
    formData.append("file", file);

    return request("/api/documents/upload", {
        method: "POST",
        body: formData,
    });
}

export async function deleteDocument(documentId) {
    return request(`/api/documents/${documentId}`, {
        method: "DELETE",
    });
}
