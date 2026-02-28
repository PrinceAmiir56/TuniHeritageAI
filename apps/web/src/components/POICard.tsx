"use client";
import type { POI } from "@/lib/types";

interface POICardProps {
  poi: POI;
  language?: "en" | "fr" | "ar";
  onViewStory?: (poi: POI) => void;
  compact?: boolean;
}

export default function POICard({
  poi,
  language = "en",
  onViewStory,
  compact = false,
}: POICardProps) {
  const name =
    (language === "fr" && poi.name_fr) ||
    (language === "ar" && poi.name_ar) ||
    poi.name_en;

  const desc =
    (language === "fr" && poi.description_fr) ||
    (language === "ar" && poi.description_ar) ||
    poi.description_en;

  return (
    <div
      className={`rounded-xl border border-heritage-200 bg-white shadow-sm transition-shadow hover:shadow-md ${compact ? "p-3" : "p-4"}`}
    >
      {poi.image_url && !compact && (
        <div className="mb-3 h-36 overflow-hidden rounded-lg">
          <img
            src={poi.image_url}
            alt={name}
            className="h-full w-full object-cover"
          />
        </div>
      )}
      <div className="flex items-start justify-between gap-2">
        <div>
          <h3
            className={`font-bold text-heritage-800 ${compact ? "text-sm" : "text-base"}`}
          >
            {name}
          </h3>
          {poi.category_name && (
            <span className="mt-1 inline-block rounded-full bg-heritage-100 px-2 py-0.5 text-xs text-heritage-600">
              {poi.category_name}
            </span>
          )}
        </div>
        {poi.distance_km !== undefined && poi.distance_km !== null && (
          <span className="whitespace-nowrap text-xs text-heritage-500">
            📍 {poi.distance_km.toFixed(1)} km
          </span>
        )}
      </div>
      {desc && !compact && (
        <p className="mt-2 line-clamp-2 text-sm text-heritage-600">{desc}</p>
      )}
      {onViewStory && (
        <button
          onClick={() => onViewStory(poi)}
          className="mt-3 w-full rounded-lg bg-heritage-500 px-3 py-2 text-sm font-medium text-white hover:bg-heritage-600 transition-colors"
        >
          🤖 AI Story
        </button>
      )}
    </div>
  );
}
