"""SQLAlchemy ORM models for Heritage Tourism DB (plain PostgreSQL)."""
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import JSONB, ARRAY
from sqlalchemy.orm import DeclarativeBase, relationship
from datetime import datetime, timezone


class Base(DeclarativeBase):
    pass


class Category(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True)
    slug = Column(String(50), unique=True, nullable=False)
    name_en = Column(String(100), nullable=False)
    name_fr = Column(String(100))
    name_ar = Column(String(100))
    icon = Column(String(50), default="map-pin")
    pois = relationship("POI", back_populates="category")


class POI(Base):
    __tablename__ = "pois"
    id = Column(Integer, primary_key=True)
    name_en = Column(String(255), nullable=False)
    name_fr = Column(String(255))
    name_ar = Column(String(255))
    description_en = Column(Text)
    description_fr = Column(Text)
    description_ar = Column(Text)
    category_id = Column(Integer, ForeignKey("categories.id"))
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    address = Column(Text)
    region = Column(String(100))
    opening_hours = Column(String(255))
    visit_duration_min = Column(Integer, default=60)
    popularity_score = Column(Float, default=0.5)
    image_url = Column(Text)
    image_attribution = Column(Text)
    wikidata_id = Column(String(20))
    wikipedia_url = Column(Text)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    category = relationship("Category", back_populates="pois")
    documents = relationship("Document", back_populates="poi")
    chunks = relationship("Chunk", back_populates="poi")


class Document(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True)
    poi_id = Column(Integer, ForeignKey("pois.id", ondelete="CASCADE"))
    source = Column(String(50), nullable=False)
    source_url = Column(Text)
    language = Column(String(5), default="en")
    title = Column(Text)
    full_text = Column(Text)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    poi = relationship("POI", back_populates="documents")
    chunks_rel = relationship("Chunk", back_populates="document")


class Chunk(Base):
    __tablename__ = "chunks"
    id = Column(Integer, primary_key=True)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"))
    poi_id = Column(Integer, ForeignKey("pois.id", ondelete="SET NULL"))
    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    language = Column(String(5), default="en")
    embedding = Column(Text)  # JSON array of floats; cosine sim in Python
    metadata_ = Column("metadata", JSONB, default={})
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    document = relationship("Document", back_populates="chunks_rel")
    poi = relationship("POI", back_populates="chunks")


class Itinerary(Base):
    __tablename__ = "itineraries"
    id = Column(Integer, primary_key=True)
    session_id = Column(String(64))
    title = Column(String(255))
    preferences = Column(JSONB, default={})
    poi_ids = Column(ARRAY(Integer), default=[])
    total_distance_km = Column(Float)
    total_duration_min = Column(Integer)
    co2_estimate_kg = Column(Float)
    sustainability_score = Column(Float)
    route_geojson = Column(JSONB)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class Feedback(Base):
    __tablename__ = "feedback"
    id = Column(Integer, primary_key=True)
    poi_id = Column(Integer, ForeignKey("pois.id"))
    itinerary_id = Column(Integer, ForeignKey("itineraries.id"))
    rating = Column(Integer)
    comment = Column(Text)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    __table_args__ = (CheckConstraint("rating BETWEEN 1 AND 5"),)
