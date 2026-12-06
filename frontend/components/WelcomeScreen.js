
import styles from "./WelcomeScreen.module.css";

export default function WelcomeScreen() {
    return (
        <div className={styles.welcome}>
            <div className={styles.welcomeIcon}>
                <span>✦</span>
            </div>

            <span className={styles.welcomeLabel}>
                COMPANY KNOWLEDGE ASSISTANT
            </span>

            <h2>How can I help you today?</h2>

            <p className={styles.welcomeDescription}>
                Explore your company knowledge. Ask questions about uploaded
                documents and receive clear answers with relevant sources.
            </p>

            <div className={styles.suggestions}>
                <div className={styles.suggestionCard}>
                    <span className={styles.suggestionIcon}>⌕</span>
                    <strong>Find information</strong>
                    <p>
                        Quickly find important details in your company
                        documents.
                    </p>
                </div>

                <div className={styles.suggestionCard}>
                    <span className={styles.suggestionIcon}>▤</span>
                    <strong>Understand documents</strong>
                    <p>
                        Get simple explanations of company policies and
                        documents.
                    </p>
                </div>

                <div className={styles.suggestionCard}>
                    <span className={styles.suggestionIcon}>✧</span>
                    <strong>Get reliable answers</strong>
                    <p>
                        Explore answers supported by relevant document
                        references.
                    </p>
                </div>
            </div>
        </div>
    );
}
