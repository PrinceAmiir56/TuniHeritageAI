"""POI endpoints: nearby search, detail, list by region."""
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from schemas import POIOut, NearbyRequest
from services.sustainability import haversine_km

router = APIRouter(prefix="/pois", tags=["POIs"])


@router.post("/nearby", response_model=list[POIOut])
async def get_nearby_pois(req: NearbyRequest, db: AsyncSession = Depends(get_db)):
    """Find POIs within a radius (km) of a point. Distance computed via Haversine."""
    params = {"limit": req.limit * 5}  # fetch more, filter in Python
    category_filter = ""
    if req.category:
        category_filter = "AND c.slug = :cat"
        params["cat"] = req.category

    sql = text(f"""
        SELECT p.id, p.name_en, p.name_fr, p.name_ar,
               p.description_en, p.description_fr, p.description_ar,
               p.latitude, p.longitude,
               p.region, p.image_url, p.visit_duration_min,
               c.slug AS category_slug, c.name_en AS category_name, c.icon AS category_icon
        FROM pois p
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE 1=1 {category_filter}
        LIMIT :limit
    """)
    result = await db.execute(sql, params)
    rows = [dict(r) for r in result.mappings().all()]

    # Compute distance and filter by radius
    for r in rows:
        r["distance_km"] = round(haversine_km(req.latitude, req.longitude, r["latitude"], r["longitude"]), 2)
    rows = [r for r in rows if r["distance_km"] <= req.radius_km]
    rows.sort(key=lambda r: r["distance_km"])
    return [POIOut(**r) for r in rows[: req.limit]]


@router.get("/{poi_id}", response_model=POIOut)
async def get_poi(poi_id: int, db: AsyncSession = Depends(get_db)):
    """Get a single POI by ID."""
    sql = text("""
        SELECT p.id, p.name_en, p.name_fr, p.name_ar,
               p.description_en, p.description_fr, p.description_ar,
               p.latitude, p.longitude,
               p.region, p.image_url, p.visit_duration_min,
               p.wikidata_id, p.wikipedia_url, p.image_attribution,
               c.slug AS category_slug, c.name_en AS category_name, c.icon AS category_icon
        FROM pois p
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE p.id = :poi_id
    """)
    result = await db.execute(sql, {"poi_id": poi_id})
    row = result.mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="POI not found")
    return POIOut(**dict(row))


@router.get("/", response_model=list[POIOut])
async def list_pois(
    region: str = Query(default=None),
    category: str = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    """List POIs with optional filters."""
    where = ["1=1"]
    params = {"limit": limit}
    if region:
        where.append("p.region = :region")
        params["region"] = region
    if category:
        where.append("c.slug = :cat")
        params["cat"] = category

    sql = text(f"""
        SELECT p.id, p.name_en, p.name_fr, p.name_ar,
               p.description_en, p.description_fr, p.description_ar,
               p.latitude, p.longitude,
               p.region, p.image_url, p.visit_duration_min,
               c.slug AS category_slug, c.name_en AS category_name, c.icon AS category_icon
        FROM pois p
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE {' AND '.join(where)}
        ORDER BY p.popularity_score DESC
        LIMIT :limit
    """)
    result = await db.execute(sql, params)
    return [POIOut(**dict(r)) for r in result.mappings().all()]
