import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "TuniHeritage AI — Smart Heritage & Sustainable Tourism",
  description:
    "AI-powered companion for discovering Tunisia's cultural heritage sustainably. Personalized itineraries, heritage stories, and eco-friendly travel.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <head>
        <link
          rel="stylesheet"
          href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
          integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY="
          crossOrigin=""
        />
      </head>
      <body className="min-h-screen bg-heritage-50 antialiased">
        <nav className="sticky top-0 z-50 border-b border-heritage-200 bg-white/80 backdrop-blur-md">
          <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3">
            <a href="/" className="flex items-center gap-2">
              <span className="text-2xl">🏛️</span>
              <span className="text-lg font-bold text-heritage-800">
                TuniHeritage<span className="text-heritage-500"> AI</span>
              </span>
            </a>
            <div className="flex items-center gap-4">
              <a
                href="/map"
                className="text-sm font-medium text-heritage-700 hover:text-heritage-500 transition-colors"
              >
                Explore Map
              </a>
              <a
                href="/itinerary"
                className="rounded-full bg-heritage-500 px-4 py-2 text-sm font-medium text-white hover:bg-heritage-600 transition-colors"
              >
                Plan Trip
              </a>
            </div>
          </div>
        </nav>
        <main>{children}</main>
      </body>
    </html>
  );
}
