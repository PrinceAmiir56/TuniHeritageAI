"""Feedback endpoint."""
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from schemas import FeedbackCreate, FeedbackOut

router = APIRouter(prefix="/feedback", tags=["Feedback"])


@router.post("/", response_model=FeedbackOut)
async def submit_feedback(req: FeedbackCreate, db: AsyncSession = Depends(get_db)):
    """Submit anonymous feedback."""
    sql = text("""
        INSERT INTO feedback (poi_id, itinerary_id, rating, comment)
        VALUES (:poi_id, :itin_id, :rating, :comment)
        RETURNING id, rating, comment, created_at
    """)
    result = await db.execute(sql, {
        "poi_id": req.poi_id,
        "itin_id": req.itinerary_id,
        "rating": req.rating,
        "comment": req.comment,
    })
    await db.commit()
    row = result.mappings().first()
    return FeedbackOut(**dict(row))
