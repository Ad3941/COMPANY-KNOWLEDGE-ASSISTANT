
import styles from "./ChatHeader.module.css";

export default function ChatHeader({ title = "New Chat" }) {
    return (
        <header className={styles.header}>
            <div className={styles.headerInfo}>
                <div className={styles.titleRow}>
                    <h1>{title}</h1>
                    <span className={styles.aiBadge}>AI Assistant</span>
                </div>

                <p>Ask questions about your company documents</p>
            </div>

            <div className={styles.status}>
                <span className={styles.statusDot}></span>
                <span>Workspace Active</span>
            </div>
        </header>
    );
}
