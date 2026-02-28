"use client";

interface SustainabilityBadgeProps {
  score: number; // 0-100
  co2Kg: number;
  distanceKm: number;
  transport: string;
}

export default function SustainabilityBadge({
  score,
  co2Kg,
  distanceKm,
  transport,
}: SustainabilityBadgeProps) {
  const getColor = (s: number) => {
    if (s >= 80) return "text-green-600 bg-green-50 border-green-200";
    if (s >= 50) return "text-yellow-600 bg-yellow-50 border-yellow-200";
    return "text-red-600 bg-red-50 border-red-200";
  };

  const getLabel = (s: number) => {
    if (s >= 80) return "🌿 Excellent";
    if (s >= 50) return "🌱 Good";
    return "⚠️ Consider greener options";
  };

  const transportEmojis: Record<string, string> = {
    walking: "🚶",
    public_transport: "🚌",
    car: "🚗",
    bicycle: "🚲",
  };

  return (
    <div className={`rounded-xl border p-4 ${getColor(score)}`}>
      <div className="flex items-center justify-between">
        <div>
          <div className="text-sm font-semibold">Sustainability Score</div>
          <div className="mt-1 text-2xl font-bold">{score}/100</div>
          <div className="mt-1 text-xs">{getLabel(score)}</div>
        </div>
        <div className="text-right text-xs space-y-1">
          <div>
            {transportEmojis[transport] || "🚗"} {transport.replace("_", " ")}
          </div>
          <div>📏 {distanceKm.toFixed(1)} km</div>
          <div>💨 {co2Kg.toFixed(2)} kg CO₂</div>
        </div>
      </div>
      {/* Score bar */}
      <div className="mt-3 h-2 w-full overflow-hidden rounded-full bg-gray-200">
        <div
          className="h-full rounded-full transition-all duration-500"
          style={{
            width: `${score}%`,
            background:
              score >= 80
                ? "#22c55e"
                : score >= 50
                  ? "#eab308"
                  : "#ef4444",
          }}
        />
      </div>
    </div>
  );
}
