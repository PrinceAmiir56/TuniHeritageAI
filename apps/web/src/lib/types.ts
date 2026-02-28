/* ── Types shared between frontend and API ── */

export interface POI {
  id: number;
  name_en: string;
  name_fr?: string;
  name_ar?: string;
  description_en?: string;
  description_fr?: string;
  description_ar?: string;
  latitude: number;
  longitude: number;
  region?: string;
  category_slug?: string;
  category_name?: string;
  category_icon?: string;
  image_url?: string;
  visit_duration_min: number;
  distance_km?: number;
}

export interface ItineraryRequest {
  latitude: number;
  longitude: number;
  interests: string[];
  duration_hours: number;
  transport: "walking" | "public_transport" | "car";
  language: "en" | "fr" | "ar";
  max_pois: number;
}

export interface ItineraryStop {
  order: number;
  poi: POI;
  travel_distance_km: number;
  travel_duration_min: number;
  visit_duration_min: number;
  co2_kg: number;
}

export interface Itinerary {
  id?: number;
  title: string;
  stops: ItineraryStop[];
  total_distance_km: number;
  total_duration_min: number;
  co2_estimate_kg: number;
  sustainability_score: number;
  sustainability_tips: string[];
}

export interface Story {
  poi_id: number;
  poi_name: string;
  story: string;
  sources: string[];
  language: string;
}

export interface SearchResult {
  poi_id?: number;
  poi_name?: string;
  snippet: string;
  score: number;
  source?: string;
}

export type Language = "en" | "fr" | "ar";
export type Transport = "walking" | "public_transport" | "car";

export const CATEGORY_OPTIONS = [
  { value: "roman_ruins", label: "Roman Ruins", icon: "🏛️" },
  { value: "mosque", label: "Mosque", icon: "🕌" },
  { value: "museum", label: "Museum", icon: "🏛️" },
  { value: "medina", label: "Medina", icon: "🏘️" },
  { value: "beach", label: "Beach", icon: "🏖️" },
  { value: "oasis", label: "Oasis", icon: "🌴" },
  { value: "fortress", label: "Fortress", icon: "🏰" },
  { value: "natural_site", label: "Natural Site", icon: "⛰️" },
  { value: "market", label: "Market / Souk", icon: "🛍️" },
];
