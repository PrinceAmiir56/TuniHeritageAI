"""RAG service: embed queries, retrieve chunks, generate stories."""
import json
import logging
from typing import Optional

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from config import get_settings
from prompts.templates import (
    HERITAGE_STORY_PROMPT,
    SUSTAINABLE_TIPS_PROMPT,
    ITINERARY_TITLE_PROMPT,
    STYLE_MAP,
    LANGUAGE_NAMES,
)

logger = logging.getLogger(__name__)
settings = get_settings()

# ── Embedding model (lazy load) ─────────────────────────────────
_embed_model = None


def _get_embed_model():
    global _embed_model
    if _embed_model is None:
        from sentence_transformers import SentenceTransformer
        _embed_model = SentenceTransformer("intfloat/multilingual-e5-small")
        logger.info("Loaded embedding model: multilingual-e5-small")
    return _embed_model


def embed_text(text_input: str) -> list[float]:
    """Embed a single text string. Returns list of floats (384-dim)."""
    model = _get_embed_model()
    # e5 models expect "query: " prefix for queries
    vec = model.encode(f"query: {text_input}", normalize_embeddings=True)
    return vec.tolist()


def embed_passage(text_input: str) -> list[float]:
    """Embed a passage for storage."""
    model = _get_embed_model()
    vec = model.encode(f"passage: {text_input}", normalize_embeddings=True)
    return vec.tolist()


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    """Compute cosine similarity between two vectors."""
    import numpy as np
    a_arr = np.array(a, dtype=np.float32)
    b_arr = np.array(b, dtype=np.float32)
    dot = np.dot(a_arr, b_arr)
    norm = np.linalg.norm(a_arr) * np.linalg.norm(b_arr)
    return float(dot / norm) if norm > 0 else 0.0


# ── Retrieval ────────────────────────────────────────────────────
async def retrieve_chunks(
    db: AsyncSession,
    query: str,
    poi_id: Optional[int] = None,
    language: str = "en",
    top_k: int = 5,
) -> list[dict]:
    """Vector similarity search over chunks table (in-memory cosine)."""
    query_vec = embed_text(query)

    where_clauses = ["c.language = :lang"]
    params: dict = {"lang": language}

    if poi_id:
        where_clauses.append("c.poi_id = :poi_id")
        params["poi_id"] = poi_id

    where_sql = " AND ".join(where_clauses)

    sql = text(f"""
        SELECT c.id, c.content, c.poi_id, c.embedding, d.source, d.source_url
        FROM chunks c
        LEFT JOIN documents d ON c.document_id = d.id
        WHERE {where_sql}
    """)

    result = await db.execute(sql, params)
    rows = [dict(r) for r in result.mappings().all()]

    # Compute cosine similarity in Python
    scored = []
    for r in rows:
        emb_str = r.pop("embedding", None)
        if emb_str:
            try:
                emb = json.loads(emb_str)
                r["score"] = _cosine_similarity(query_vec, emb)
            except (json.JSONDecodeError, TypeError):
                r["score"] = 0.0
        else:
            r["score"] = 0.0
        scored.append(r)

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]


# ── LLM generation ──────────────────────────────────────────────
_openai_client = None


def _get_openai():
    global _openai_client
    if _openai_client is None:
        from openai import OpenAI
        _openai_client = OpenAI(api_key=settings.openai_api_key)
    return _openai_client


_llm_available = True  # Track if LLM is reachable


