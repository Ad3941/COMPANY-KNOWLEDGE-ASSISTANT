
import "./globals.css";

export const metadata = {
  title: "Company Knowledge Assistant",
  description:
    "An AI-powered assistant that answers questions using your company's uploaded documents.",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
