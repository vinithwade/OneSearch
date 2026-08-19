import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Vision AI // Fashion Discovery Engine",
  description: "Multimodal Visual Fashion Search & D2C Retrieval",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="en"
      className={`${geistSans.variable} ${geistMono.variable} dark bg-[#09090b] antialiased overscroll-none`}
    >
      <body className="min-h-screen bg-[#09090b] text-neutral-100 flex flex-col font-sans overscroll-none">
        {children}
      </body>
    </html>
  );
}