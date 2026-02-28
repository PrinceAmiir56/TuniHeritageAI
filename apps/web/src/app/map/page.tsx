"use client";
import dynamic from "next/dynamic";
import { useEffect, useState } from "react";
import { listPOIs, getStory } from "@/lib/api";
import POICard from "@/components/POICard";
import StoryModal from "@/components/StoryModal";
import type { POI, Story } from "@/lib/types";
import { CATEGORY_OPTIONS } from "@/lib/types";

// Leaflet must be loaded client-side only
const MapView = dynamic(() => import("@/components/MapView"), { ssr: false });

export default function MapPage() {
  const [pois, setPois] = useState<POI[]>([]);
  const [selectedPOI, setSelectedPOI] = useState<POI | null>(null);
  const [story, setStory] = useState<Story | null>(null);
  const [storyLoading, setStoryLoading] = useState(false);
  const [category, setCategory] = useState<string>("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    listPOIs(undefined, category || undefined, 100)
      .then(setPois)
      .catch(() => setPois([]))
      .finally(() => setLoading(false));
  }, [category]);

  const handleStoryRequest = async (poi: POI) => {
    setSelectedPOI(poi);
    setStoryLoading(true);
    setStory(null);
    try {
      const s = await getStory(poi.id, "en", "medium");
      setStory(s);
    } catch {
      setStory({
        poi_id: poi.id,
        poi_name: poi.name_en,
        story: "Story generation is currently unavailable. Please ensure the API is running and an OpenAI API key is configured.",
        sources: [],
        language: "en",
      });
    } finally {
      setStoryLoading(false);
    }
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-6">
      <div className="mb-6 flex items-center justify-between">
        <h1 className="text-2xl font-bold text-heritage-800">
          🗺️ Explore Heritage Sites
        </h1>
        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="rounded-lg border border-heritage-200 bg-white px-3 py-2 text-sm text-heritage-700"
        >
          <option value="">All categories</option>
          {CATEGORY_OPTIONS.map((c) => (
            <option key={c.value} value={c.value}>
              {c.icon} {c.label}
            </option>
          ))}
        </select>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        {/* Map */}
        <div className="lg:col-span-2">
          <MapView
            pois={pois}
            onPOIClick={handleStoryRequest}
          />
        </div>

        {/* Sidebar: POI list */}
        <div className="max-h-[520px] overflow-y-auto space-y-3 pr-1">
          <div className="text-sm text-heritage-500">
            {loading ? "Loading..." : `${pois.length} sites found`}
          </div>
          {pois.map((poi) => (
            <POICard
              key={poi.id}
              poi={poi}
              compact
              onViewStory={handleStoryRequest}
            />
          ))}
          {!loading && pois.length === 0 && (
            <div className="rounded-lg bg-heritage-100 p-4 text-center text-sm text-heritage-500">
              No heritage sites found. Run the seed script to populate data.
            </div>
          )}
        </div>
      </div>

      {/* Story modal */}
      <StoryModal
        story={story}
        loading={storyLoading}
        onClose={() => {
          setStory(null);
          setStoryLoading(false);
        }}
      />
    </div>
  );
}