def _llm_generate(prompt: str, max_tokens: int = 500) -> Optional[str]:
    """Call OpenAI (or compatible) LLM. Returns None on failure."""
    global _llm_available
    if not settings.openai_api_key or not _llm_available:
        return None
    try:
        client = _get_openai()
        response = client.chat.completions.create(
            model=settings.openai_model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens,
            temperature=0.7,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        logger.warning(f"LLM error (falling back to local generation): {e}")
        if "insufficient_quota" in str(e) or "429" in str(e):
            _llm_available = False
            logger.info("Disabled LLM calls — using local story generation")
        return None


# ── Local story generation (no LLM needed) ──────────────────────
def _local_story_from_chunks(poi_name: str, chunks: list[dict], language: str, style: str) -> str:
    """Build an engaging story purely from retrieved RAG chunks."""
    if not chunks:
        intros = {
            "en": f"{poi_name} is a remarkable heritage site in Tunisia that reflects centuries of rich history and cultural exchange across the Mediterranean.",
            "fr": f"{poi_name} est un site patrimonial remarquable en Tunisie qui reflète des siècles d'histoire riche et d'échanges culturels à travers la Méditerranée.",
            "ar": f"{poi_name} هو موقع تراثي رائع في تونس يعكس قروناً من التاريخ الغني والتبادل الثقافي عبر البحر الأبيض المتوسط.",
        }
        return intros.get(language, intros["en"])

    # Sort by relevance score
    chunks_sorted = sorted(chunks, key=lambda c: c.get("score", 0), reverse=True)

    # Build story from chunk contents
    paragraphs = []

    # Opening
    openers = {
        "en": f"Discover the fascinating story of {poi_name}",
        "fr": f"Découvrez l'histoire fascinante de {poi_name}",
        "ar": f"اكتشف القصة الرائعة لـ {poi_name}",
    }
    paragraphs.append(openers.get(language, openers["en"]))

    # Add chunk content as narrative paragraphs
    for chunk in chunks_sorted:
        content = chunk.get("content", "").strip()
        if content:
            paragraphs.append(content)

    # Closing
    closers = {
        "en": f"Visiting {poi_name} offers a unique window into Tunisia's extraordinary cultural heritage — a living testament to the civilizations that shaped the Mediterranean world.",
        "fr": f"Visiter {poi_name} offre une fenêtre unique sur le patrimoine culturel extraordinaire de la Tunisie — un témoignage vivant des civilisations qui ont façonné le monde méditerranéen.",
        "ar": f"تقدم زيارة {poi_name} نافذة فريدة على التراث الثقافي الاستثنائي لتونس — شهادة حية على الحضارات التي شكّلت عالم البحر الأبيض المتوسط.",
    }
    paragraphs.append(closers.get(language, closers["en"]))

    # Trim based on style
    if style == "short":
        paragraphs = paragraphs[:3]
    elif style == "medium":
        paragraphs = paragraphs[:5]

    return "\n\n".join(paragraphs)


# ── Public API ───────────────────────────────────────────────────
async def generate_story(
    db: AsyncSession,
    poi_id: int,
    poi_name: str,
    language: str = "en",
    style: str = "medium",
    poi_description: str = "",
) -> dict:
    """Retrieve context chunks and generate a heritage story."""
    # Try to find chunks in requested language, fallback to English
    chunks = await retrieve_chunks(db, poi_name, poi_id=poi_id, language=language, top_k=5)
    if not chunks:
        chunks = await retrieve_chunks(db, poi_name, poi_id=poi_id, language="en", top_k=5)

    context = "\n\n".join(
        f"[{c.get('source', 'unknown')}] {c['content']}" for c in chunks
    )
    sources = list(set(c.get("source_url") or c.get("source", "unknown") for c in chunks))

    if not context.strip():
        context = "No detailed source material available for this site."

    style_info = STYLE_MAP.get(style, STYLE_MAP["medium"])

    # Try LLM first, fall back to local generation
    story_text = None
    if _llm_available and settings.openai_api_key:
        prompt = HERITAGE_STORY_PROMPT.format(
            poi_name=poi_name,
            context=context,
            language_name=LANGUAGE_NAMES.get(language, "English"),
            style=style,
            style_description=style_info["style_description"],
        )
        story_text = _llm_generate(prompt, max_tokens=style_info["max_tokens"])

    # Fallback: build story from RAG chunks directly
    if not story_text:
        # If no chunks but we have a description, create a synthetic chunk
        if not chunks and poi_description:
            chunks = [{"content": poi_description, "score": 1.0}]
        story_text = _local_story_from_chunks(poi_name, chunks, language, style)

    return {"story": story_text, "sources": sources}


def generate_sustainability_tips(
    transport: str,
    distance_km: float,
    co2_kg: float,
    num_stops: int,
    language: str = "en",
) -> list[str]:
    """Generate sustainability tips for an itinerary."""
    # Try LLM
    if _llm_available and settings.openai_api_key:
        prompt = SUSTAINABLE_TIPS_PROMPT.format(
            transport=transport,
            distance_km=distance_km,
            co2_kg=co2_kg,
            num_stops=num_stops,
            language=LANGUAGE_NAMES.get(language, "English"),
        )
        raw = _llm_generate(prompt, max_tokens=300)
        if raw:
            try:
                tips = json.loads(raw)
                if isinstance(tips, list):
                    return tips
            except json.JSONDecodeError:
                pass

    # Smart fallback tips based on transport mode
    tips_map = {
        "en": {
            "walking": [
                f"Great choice! Walking {distance_km:.1f} km produces zero emissions and lets you discover hidden details of heritage sites.",
                "Bring a reusable water bottle — Tunisia's summer heat can be intense near archaeological sites.",
                "Take your time at each stop: the best heritage experiences come from mindful, slow exploration.",
                "Support local artisans by purchasing handcrafted souvenirs near each heritage site.",
            ],
            "public_transport": [
                f"Using public transport for {distance_km:.1f} km saves significant CO₂ compared to driving — estimated {co2_kg:.1f} kg vs {co2_kg*3:.1f} kg by car.",
                "Tunisia's louages (shared taxis) connect most heritage towns and are both affordable and eco-friendly.",
                "Carry a reusable bag for any souvenirs — reduce single-use plastic at heritage markets.",
                "Consider visiting during off-peak hours to reduce overcrowding at popular sites.",
            ],
            "car": [
                f"Your {distance_km:.1f} km trip produces an estimated {co2_kg:.1f} kg CO₂. Consider carpooling to reduce your footprint.",
                "If possible, combine nearby stops to minimize driving distance between heritage sites.",
                "Park responsibly and walk the final stretches — many medinas and archaeological sites are pedestrian-only.",
                "Offset your trip's carbon by supporting local reforestation projects in Tunisia.",
            ],
        },
        "fr": {
            "walking": [
                f"Excellent choix ! Marcher {distance_km:.1f} km ne produit aucune émission et vous permet de découvrir les détails cachés des sites patrimoniaux.",
                "Emportez une gourde réutilisable — la chaleur estivale tunisienne est intense près des sites archéologiques.",
                "Prenez votre temps à chaque étape : les meilleures expériences patrimoniales viennent d'une exploration lente et attentive.",
                "Soutenez les artisans locaux en achetant des souvenirs artisanaux près de chaque site.",
            ],
            "public_transport": [
                f"Utiliser les transports en commun sur {distance_km:.1f} km économise du CO₂ — environ {co2_kg:.1f} kg contre {co2_kg*3:.1f} kg en voiture.",
                "Les louages tunisiens relient la plupart des villes patrimoniales de façon économique et écologique.",
                "Emportez un sac réutilisable pour vos souvenirs — réduisez le plastique jetable sur les marchés.",
                "Visitez en dehors des heures de pointe pour réduire la surfréquentation des sites populaires.",
            ],
            "car": [
                f"Votre trajet de {distance_km:.1f} km produit environ {co2_kg:.1f} kg de CO₂. Pensez au covoiturage.",
                "Combinez les étapes proches pour minimiser les distances en voiture entre les sites.",
                "Stationnez de façon responsable et marchez les derniers mètres — beaucoup de médinas sont piétonnes.",
                "Compensez le carbone de votre voyage en soutenant des projets de reforestation locaux en Tunisie.",
            ],
        },
    }

    lang_tips = tips_map.get(language, tips_map["en"])
    return lang_tips.get(transport, lang_tips["walking"])[:3]


def generate_itinerary_title(poi_names: list[str], interests: list[str], language: str = "en") -> str:
    """Generate a catchy itinerary title."""
    # Try LLM
    if _llm_available and settings.openai_api_key:
        prompt = ITINERARY_TITLE_PROMPT.format(
            poi_names=", ".join(poi_names[:4]),
            interests=", ".join(interests),
            language=LANGUAGE_NAMES.get(language, "English"),
        )
        title = _llm_generate(prompt, max_tokens=30)
        if title:
            return title

    # Fallback titles
    interest_labels = {
        "en": {"roman_ruins": "Roman", "mosque": "Islamic", "museum": "Museum", "medina": "Medina", "oasis": "Saharan", "fortress": "Fortress"},
        "fr": {"roman_ruins": "Romain", "mosque": "Islamique", "museum": "Musée", "medina": "Médina", "oasis": "Saharien", "fortress": "Forteresse"},
    }
    labels = interest_labels.get(language, interest_labels["en"])
    theme = labels.get(interests[0], "Heritage") if interests else "Heritage"

    titles = {
        "en": f"{theme} Heritage Trail: {', '.join(poi_names[:2])} & more",
        "fr": f"Circuit patrimoine {theme} : {', '.join(poi_names[:2])} et plus",
        "ar": f"مسار تراثي: {', '.join(poi_names[:2])}",
    }
    return titles.get(language, titles["en"])
