import React from "react";
import type { Metadata, Viewport } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Ancestral Land Discovery & Mapping — Karnataka Revenue & GIS",
  description: "Cross-correlate Bhoomi RTC Pahani, Mutation Registers, Kaveri 2.0 registered deeds, Nadakacheri Vamsha Vruksha, and Dishank GIS cadastral maps across Karnataka.",
  keywords: ["Karnataka Land Records", "Bhoomi RTC", "Pahani", "Kaveri 2.0", "Dishank GIS", "Ancestral Property", "Title Chain", "Nadakacheri"],
  authors: [{ name: "Karnataka Revenue Discovery Project" }],
};

export const viewport: Viewport = {
  themeColor: "#06090e",
  width: "device-width",
  initialScale: 1,
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className="bg-[#06090e] text-slate-100 min-h-screen antialiased selection:bg-blue-500/20 selection:text-blue-200">
        {children}
      </body>
    </html>
  );
}
