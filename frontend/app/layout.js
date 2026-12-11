import "./globals.css";
import Nav from "../components/Nav";

export const metadata = { title: "Quick-Commerce Price Compare & Marketplace" };

export default function RootLayout({ children }) {
  return (
    <html lang="en"><body className="bg-gray-50 min-h-screen">
      <Nav />
      <main className="max-w-6xl mx-auto p-4">{children}</main>
    </body></html>
  );
}
