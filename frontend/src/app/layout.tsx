import type { Metadata } from "next";
import "../styles/globals.css";
import { WorkspaceProvider } from "@/stores/repository-store";

export const metadata: Metadata = {
  title: "CODEMIND — Your codebase, understood",
  description:
    "Repository intelligence for engineering teams. Explore code, understand architecture, and find issues with evidence."
};

export default function RootLayout({
  children
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body><WorkspaceProvider>{children}</WorkspaceProvider></body>
    </html>
  );
}
