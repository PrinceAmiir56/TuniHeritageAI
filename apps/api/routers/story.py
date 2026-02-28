"""Story generation endpoint (RAG)."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from schemas import StoryRequest, StoryOut, SearchRequest, SearchResult
from services.rag import generate_story, retrieve_chunks, embed_text

router = APIRouter(tags=["Story & Search"])


@router.post("/story", response_model=StoryOut)
async def get_story(req: StoryRequest, db: AsyncSession = Depends(get_db)):
    """Generate an AI heritage story for a POI using RAG."""
    # Get POI name + description
    result = await db.execute(
        text("SELECT name_en, name_fr, name_ar, description_en, description_fr FROM pois WHERE id = :id"),
        {"id": req.poi_id},
    )
    poi = result.mappings().first()
    if not poi:
        raise HTTPException(status_code=404, detail="POI not found")

    lang_key = f"name_{req.language}"
    poi_name = poi.get(lang_key) or poi["name_en"]
    desc_key = f"description_{req.language}"
    poi_desc = poi.get(desc_key) or poi.get("description_en") or ""

    story_data = await generate_story(
        db=db,
        poi_id=req.poi_id,
        poi_name=poi_name,
        language=req.language,
        style=req.style,
        poi_description=poi_desc,
    )

    return StoryOut(
        poi_id=req.poi_id,
        poi_name=poi_name,
        story=story_data["story"],
        sources=story_data["sources"],
        language=req.language,
    )


@router.post("/search", response_model=list[SearchResult])
async def semantic_search_endpoint(req: SearchRequest, db: AsyncSession = Depends(get_db)):
    """Semantic search across heritage knowledge base."""
    chunks = await retrieve_chunks(
        db=db,
        query=req.query,
        language=req.language,
        top_k=req.limit,
    )

    results = []
    for c in chunks:
        poi_name = None
        if c.get("poi_id"):
            r = await db.execute(
                text("SELECT name_en FROM pois WHERE id = :id"),
                {"id": c["poi_id"]},
            )
            row = r.mappings().first()
            poi_name = row["name_en"] if row else None

        results.append(SearchResult(
            poi_id=c.get("poi_id"),
            poi_name=poi_name,
            snippet=c["content"][:300],
            score=round(c.get("score", 0), 4),
            source=c.get("source"),
        ))

    return results
