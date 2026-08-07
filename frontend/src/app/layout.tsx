import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import { BackgroundFX } from "@/components/BackgroundFX";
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
  title: "Axiscam — Agente CAD/CAM",
  description: "Del plano al codigo G, automatizado con SolidWorks + Mastercam y revision humana.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="es"
      className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col">
        <BackgroundFX />
        {children}
      </body>
    </html>
  );
}
