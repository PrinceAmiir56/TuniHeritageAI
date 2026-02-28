"use client";
import { useEffect, useRef, useState } from "react";
import type { POI } from "@/lib/types";

interface MapViewProps {
  pois: POI[];
  center?: [number, number];
  zoom?: number;
  onPOIClick?: (poi: POI) => void;
  routeCoords?: [number, number][];
}

export default function MapView({
  pois,
  center = [34.0, 9.0], // Tunisia center
  zoom = 7,
  onPOIClick,
  routeCoords,
}: MapViewProps) {
  const mapRef = useRef<any>(null);
  const mapContainerRef = useRef<HTMLDivElement>(null);
  const [L, setL] = useState<any>(null);

  useEffect(() => {
    // Dynamic import Leaflet (SSR-safe)
    import("leaflet").then((leaflet) => {
      setL(leaflet.default);
    });
  }, []);

  useEffect(() => {
    if (!L || !mapContainerRef.current) return;
    if (mapRef.current) return; // already initialized

    const map = L.map(mapContainerRef.current).setView(center, zoom);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution:
        '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
      maxZoom: 19,
    }).addTo(map);

    mapRef.current = map;

    return () => {
      map.remove();
      mapRef.current = null;
    };
  }, [L]);

  // Update markers when POIs change
  useEffect(() => {
    if (!L || !mapRef.current) return;
    const map = mapRef.current;

    // Clear existing markers (simple approach)
    map.eachLayer((layer: any) => {
      if (layer instanceof L.Marker) map.removeLayer(layer);
      if (layer instanceof L.Polyline && !(layer instanceof L.Polygon))
        map.removeLayer(layer);
    });

    // Category icon colors
    const categoryColors: Record<string, string> = {
      roman_ruins: "#d67d2e",
      mosque: "#22c55e",
      museum: "#0ea5e9",
      medina: "#a855f7",
      beach: "#06b6d4",
      fortress: "#ef4444",
      default: "#6b7280",
    };

    pois.forEach((poi) => {
      const color =
        categoryColors[poi.category_slug || "default"] ||
        categoryColors.default;

      const icon = L.divIcon({
        className: "custom-marker",
        html: `<div style="
          width:28px;height:28px;border-radius:50%;
          background:${color};border:3px solid white;
          box-shadow:0 2px 8px rgba(0,0,0,0.3);
          display:flex;align-items:center;justify-content:center;
          font-size:12px;color:white;font-weight:bold;cursor:pointer;
        ">${poi.category_slug?.[0]?.toUpperCase() || "P"}</div>`,
        iconSize: [28, 28],
        iconAnchor: [14, 14],
      });

      const marker = L.marker([poi.latitude, poi.longitude], { icon }).addTo(
        map
      );

      const popupContent = document.createElement("div");
      popupContent.style.minWidth = "200px";
      popupContent.innerHTML = `
        <div>
          <strong style="font-size:14px">${poi.name_en}</strong>
          ${poi.category_name ? `<br/><span style="color:#888;font-size:12px">${poi.category_name}</span>` : ""}
          ${poi.distance_km ? `<br/><span style="font-size:12px">📍 ${poi.distance_km.toFixed(1)} km</span>` : ""}
          ${poi.visit_duration_min ? `<br/><span style="font-size:12px">⏱️ ${poi.visit_duration_min} min</span>` : ""}
        </div>
      `;

      if (onPOIClick) {
        const btn = document.createElement("button");
        btn.textContent = "🤖 AI Story";
        btn.style.cssText = "margin-top:8px;width:100%;padding:6px 12px;background:#b45309;color:white;border:none;border-radius:6px;cursor:pointer;font-size:13px;font-weight:600;";
        btn.onmouseenter = () => { btn.style.background = "#92400e"; };
        btn.onmouseleave = () => { btn.style.background = "#b45309"; };
        btn.onclick = (e) => {
          e.stopPropagation();
          onPOIClick(poi);
        };
        popupContent.appendChild(btn);
      }

      marker.bindPopup(popupContent, { maxWidth: 250 });
    });

    // Draw route line if provided
    if (routeCoords && routeCoords.length > 1) {
      L.polyline(routeCoords, {
        color: "#d67d2e",
        weight: 4,
        opacity: 0.8,
        dashArray: "10 6",
      }).addTo(map);
    }

    // Fit bounds if we have POIs
    if (pois.length > 0) {
      const bounds = L.latLngBounds(
        pois.map((p) => [p.latitude, p.longitude])
      );
      map.fitBounds(bounds, { padding: [40, 40], maxZoom: 14 });
    }
  }, [L, pois, routeCoords]);

  return (
    <div
      ref={mapContainerRef}
      className="h-[500px] w-full rounded-xl border border-heritage-200 shadow-sm"
    />
  );
}
