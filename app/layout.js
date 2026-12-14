import "./globals.css";
import { Mukta } from "next/font/google";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";

const mukta = Mukta({
  subsets: ["latin", "devanagari"],
  weight: ["400", "600", "800"],
  variable: "--font-mukta",
});

export const metadata = {
  title: "RuralConnect",
  description: "Vaccine and medicine distribution using Priority Vehicle Routing",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en" className={mukta.variable}>
      <body className="flex min-h-screen flex-col">
        <Navbar />
        <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-8">{children}</main>
        <Footer />
      </body>
    </html>
  );
}