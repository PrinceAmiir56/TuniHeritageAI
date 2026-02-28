"""Itinerary planner: nearest-neighbor heuristic with time/distance constraints."""
from services.sustainability import haversine_km, estimate_co2, estimate_travel_time_min, sustainability_score


def plan_itinerary(
    pois: list[dict],
    start_lat: float,
    start_lon: float,
    duration_hours: float,
    transport: str,
    max_pois: int = 5,
) -> dict:
    """
    Greedy nearest-neighbor itinerary within a time budget.

    Each poi dict must have: id, latitude, longitude, visit_duration_min, name_en, ...
    Returns: ordered list of stops with distances and times.
    """
    remaining = list(pois)
    stops = []
    current_lat, current_lon = start_lat, start_lon
    total_time_min = 0
    total_distance_km = 0
    budget_min = duration_hours * 60

    for order in range(1, max_pois + 1):
        if not remaining:
            break

        # Find nearest unvisited POI
        best = None
        best_dist = float("inf")
        for p in remaining:
            d = haversine_km(current_lat, current_lon, p["latitude"], p["longitude"])
            if d < best_dist:
                best_dist = d
                best = p

        if best is None:
            break

        travel_time = estimate_travel_time_min(best_dist, transport)
        visit_time = best.get("visit_duration_min", 60)

        # Check time budget
        if total_time_min + travel_time + visit_time > budget_min and order > 1:
            break

        co2 = estimate_co2(best_dist, transport)
        total_distance_km += best_dist
        total_time_min += travel_time + visit_time

        stops.append({
            "order": order,
            "poi": best,
            "travel_distance_km": round(best_dist, 2),
            "travel_duration_min": travel_time,
            "visit_duration_min": visit_time,
            "co2_kg": co2,
        })

        current_lat, current_lon = best["latitude"], best["longitude"]
        remaining.remove(best)

    total_co2 = sum(s["co2_kg"] for s in stops)
    score = sustainability_score(total_co2, total_distance_km, transport)

    return {
        "stops": stops,
        "total_distance_km": round(total_distance_km, 2),
        "total_duration_min": round(total_time_min),
        "co2_estimate_kg": round(total_co2, 4),
        "sustainability_score": score,
    }
