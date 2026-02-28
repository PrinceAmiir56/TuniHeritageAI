/* ── API client for the Heritage Tourism backend ── */

import type {
  POI,
  Itinerary,
  ItineraryRequest,
  Story,
  SearchResult,
} from "./types";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function fetchJSON<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(`API error ${res.status}: ${body}`);
  }
  return res.json();
}

/* ── POIs ── */
export async function getNearbyPOIs(
  lat: number,
  lon: number,
  radiusKm = 20,
  category?: string,
  limit = 30
): Promise<POI[]> {
  return fetchJSON(`${API}/pois/nearby`, {
    method: "POST",
    body: JSON.stringify({
      latitude: lat,
      longitude: lon,
      radius_km: radiusKm,
      category,
      limit,
    }),
  });
}

export async function getPOI(id: number): Promise<POI> {
  return fetchJSON(`${API}/pois/${id}`);
}

export async function listPOIs(
  region?: string,
  category?: string,
  limit = 50
): Promise<POI[]> {
  const params = new URLSearchParams();
  if (region) params.set("region", region);
  if (category) params.set("category", category);
  params.set("limit", String(limit));
  return fetchJSON(`${API}/pois/?${params}`);
}

/* ── Itinerary ── */
export async function generateItinerary(
  req: ItineraryRequest
): Promise<Itinerary> {
  return fetchJSON(`${API}/itinerary/generate`, {
    method: "POST",
    body: JSON.stringify(req),
  });
}

/* ── Story ── */
export async function getStory(
  poiId: number,
  language = "en",
  style = "medium"
): Promise<Story> {
  return fetchJSON(`${API}/story`, {
    method: "POST",
    body: JSON.stringify({ poi_id: poiId, language, style }),
  });
}

/* ── Search ── */
export async function semanticSearch(
  query: string,
  language = "en",
  limit = 5
): Promise<SearchResult[]> {
  return fetchJSON(`${API}/search`, {
    method: "POST",
    body: JSON.stringify({ query, language, limit }),
  });
}

/* ── Feedback ── */
export async function submitFeedback(data: {
  poi_id?: number;
  itinerary_id?: number;
  rating: number;
  comment?: string;
}) {
  return fetchJSON(`${API}/feedback/`, {
    method: "POST",
    body: JSON.stringify(data),
  });
}
