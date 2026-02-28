"""Heritage Tourism API — FastAPI entry point."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import get_settings
from routers import pois, itinerary, story, feedback, health

settings = get_settings()

app = FastAPI(
    title="Heritage Tourism AI API",
    description="AI Smart Heritage & Sustainable Tourism Companion — AINC'26",
    version="1.0.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(health.router)
app.include_router(pois.router)
app.include_router(itinerary.router)
app.include_router(story.router)
app.include_router(feedback.router)


@app.get("/")
async def root():
    return {
        "app": "Heritage Tourism AI",
        "version": "1.0.0",
        "docs": "/docs",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.api_host, port=settings.api_port, reload=True)
