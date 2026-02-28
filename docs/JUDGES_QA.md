# Judges Q&A Prep — 10 Tough Questions + Best Answers

---

## Q1: "How is this different from Google Maps or TripAdvisor?"

**Answer:** Google Maps shows you locations, not heritage stories. TripAdvisor ranks by generic reviews. TuniHeritage AI does three things they don't:
1. **AI-generated heritage narrations** grounded in trusted sources (Wikipedia, UNESCO), not user reviews
2. **Personalized itineraries** optimized by interests, time, AND sustainability
3. **Transparent CO₂ scoring** for every trip — nudging tourist behavior toward sustainability

We're not competing with Maps for navigation. We're the **cultural intelligence layer** on top.

---

## Q2: "How do you prevent AI hallucinations about historical facts?"

**Answer:** We use **RAG (Retrieval-Augmented Generation)**:
- Heritage text is pre-ingested from trusted sources (Wikipedia, UNESCO, Wikidata)
- The LLM receives ONLY retrieved source chunks as context
- Prompt instructs: "Use ONLY the provided material. If insufficient, say so."
- Every response includes source citations
- We display the sources to the user for transparency

We never let the LLM generate freely about history.

---

## Q3: "Why focus on Tunisia specifically?"

**Answer:**
- Tunisia has **8 UNESCO World Heritage Sites** and extraordinary diversity (Phoenician, Roman, Islamic, Berber)
- Tourism represents **~8% of GDP** but is concentrated in a few coastal resorts
- There's a **huge opportunity** to disperse tourists to lesser-known inland sites
- We started here because deep local knowledge matters for quality, but the architecture is **region-agnostic** — we can expand to any country by changing the data source.

---

## Q4: "What if the user has no internet? Many tourist areas have poor connectivity."

**Answer:**
- MVP: The app is a **PWA** — key pages and data can be cached offline
- Roadmap: We cache POI data + pre-generated stories locally, so the user can browse even offline
- The map uses **OpenStreetMap tiles** which can be pre-downloaded for specific regions
- Full AI generation requires connectivity, but cached stories cover the most visited sites

---

## Q5: "How accurate is your sustainability scoring?"

**Answer:**
- We use **publicly available CO₂ conversion factors** from DEFRA/BEIS (UK government, widely used standard)
- Formula: `CO₂ = distance_km × factor_per_transport_mode`
- We show the exact formula in the app — **fully transparent**, not a black box
- It's an **estimate** (real emissions depend on vehicle age, load, etc.), but it's directionally correct and sufficient to compare options
- Walking = 0 kg CO₂. That's our best-case nudge.

---

## Q6: "How does the itinerary optimizer work? Is it really AI?"

**Answer:**
- The core algorithm is a **nearest-neighbor heuristic** with time/distance constraints — fast and explainable
- The **AI layer** adds: personalized scoring (interest matching), title generation, and sustainability tips generation via LLM
- We chose explainability over complexity: judges and users can understand why each stop was chosen
- For production, we'd upgrade to a TSP solver (OR-Tools) or reinforcement learning

---

## Q7: "What data do you use and is it legally safe?"

**Answer:** All open data with clear licenses:
| Source | License | What we use |
|---|---|---|
| OpenStreetMap | ODbL (open) | POI coordinates, roads |
| Wikipedia | CC BY-SA | Heritage descriptions |
| Wikidata | CC0 (public domain) | Structured facts |
| Wikimedia Commons | Various CC | Images (with attribution) |
| DEFRA/BEIS | Crown Copyright (open) | CO₂ factors |

No proprietary data. No scraping. Fully reproducible.

---

## Q8: "How would you monetize this?"

**Answer:**
1. **B2B (primary):** Dashboard for tourism offices / municipalities — visitor analytics, site management, crowd prediction. Municipalities would pay for this.
2. **B2C:** Freemium — free itineraries, premium for audio guides, detailed stories, offline packs
3. **Affiliate:** Partner with local hotels, restaurants, guides — commission per booking
4. **Data licensing:** Anonymized tourism flow data for urban planning

The MVP focuses on user value. Monetization comes after traction.

---

## Q9: "You only have 25 POIs. How would you scale?"

**Answer:**
- The 25 POIs are **curated seed data** for demo quality
- **Ingestion scripts are already built**: `ingest_osm.py` pulls hundreds of POIs from OpenStreetMap automatically; `ingest_wikipedia.py` fetches and chunks Wikipedia content
- Scaling to 500+ POIs is a matter of running the scripts + reviewing data quality
- Architecture handles it: PostGIS spatial indexing + pgvector ANN search scale to millions of entries

---

## Q10: "What's the hardest technical challenge you faced?"

**Answer:**
- **Multilingual RAG quality**: Getting good results in Arabic required multilingual embeddings (e5-multilingual) instead of English-only models. This was a deliberate architectural choice.
- **Balancing AI magic with truthfulness**: We wanted impressive stories but had to constrain the LLM strictly to source material. The RAG pipeline with citation enforcement was the solution.
- **Speed for demo**: Making the itinerary generation fast enough for live demo while still calling an LLM. We solved this by parallelizing the planning (instant) and tips generation (async).
