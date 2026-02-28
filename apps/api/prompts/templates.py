"""Prompt templates for LLM generation."""

ITINERARY_TITLE_PROMPT = """Generate a short, catchy title (max 8 words) for a tourism itinerary in Tunisia
that visits these places: {poi_names}.
Theme: {interests}. Language: {language}.
Return ONLY the title, nothing else."""

HERITAGE_STORY_PROMPT = """You are an expert cultural heritage guide for Tunisia.
Using ONLY the following source material, write a {style} narration about "{poi_name}".

SOURCE MATERIAL:
{context}

RULES:
- Language: {language_name}
- Style: {style_description}
- Include historical facts, cultural significance, and visitor tips
- If the source material is insufficient, say "Information is limited for this site."
- Do NOT invent facts not in the source material
- End with 1-2 practical visitor tips
- Cite sources inline like [Wikipedia] or [UNESCO]

Write the narration now:"""

SUSTAINABLE_TIPS_PROMPT = """Given a tourism itinerary with these characteristics:
- Transport: {transport}
- Total distance: {distance_km:.1f} km
- CO2 estimate: {co2_kg:.2f} kg
- Number of stops: {num_stops}

Generate 3-4 short, actionable sustainability tips for this trip in {language}.
Focus on: reducing carbon footprint, respecting heritage sites, supporting local economy.
Return as a JSON array of strings. Example: ["Tip 1", "Tip 2", "Tip 3"]"""

STYLE_MAP = {
    "short": {"style_description": "2-3 sentence overview", "max_tokens": 150},
    "medium": {"style_description": "1-2 paragraph engaging narration with key facts", "max_tokens": 400},
    "detailed": {"style_description": "detailed 3-4 paragraph guide-level narration", "max_tokens": 800},
}

LANGUAGE_NAMES = {
    "en": "English",
    "fr": "French",
    "ar": "Arabic",
}
