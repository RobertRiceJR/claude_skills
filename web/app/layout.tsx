import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Vault Agent",
  description: "Obsidian vault search powered by Lucene/Whoosh + Claude RAG",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
