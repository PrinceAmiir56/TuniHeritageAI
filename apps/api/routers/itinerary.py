"""Itinerary generation endpoint."""
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from schemas import ItineraryRequest, ItineraryOut, ItineraryStop, POIOut
from services.itinerary_planner import plan_itinerary
from services.rag import generate_sustainability_tips, generate_itinerary_title
from services.sustainability import haversine_km

router = APIRouter(prefix="/itinerary", tags=["Itinerary"])


@router.post("/generate", response_model=ItineraryOut)
async def generate_itinerary(req: ItineraryRequest, db: AsyncSession = Depends(get_db)):
    """Generate an optimized itinerary from user preferences."""
    # 1. Fetch candidate POIs (nearby + matching categories)
    category_slugs = req.interests
    params = {"limit": req.max_pois * 5}

    cat_filter = ""
    if category_slugs:
        cat_filter = "AND c.slug = ANY(:cats)"
        params["cats"] = category_slugs

    sql = text(f"""
        SELECT p.id, p.name_en, p.name_fr, p.name_ar,
               p.description_en, p.description_fr, p.description_ar,
               p.latitude, p.longitude,
               p.region, p.image_url, p.visit_duration_min, p.popularity_score,
               c.slug AS category_slug, c.name_en AS category_name, c.icon AS category_icon
        FROM pois p
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE 1=1
        {cat_filter}
        ORDER BY p.popularity_score DESC
        LIMIT :limit
    """)

    result = await db.execute(sql, params)
    candidates = [dict(r) for r in result.mappings().all()]

    # Compute distance and filter by 50km radius
    for c in candidates:
        c["distance_km"] = round(haversine_km(req.latitude, req.longitude, c["latitude"], c["longitude"]), 2)
    candidates = [c for c in candidates if c["distance_km"] <= 50]
    candidates.sort(key=lambda c: (-c.get("popularity_score", 0), c["distance_km"]))

    if not candidates:
        # Fallback: get any POIs regardless of category, sorted by distance
        sql_fallback = text("""
            SELECT p.id, p.name_en, p.name_fr, p.name_ar,
                   p.description_en, p.description_fr, p.description_ar,
                   p.latitude, p.longitude,
                   p.region, p.image_url, p.visit_duration_min, p.popularity_score,
                   c.slug AS category_slug, c.name_en AS category_name, c.icon AS category_icon
            FROM pois p
            LEFT JOIN categories c ON p.category_id = c.id
            LIMIT :limit
        """)
        result = await db.execute(sql_fallback, {"limit": req.max_pois * 3})
        candidates = [dict(r) for r in result.mappings().all()]
        for c in candidates:
            c["distance_km"] = round(haversine_km(req.latitude, req.longitude, c["latitude"], c["longitude"]), 2)
        candidates.sort(key=lambda c: c["distance_km"])

    # 2. Plan itinerary with nearest-neighbor
    plan = plan_itinerary(
        pois=candidates,
        start_lat=req.latitude,
        start_lon=req.longitude,
        duration_hours=req.duration_hours,
        transport=req.transport,
        max_pois=req.max_pois,
    )

    # 3. Build response
    lang_key = f"name_{req.language}"
    poi_names = [s["poi"].get(lang_key) or s["poi"]["name_en"] for s in plan["stops"]]

    title = generate_itinerary_title(poi_names, req.interests, req.language)

    tips = generate_sustainability_tips(
        transport=req.transport,
        distance_km=plan["total_distance_km"],
        co2_kg=plan["co2_estimate_kg"],
        num_stops=len(plan["stops"]),
        language=req.language,
    )

    stops = []
    for s in plan["stops"]:
        p = s["poi"]
        stops.append(ItineraryStop(
            order=s["order"],
            poi=POIOut(
                id=p["id"],
                name_en=p["name_en"],
                name_fr=p.get("name_fr"),
                name_ar=p.get("name_ar"),
                latitude=p["latitude"],
                longitude=p["longitude"],
                region=p.get("region"),
                category_slug=p.get("category_slug"),
                category_name=p.get("category_name"),
                category_icon=p.get("category_icon"),
                image_url=p.get("image_url"),
                visit_duration_min=p.get("visit_duration_min", 60),
                distance_km=p.get("distance_km"),
            ),
            travel_distance_km=s["travel_distance_km"],
            travel_duration_min=s["travel_duration_min"],
            visit_duration_min=s["visit_duration_min"],
            co2_kg=s["co2_kg"],
        ))

    # 4. Save to DB
    save_sql = text("""
        INSERT INTO itineraries (title, preferences, poi_ids, total_distance_km, total_duration_min, co2_estimate_kg, sustainability_score)
        VALUES (:title, :prefs, :poi_ids, :dist, :dur, :co2, :score)
        RETURNING id
    """)
    import json
    save_result = await db.execute(save_sql, {
        "title": title,
        "prefs": json.dumps({"interests": req.interests, "transport": req.transport, "language": req.language}),
        "poi_ids": [s.poi.id for s in stops],
        "dist": plan["total_distance_km"],
        "dur": plan["total_duration_min"],
        "co2": plan["co2_estimate_kg"],
        "score": plan["sustainability_score"],
    })
    await db.commit()
    itinerary_id = save_result.scalar()

    return ItineraryOut(
        id=itinerary_id,
        title=title,
        stops=stops,
        total_distance_km=plan["total_distance_km"],
        total_duration_min=plan["total_duration_min"],
        co2_estimate_kg=plan["co2_estimate_kg"],
        sustainability_score=plan["sustainability_score"],
        sustainability_tips=tips,
    )
