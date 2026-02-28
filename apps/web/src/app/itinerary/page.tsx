"use client";
import dynamic from "next/dynamic";
import { useState } from "react";
import { generateItinerary } from "@/lib/api";
import SustainabilityBadge from "@/components/SustainabilityBadge";
import POICard from "@/components/POICard";
import type { Itinerary, ItineraryRequest } from "@/lib/types";
import { CATEGORY_OPTIONS } from "@/lib/types";

const MapView = dynamic(() => import("@/components/MapView"), { ssr: false });

const TUNISIA_CENTER = { lat: 36.8065, lon: 10.1815 }; // Tunis

export default function ItineraryPage() {
  const [interests, setInterests] = useState<string[]>(["roman_ruins", "museum"]);
  const [duration, setDuration] = useState(4);
  const [transport, setTransport] = useState<"walking" | "public_transport" | "car">("walking");
  const [language, setLanguage] = useState<"en" | "fr" | "ar">("en");
  const [maxPois, setMaxPois] = useState(5);
  const [itinerary, setItinerary] = useState<Itinerary | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleGenerate = async () => {
    setLoading(true);
    setError("");
    setItinerary(null);
    try {
      const req: ItineraryRequest = {
        latitude: TUNISIA_CENTER.lat,
        longitude: TUNISIA_CENTER.lon,
        interests,
        duration_hours: duration,
        transport,
        language,
        max_pois: maxPois,
      };
      const result = await generateItinerary(req);
      setItinerary(result);
    } catch (e: any) {
      setError(e.message || "Failed to generate itinerary");
    } finally {
      setLoading(false);
    }
  };

  const toggleInterest = (slug: string) => {
    setInterests((prev) =>
      prev.includes(slug) ? prev.filter((i) => i !== slug) : [...prev, slug]
    );
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-6">
      <h1 className="text-2xl font-bold text-heritage-800">
        🗺️ Plan Your Heritage Trip
      </h1>
      <p className="mt-1 text-sm text-heritage-500">
        Tell us your preferences and AI will craft the perfect sustainable
        itinerary.
      </p>

      <div className="mt-6 grid gap-6 lg:grid-cols-3">
        {/* Preferences panel */}
        <div className="space-y-5 rounded-xl border border-heritage-200 bg-white p-5">
          {/* Interests */}
          <div>
            <label className="text-sm font-semibold text-heritage-700">
              Interests
            </label>
            <div className="mt-2 flex flex-wrap gap-2">
              {CATEGORY_OPTIONS.map((c) => (
                <button
                  key={c.value}
                  onClick={() => toggleInterest(c.value)}
                  className={`rounded-full px-3 py-1.5 text-xs font-medium transition-colors ${
                    interests.includes(c.value)
                      ? "bg-heritage-500 text-white"
                      : "bg-heritage-100 text-heritage-600 hover:bg-heritage-200"
                  }`}
                >
                  {c.icon} {c.label}
                </button>
              ))}
            </div>
          </div>

          {/* Duration */}
          <div>
            <label className="text-sm font-semibold text-heritage-700">
              Duration: {duration}h
            </label>
            <input
              type="range"
              min={1}
              max={10}
              step={0.5}
              value={duration}
              onChange={(e) => setDuration(Number(e.target.value))}
              className="mt-2 w-full accent-heritage-500"
            />
          </div>

          {/* Transport */}
          <div>
            <label className="text-sm font-semibold text-heritage-700">
              Transport
            </label>
            <div className="mt-2 flex gap-2">
              {[
                { v: "walking" as const, l: "🚶 Walk", },
                { v: "public_transport" as const, l: "🚌 Bus" },
                { v: "car" as const, l: "🚗 Car" },
              ].map((t) => (
                <button
                  key={t.v}
                  onClick={() => setTransport(t.v)}
                  className={`flex-1 rounded-lg px-3 py-2 text-xs font-medium transition-colors ${
                    transport === t.v
                      ? "bg-heritage-500 text-white"
                      : "bg-heritage-100 text-heritage-600"
                  }`}
                >
                  {t.l}
                </button>
              ))}
            </div>
          </div>

          {/* Max POIs */}
          <div>
            <label className="text-sm font-semibold text-heritage-700">
              Max stops: {maxPois}
            </label>
            <input
              type="range"
              min={2}
              max={8}
              value={maxPois}
              onChange={(e) => setMaxPois(Number(e.target.value))}
              className="mt-2 w-full accent-heritage-500"
            />
          </div>

          {/* Language */}
          <div>
            <label className="text-sm font-semibold text-heritage-700">
              Language
            </label>
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value as any)}
              className="mt-2 w-full rounded-lg border border-heritage-200 px-3 py-2 text-sm"
            >
              <option value="en">🇬🇧 English</option>
              <option value="fr">🇫🇷 Français</option>
              <option value="ar">🇹🇳 العربية</option>
            </select>
          </div>

          {/* Generate button */}
          <button
            onClick={handleGenerate}
            disabled={loading || interests.length === 0}
            className="w-full rounded-xl bg-heritage-500 py-3 text-sm font-bold text-white shadow-lg hover:bg-heritage-600 disabled:opacity-50 transition-all"
          >
            {loading ? "⏳ Generating..." : "✨ Generate Itinerary"}
          </button>
          {error && (
            <p className="text-xs text-red-500">{error}</p>
          )}
        </div>

        {/* Result */}
        <div className="lg:col-span-2 space-y-4">
          {itinerary ? (
            <>
              <h2 className="text-xl font-bold text-heritage-800">
                {itinerary.title}
              </h2>

              {/* Map with route */}
              <MapView
                pois={itinerary.stops.map((s) => s.poi)}
                routeCoords={itinerary.stops.map((s) => [
                  s.poi.latitude,
                  s.poi.longitude,
                ])}
              />

              {/* Sustainability */}
              <SustainabilityBadge
                score={itinerary.sustainability_score}
                co2Kg={itinerary.co2_estimate_kg}
                distanceKm={itinerary.total_distance_km}
                transport={transport}
              />

              {/* Tips */}
              {itinerary.sustainability_tips.length > 0 && (
                <div className="rounded-xl border border-green-200 bg-green-50 p-4">
                  <div className="text-sm font-semibold text-green-700">
                    🌿 Sustainability Tips
                  </div>
                  <ul className="mt-2 list-disc pl-5 space-y-1">
                    {itinerary.sustainability_tips.map((tip, i) => (
                      <li key={i} className="text-sm text-green-600">
                        {tip}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Stops */}
              <div className="space-y-3">
                <h3 className="font-semibold text-heritage-700">
                  📍 Stops ({itinerary.stops.length})
                </h3>
                {itinerary.stops.map((stop) => (
                  <div
                    key={stop.order}
                    className="flex items-start gap-3 rounded-xl border border-heritage-200 bg-white p-4"
                  >
                    <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-heritage-500 text-sm font-bold text-white">
                      {stop.order}
                    </div>
                    <div className="flex-1">
                      <div className="font-semibold text-heritage-800">
                        {stop.poi.name_en}
                      </div>
                      <div className="mt-1 flex flex-wrap gap-3 text-xs text-heritage-500">
                        <span>
                          🚶 {stop.travel_distance_km.toFixed(1)} km
                        </span>
                        <span>
                          ⏱ {stop.travel_duration_min.toFixed(0)} min travel
                        </span>
                        <span>
                          🏛️ {stop.visit_duration_min} min visit
                        </span>
                        <span>💨 {stop.co2_kg.toFixed(3)} kg CO₂</span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              {/* Summary */}
              <div className="rounded-xl bg-heritage-800 p-4 text-white">
                <div className="grid grid-cols-3 gap-4 text-center text-sm">
                  <div>
                    <div className="text-lg font-bold">
                      {itinerary.total_distance_km.toFixed(1)} km
                    </div>
                    <div className="text-heritage-200">Total Distance</div>
                  </div>
                  <div>
                    <div className="text-lg font-bold">
                      {Math.floor(itinerary.total_duration_min / 60)}h{" "}
                      {itinerary.total_duration_min % 60}m
                    </div>
                    <div className="text-heritage-200">Total Duration</div>
                  </div>
                  <div>
                    <div className="text-lg font-bold">
                      {itinerary.co2_estimate_kg.toFixed(2)} kg
                    </div>
                    <div className="text-heritage-200">CO₂ Emissions</div>
                  </div>
                </div>
              </div>
            </>
          ) : (
            <div className="flex h-[400px] items-center justify-center rounded-xl border-2 border-dashed border-heritage-200 text-heritage-400">
              <div className="text-center">
                <div className="text-4xl">🗺️</div>
                <p className="mt-2">
                  Configure your preferences and click Generate
                </p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
