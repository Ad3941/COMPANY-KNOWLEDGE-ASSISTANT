
"use client";

import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import styles from "./ChatMessages.module.css";

function SourceItem({ source }) {
    const [isOpen, setIsOpen] = useState(false);

    return (
        <div className={styles.sourceItem}>
            <button
                type="button"
                className={styles.sourceButton}
                onClick={() => setIsOpen(!isOpen)}
                aria-expanded={isOpen}
            >
                <span className={styles.sourceName}>
                    <span>📄</span>
                    {source.document_name || "Document"}
                </span>

                {source.page_number != null && (
                    <span className={styles.sourcePage}>
                        Page {source.page_number}
                    </span>
                )}

                <span className={styles.sourceArrow}>
                    {isOpen ? "▲" : "▼"}
                </span>
            </button>

            {isOpen && (
                <div className={styles.sourceExcerpt}>
                    {source.excerpt || "No excerpt available."}
                </div>
            )}
        </div>
    );
}

export default function ChatMessages({ messages }) {
    return (
        <div className={styles.messages}>
            {messages.map((message) => {
                const isUser = message.role === "user";

                const sources = Array.isArray(message.sources)
                    ? message.sources
                    : [];

                // Remove duplicate source cards.
                const uniqueSources = sources.filter((source, index, array) =>
                    array.findIndex((item) =>
                        item.document_id === source.document_id &&
                        item.page_number === source.page_number
                    ) === index
                );

                return (
                    <div
                        key={message.id}
                        className={`${styles.message} ${isUser
                            ? styles.userMessage
                            : styles.assistantMessage
                            }`}
                    >
                        <div className={styles.messageAvatar}>
                            {isUser ? "U" : "AI"}
                        </div>

                        <div className={styles.messageContent}>
                            <strong>
                                {isUser ? "You" : "Assistant"}
                            </strong>

                            <div className={styles.messageText}>
                                <ReactMarkdown
                                    remarkPlugins={[remarkGfm]}
                                    components={{
                                        a: ({ children }) => (
                                            <span>{children}</span>
                                        ),
                                    }}
                                >
                                    {message.content || ""}
                                </ReactMarkdown>
                            </div>

                            {!isUser && uniqueSources.length > 0 && (
                                <div className={styles.sources}>
                                    <strong className={styles.sourcesTitle}>
                                        Sources
                                    </strong>

                                    {uniqueSources.map((source, index) => (
                                        <SourceItem
                                            key={`${source.document_id}-${source.page_number}-${index}`}
                                            source={source}
                                        />
                                    ))}
                                </div>
                            )}
                        </div>
                    </div>
                );
            })}
        </div>
    );
}
