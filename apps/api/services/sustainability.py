"""Sustainability scoring & CO2 estimation.

CO2 factors source: UK DEFRA/BEIS 2024 Conversion Factors (public domain).
"""
import math

# kg CO2 per passenger-km
CO2_FACTORS = {
    "walking": 0.0,
    "bicycle": 0.0,
    "public_transport": 0.089,   # average bus
    "car": 0.171,                # average petrol car
    "taxi": 0.210,
}

# Average speed km/h for duration estimation
SPEED_KMH = {
    "walking": 4.5,
    "bicycle": 15.0,
    "public_transport": 25.0,
    "car": 40.0,
    "taxi": 35.0,
}


def estimate_co2(distance_km: float, transport: str) -> float:
    """Return estimated CO2 in kg."""
    factor = CO2_FACTORS.get(transport, CO2_FACTORS["car"])
    return round(distance_km * factor, 4)


def estimate_travel_time_min(distance_km: float, transport: str) -> float:
    """Return estimated travel time in minutes."""
    speed = SPEED_KMH.get(transport, SPEED_KMH["car"])
    return round((distance_km / speed) * 60, 1)


def sustainability_score(co2_kg: float, distance_km: float, transport: str) -> float:
    """
    Score 0-100 (higher = more sustainable).
    Formula:
      base = 100 - (co2_kg / max_co2_for_distance * 100)
      bonus if walking/cycling
    """
    if distance_km <= 0:
        return 100.0
    max_co2 = distance_km * CO2_FACTORS["car"]  # worst case = car
    if max_co2 == 0:
        return 100.0
    base = max(0, 100 - (co2_kg / max_co2 * 100))
    # Bonus for zero-emission transport
    if transport in ("walking", "bicycle"):
        base = min(100, base + 10)
    return round(base, 1)


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Haversine distance in km between two GPS points."""
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
