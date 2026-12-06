
"use client";

import { useState } from "react";
import styles from "./page.module.css";

import Sidebar from "../components/Sidebar";
import ChatHeader from "../components/ChatHeader";
import WelcomeScreen from "../components/WelcomeScreen";
import ChatMessages from "../components/ChatMessages";

import {
  sendChatMessage,
  getDocuments,
  getConversations,
  getConversation,
  deleteDocument,
  deleteConversation,
  uploadDocument,
} from "../services/api";

export default function Home() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [activeChat, setActiveChat] = useState("New Chat");
  const [conversationId, setConversationId] = useState(null);

  const [activeView, setActiveView] = useState("chat");
  const [documents, setDocuments] = useState([]);
  const [conversations, setConversations] = useState([]);

  const [isLoading, setIsLoading] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [isDragging, setIsDragging] = useState(false);

  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  function getList(data, key) {
    if (Array.isArray(data)) return data;
    return data?.[key] || [];
  }

  function handleNewChat() {
    setActiveView("chat");
    setMessages([]);
    setQuestion("");
    setActiveChat("New Chat");
    setConversationId(null);
    setError("");

    if (activeView === "chat" && messages.length === 0) {
      setNotice("You're already in a new chat.");
    } else {
      setNotice("");
    }
  }

  async function handleShowDocuments() {
    setActiveView("documents");
    setError("");
    setNotice("");
    setIsLoading(true);

    try {
      const response = await getDocuments();
      setDocuments(getList(response, "documents"));
    } catch (err) {
      setError(err.message || "Unable to load documents.");
    } finally {
      setIsLoading(false);
    }
  }

  async function handleShowHistory() {
    setActiveView("history");
    setError("");
    setNotice("");
    setIsLoading(true);

    try {
      const response = await getConversations();
      setConversations(getList(response, "conversations"));
    } catch (err) {
      setError(err.message || "Unable to load chat history.");
    } finally {
      setIsLoading(false);
    }
  }

  async function handleOpenConversation(id) {
    setIsLoading(true);
    setError("");

    try {
      const response = await getConversation(id);
      const conversation = response?.conversation || response;
      const historyMessages = conversation?.messages || [];

      setMessages(
        historyMessages.map((message, index) => ({
          id: message.id || index,
          role: message.role || "user",
          content:
            message.content ||
            message.answer ||
            message.question ||
            "",
          sources: message.sources || [],
        }))
      );

      setConversationId(id);

      setActiveChat(
        conversation.title ||
        conversation.name ||
        "Previous Conversation"
      );

      setActiveView("chat");
      setQuestion("");
      setNotice("");
    } catch (err) {
      setError(err.message || "Unable to open this conversation.");
    } finally {
      setIsLoading(false);
    }
  }

  async function handleDeleteDocument(id) {
    if (!window.confirm("Are you sure you want to delete this document?")) {
      return;
    }

    setError("");
    setNotice("");

    try {
      await deleteDocument(id);

      setDocuments((previous) =>
        previous.filter((document) => document.id !== id)
      );

      setNotice("Document deleted successfully.");
    } catch (err) {
      setError(err.message || "Unable to delete document.");
    }
  }

  async function handleDeleteConversation(id) {
    if (!window.confirm("Delete this conversation?")) return;

    try {
      await deleteConversation(id);

      setConversations((previous) =>
        previous.filter(
          (conversation) =>
            (conversation.id || conversation.conversation_id) !== id
        )
      );

      if (conversationId === id) {
        handleNewChat();
      }

      setNotice("Conversation deleted successfully.");
    } catch (err) {
      setError(err.message || "Unable to delete conversation.");
    }
  }

  async function handleUpload(file) {
    if (!file || isUploading) return;

    setIsUploading(true);
    setError("");
    setNotice("");

    try {
      await uploadDocument(file);

      const response = await getDocuments();
      setDocuments(getList(response, "documents"));

      setNotice("Document uploaded successfully.");
    } catch (err) {
      setError(err.message || "Unable to upload document.");
    } finally {
      setIsUploading(false);
    }
  }

  function handleFileInput(event) {
    const file = event.target.files?.[0];

    if (file) {
      handleUpload(file);
    }

    event.target.value = "";
  }

  function handleDragOver(event) {
    event.preventDefault();

    if (!isUploading) {
      setIsDragging(true);
    }
  }

  function handleDragLeave(event) {
    event.preventDefault();
    setIsDragging(false);
  }

  function handleDrop(event) {
    event.preventDefault();
    setIsDragging(false);

    if (isUploading) return;

    const file = event.dataTransfer.files?.[0];

    if (file) {
      handleUpload(file);
    }
  }

  function getFileType(filename = "") {
    const extension = filename.split(".").pop().toLowerCase();

    if (extension === "pdf") return "PDF";
    if (extension === "docx") return "DOCX";
    if (extension === "txt") return "TXT";

    return "FILE";
  }

  // Enter sends the question.
  // Shift + Enter creates a new line.
  function handleQuestionKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();

      if (!isLoading && question.trim()) {
        event.currentTarget.form?.requestSubmit();
      }
    }
  }

  async function handleSubmit(event) {
    event.preventDefault();

    const submittedQuestion = question.trim();

    if (!submittedQuestion) {
      setError("Please enter a question before sending.");
      return;
    }

    if (isLoading) return;

    setQuestion("");
    setError("");
    setNotice("");
    setActiveView("chat");

    setMessages((previous) => [
      ...previous,
      {
        id: Date.now(),
        role: "user",
        content: submittedQuestion,
      },
    ]);

    if (activeChat === "New Chat") {
      setActiveChat(
        submittedQuestion.length > 35
          ? submittedQuestion.slice(0, 35) + "..."
          : submittedQuestion
      );
    }

    setIsLoading(true);

    try {
      const response = await sendChatMessage(
        submittedQuestion,
        conversationId
      );

      setConversationId(response.conversation_id);

      setMessages((previous) => [
        ...previous,
        {
          id: Date.now() + 1,
          role: "assistant",
          content: response.answer
            .replace(/【Source\s+\d+:[^】]*】/g, "")
            .trim(),
          sources: response.sources || [],
        },
      ]);
    } catch (err) {
      setError(
        err.message || "Unable to get a response from the server."
      );
    } finally {
      setIsLoading(false);
    }
  }

  const indexedDocuments = documents.filter(
    (document) =>
      (document.status || "").toLowerCase() === "indexed"
  ).length;

  return (
    <main className={styles.workspace}>
      <Sidebar
        onNewChat={handleNewChat}
        onShowDocuments={handleShowDocuments}
        onShowHistory={handleShowHistory}
        activeView={activeView}
      />

      <section className={styles.mainContent}>
        <ChatHeader
          title={
            activeView === "documents"
              ? "Documents"
              : activeView === "history"
                ? "Chat History"
                : activeChat
          }
        />

        <div className={styles.chatArea}>
          {/* CHAT VIEW */}

          {activeView === "chat" && (
            <>
              {messages.length === 0 ? (
                <WelcomeScreen />
              ) : (
                <ChatMessages messages={messages} />
              )}
            </>
          )}

          {/* DOCUMENTS VIEW */}

          {activeView === "documents" && (
            <div className={styles.documentPanel}>

              <div className={styles.documentIntro}>
                <h2>Your Documents</h2>
                <p>
                  Upload and manage your company knowledge
                  documents in one place.
                </p>
              </div>

              {/* Document Statistics */}

              <div className={styles.documentStats}>
                <div className={styles.statCard}>
                  <span>Total Documents</span>
                  <strong>{documents.length}</strong>
                </div>

                <div className={styles.statCard}>
                  <span>Indexed Documents</span>
                  <strong>{indexedDocuments}</strong>
                </div>
              </div>

              {/* Upload Area */}

              <label
                className={`${styles.uploadZone} ${isDragging ? styles.uploadZoneActive : ""
                  }`}
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
              >
                <div className={styles.uploadIcon}>
                  ↑
                </div>

                <strong>
                  {isUploading
                    ? "Uploading document..."
                    : "Drag and drop your document here"}
                </strong>

                <p>
                  Or click to browse files · PDF, DOCX and TXT
                </p>

                <input
                  type="file"
                  accept=".pdf,.docx,.txt"
                  className={styles.uploadInput}
                  onChange={handleFileInput}
                  disabled={isUploading}
                />
              </label>

              {/* Document List */}

              <h3 className={styles.documentListTitle}>
                Uploaded Documents
              </h3>

              {isLoading ? (
                <p>Loading documents...</p>
              ) : documents.length === 0 ? (
                <div className={styles.emptyState}>
                  <h3>No documents uploaded yet</h3>
                  <p>
                    Your uploaded company documents will
                    appear here. Upload a PDF, DOCX or TXT
                    file to get started.
                  </p>
                </div>
              ) : (
                <div className={styles.documentGrid}>
                  {documents.map((document) => {
                    const filename =
                      document.filename || "Untitled document";

                    return (
                      <div
                        key={document.id}
                        className={styles.documentCard}
                      >
                        <div className={styles.documentInfo}>
                          <div className={styles.documentIcon}>
                            {getFileType(filename)}
                          </div>

                          <div className={styles.documentDetails}>
                            <strong>{filename}</strong>

                            <div className={styles.documentMeta}>
                              <span className={styles.statusBadge}>
                                {document.status || "Unknown"}
                              </span>
                            </div>
                          </div>
                        </div>

                        <button
                          className={styles.deleteButton}
                          onClick={() =>
                            handleDeleteDocument(document.id)
                          }
                        >
                          Delete
                        </button>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          )}

          {/* CHAT HISTORY VIEW */}

          {activeView === "history" && (
            <div
              style={{
                width: "100%",
                maxWidth: "850px",
                margin: "0 auto",
              }}
            >
              <h2
                style={{
                  color: "#172033",
                  marginBottom: "8px",
                }}
              >
                Chat History
              </h2>

              <p
                style={{
                  color: "#64748b",
                  marginBottom: "25px",
                }}
              >
                Open one of your previous conversations.
              </p>

              {isLoading ? (
                <p>Loading chat history...</p>
              ) : conversations.length === 0 ? (
                <div className={styles.emptyState}>
                  <h3>No chat history yet</h3>
                  <p>
                    Your saved conversations will appear here.
                  </p>
                </div>
              ) : (
                conversations.map((conversation) => {
                  const id =
                    conversation.id ||
                    conversation.conversation_id;

                  return (
                    <div
                      key={id}
                      className={styles.documentCard}
                      style={{ marginBottom: "12px" }}
                    >
                      <button
                        onClick={() => handleOpenConversation(id)}
                        style={{
                          flex: 1,
                          textAlign: "left",
                          border: "none",
                          background: "transparent",
                          cursor: "pointer",
                        }}
                      >
                        <strong style={{ color: "#172033" }}>
                          {conversation.title ||
                            conversation.name ||
                            `Conversation ${id}`}
                        </strong>

                        <p
                          style={{
                            color: "#64748b",
                            fontSize: "12px",
                            marginTop: "5px",
                          }}
                        >
                          Open conversation
                        </p>
                      </button>

                      <button
                        className={styles.deleteButton}
                        onClick={() =>
                          handleDeleteConversation(id)
                        }
                      >
                        Delete
                      </button>
                    </div>
                  );
                })
              )}
            </div>
          )}

          {/* LOADING, NOTICE AND ERROR MESSAGES */}

          {isLoading && activeView === "chat" && (
            <p role="status">
              Assistant is thinking...
            </p>
          )}

          {notice && (
            <p
              role="status"
              style={{
                color: "#2563eb",
                padding: "12px",
                textAlign: "center",
              }}
            >
              {notice}
            </p>
          )}

          {error && (
            <p
              role="alert"
              style={{
                color: "#dc2626",
                padding: "12px",
              }}
            >
              {error}
            </p>
          )}
        </div>

        {/* CHAT COMPOSER */}

        {activeView === "chat" && (
          <div className={styles.composerWrapper}>
            <form
              className={styles.composer}
              onSubmit={handleSubmit}
            >
              <textarea
                value={question}
                onChange={(event) => {
                  setQuestion(event.target.value);
                  setError("");
                }}
                onKeyDown={handleQuestionKeyDown}
                placeholder="Ask a question about your company documents..."
                rows={2}
                disabled={isLoading}
              />

              <div className={styles.composerFooter}>
                <span>
                  Answers are intended to use uploaded documents.
                </span>

                <button
                  type="submit"
                  disabled={isLoading}
                  className={styles.sendButton}
                >
                  {isLoading ? "Sending..." : "Send"}{" "}
                  <span>↑</span>
                </button>
              </div>
            </form>

            <p className={styles.disclaimer}>
              Company Knowledge Assistant can make mistakes.
              Verify important information against the original
              documents.
            </p>
          </div>
        )}
      </section>
    </main>
  );
}
