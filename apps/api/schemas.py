"""Pydantic schemas for API request/response."""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ---------- POI ----------
class POIBase(BaseModel):
    name_en: str
    name_fr: Optional[str] = None
    name_ar: Optional[str] = None
    description_en: Optional[str] = None
    description_fr: Optional[str] = None
    description_ar: Optional[str] = None
    latitude: float
    longitude: float
    region: Optional[str] = None
    category_slug: Optional[str] = None
    image_url: Optional[str] = None
    visit_duration_min: int = 60


class POIOut(POIBase):
    id: int
    category_name: Optional[str] = None
    category_icon: Optional[str] = None
    distance_km: Optional[float] = None

    class Config:
        from_attributes = True


class NearbyRequest(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    radius_km: float = Field(default=10, ge=0.1, le=100)
    category: Optional[str] = None
    limit: int = Field(default=20, ge=1, le=100)


# ---------- Itinerary ----------
class ItineraryRequest(BaseModel):
    latitude: float
    longitude: float
    interests: list[str] = Field(default=["roman_ruins", "museum", "medina"])
    duration_hours: float = Field(default=4, ge=1, le=12)
    transport: str = Field(default="walking", pattern="^(walking|public_transport|car)$")
    language: str = Field(default="en", pattern="^(en|fr|ar)$")
    max_pois: int = Field(default=5, ge=2, le=10)


class ItineraryStop(BaseModel):
    order: int
    poi: POIOut
    travel_distance_km: float
    travel_duration_min: float
    visit_duration_min: int
    co2_kg: float


class ItineraryOut(BaseModel):
    id: Optional[int] = None
    title: str
    stops: list[ItineraryStop]
    total_distance_km: float
    total_duration_min: int
    co2_estimate_kg: float
    sustainability_score: float  # 0-100
    sustainability_tips: list[str] = []


# ---------- Story ----------
class StoryRequest(BaseModel):
    poi_id: int
    language: str = Field(default="en", pattern="^(en|fr|ar)$")
    style: str = Field(default="medium", pattern="^(short|medium|detailed)$")


class StoryOut(BaseModel):
    poi_id: int
    poi_name: str
    story: str
    sources: list[str] = []
    language: str


# ---------- Search ----------
class SearchRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=500)
    language: str = Field(default="en", pattern="^(en|fr|ar)$")
    limit: int = Field(default=5, ge=1, le=20)


class SearchResult(BaseModel):
    poi_id: Optional[int]
    poi_name: Optional[str]
    snippet: str
    score: float
    source: Optional[str] = None


# ---------- Feedback ----------
class FeedbackCreate(BaseModel):
    poi_id: Optional[int] = None
    itinerary_id: Optional[int] = None
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None


class FeedbackOut(BaseModel):
    id: int
    rating: int
    comment: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
