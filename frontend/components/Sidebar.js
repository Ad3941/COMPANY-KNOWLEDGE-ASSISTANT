
"use client";

import styles from "./Sidebar.module.css";

export default function Sidebar({
    onNewChat,
    onShowDocuments,
    onShowHistory,
    activeView = "chat",
}) {
    return (
        <aside className={styles.sidebar}>
            <div className={styles.brand}>
                <div className={styles.brandIcon}>C</div>
                <div>
                    <h2>Company Knowledge</h2>
                    <span>AI Assistant</span>
                </div>
            </div>

            <button
                className={styles.newChatButton}
                onClick={onNewChat}
            >
                <span>+</span> New Chat
            </button>

            <div className={styles.sidebarSection}>
                <p className={styles.sectionLabel}>WORKSPACE</p>

                <button
                    className={`${styles.sidebarItem} ${activeView === "documents" ? styles.active : ""
                        }`}
                    onClick={onShowDocuments}
                >
                    <span>▤</span> Documents
                </button>

                <button
                    className={`${styles.sidebarItem} ${activeView === "history" ? styles.active : ""
                        }`}
                    onClick={onShowHistory}
                >
                    <span>◷</span> Chat History
                </button>
            </div>

            <div className={styles.sidebarBottom}>
                <div className={styles.profile}>
                    <div className={styles.avatar}>U</div>
                    <div>
                        <strong>Workspace User</strong>
                        <span>Knowledge Assistant</span>
                    </div>
                </div>
            </div>
        </aside>
    );
}
