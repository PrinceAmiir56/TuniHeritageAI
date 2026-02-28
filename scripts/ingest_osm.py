"""Ingest POIs from OpenStreetMap using Overpass API.

Usage:
    python ingest_osm.py --region "Tunisia" --categories tourism,historic

This fetches real POI data from OSM and inserts it into the heritage_tourism database.
"""
import os
import json
import argparse

import httpx
import psycopg2

DB_URL = os.getenv(
    "DATABASE_URL_SYNC",
    "postgresql://heritage:heritage_dev_2026@localhost:5432/heritage_tourism",
)

OVERPASS_URL = "https://overpass-api.de/api/interpreter"

# Map OSM tags to our category slugs
TAG_TO_CATEGORY = {
    "tourism=museum": "museum",
    "historic=archaeological_site": "roman_ruins",
    "historic=ruins": "roman_ruins",
    "historic=castle": "fortress",
    "historic=fort": "fortress",
    "amenity=place_of_worship:muslim": "mosque",
    "amenity=place_of_worship": "mosque",
    "tourism=attraction": "natural_site",
    "natural=beach": "beach",
    "shop=market": "market",
}

OVERPASS_QUERY_TEMPLATE = """
[out:json][timeout:60];
area["name:en"="{region}"]->.searchArea;
(
  node["tourism"="museum"](area.searchArea);
  node["historic"="archaeological_site"](area.searchArea);
  node["historic"="ruins"](area.searchArea);
  node["historic"="castle"](area.searchArea);
  node["historic"="fort"](area.searchArea);
  node["amenity"="place_of_worship"]["religion"="muslim"](area.searchArea);
  node["tourism"="attraction"](area.searchArea);
);
out body;
"""


def fetch_osm_pois(region: str = "Tunisia") -> list[dict]:
    """Fetch POIs from OSM Overpass API."""
    query = OVERPASS_QUERY_TEMPLATE.format(region=region)
    print(f"Querying Overpass API for {region}...")

    response = httpx.post(OVERPASS_URL, data={"data": query}, timeout=120)
    response.raise_for_status()
    data = response.json()

    elements = data.get("elements", [])
    print(f"  Found {len(elements)} OSM elements")

    pois = []
    for el in elements:
        tags = el.get("tags", {})
        name = tags.get("name:en") or tags.get("name") or tags.get("name:fr")
        if not name:
            continue

        # Determine category
        cat = None
        for tag_key, cat_slug in TAG_TO_CATEGORY.items():
            k, v = tag_key.split("=", 1)
            if tags.get(k) == v:
                cat = cat_slug
                break
        if not cat:
            cat = "natural_site"

        pois.append({
            "name_en": name,
            "name_fr": tags.get("name:fr"),
            "name_ar": tags.get("name:ar"),
            "lat": el["lat"],
            "lon": el["lon"],
            "cat": cat,
            "wikidata": tags.get("wikidata"),
            "wikipedia": tags.get("wikipedia"),
        })

    return pois


def insert_pois(pois: list[dict]):
    """Insert fetched POIs into database."""
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    inserted = 0
    for p in pois:
        # Skip if already exists (by name)
        cur.execute("SELECT id FROM pois WHERE name_en = %s", (p["name_en"],))
        if cur.fetchone():
            continue

        cur.execute("SELECT id FROM categories WHERE slug = %s", (p["cat"],))
        cat_row = cur.fetchone()
        cat_id = cat_row[0] if cat_row else None

        cur.execute(
            """
            INSERT INTO pois (name_en, name_fr, name_ar, category_id,
                              latitude, longitude, wikidata_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (p["name_en"], p.get("name_fr"), p.get("name_ar"),
             cat_id, p["lat"], p["lon"], p.get("wikidata")),
        )
        inserted += 1

    conn.commit()
    conn.close()
    print(f"  ✓ Inserted {inserted} new POIs (skipped {len(pois) - inserted} duplicates)")


def main():
    parser = argparse.ArgumentParser(description="Ingest OSM POIs")
    parser.add_argument("--region", default="Tunisia", help="Region name in OSM")
    args = parser.parse_args()

    pois = fetch_osm_pois(args.region)
    if pois:
        insert_pois(pois)
    else:
        print("No POIs found. Check region name or Overpass availability.")


if __name__ == "__main__":
    main()
