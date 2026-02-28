# TuniHeritage AI — Pitch Deck Outline (8–10 slides)
## AINC'26 Open Challenge — Innovative Tourism

---

## Slide 1: Title
- **TuniHeritage AI** — Smart Heritage & Sustainable Tourism Companion
- Tagline: *"3,000 years of history. One intelligent companion."*
- Team name + members
- AINC'26 — Innovative Tourism

---

## Slide 2: The Problem
- **For tourists:**
  - Generic guidebooks / TripAdvisor = same itinerary for everyone
  - No personalization by interests, time, language, or mobility
  - Zero visibility on environmental impact of travel choices
  - Heritage stories are boring, static, or unavailable in Arabic/French
- **For heritage sites:**
  - Overcrowding at famous spots, emptiness at hidden gems
  - Difficulty reaching international visitors (language barrier)
  - No data on visitor flows for better management
- **Key stat:** Tunisia has 8 UNESCO World Heritage Sites, but 70% of tourists only visit 2.

---

## Slide 3: Our Solution
- **AI-powered tourism companion** that:
  1. **Personalizes** itineraries (interests × time × budget × transport)
  2. **Narrates** heritage stories in 3 languages using RAG (no hallucination)
  3. **Scores** every trip for sustainability (transparent CO₂ formula)
  4. **Discovers** hidden gems through semantic search
- Not a generic travel app → built specifically for **cultural heritage tourism**

---

## Slide 4: Live Demo (screenshots)
- **Map view:** Interactive map with categorized heritage POIs across all Tunisia
- **Itinerary generator:** Select interests → AI creates optimal route → sustainability score
- **AI Story:** Click any site → get a cited, multilingual heritage narration
- **Sustainability badge:** CO₂ estimate + tips for greener travel

---

## Slide 5: How It Works (Architecture)
```
[User] → [Next.js Frontend] → [FastAPI Backend]
                                    ↓
                          [PostgreSQL + PostGIS + pgvector]
                                    ↓
                          [RAG Pipeline: Embed → Retrieve → Generate]
                                    ↓
                          [OpenAI / Local LLM → Story + Tips]
```
- **Data sources:** OpenStreetMap, Wikipedia, Wikidata, UNESCO (all open)
- **Embeddings:** multilingual-e5-small (384 dim, free)
- **Generation:** gpt-4o-mini with strict source grounding
- **Sustainability:** transparent formula (DEFRA CO₂ factors, public data)

---

## Slide 6: AI Innovation
- **RAG (Retrieval-Augmented Generation):**
  - Heritage text → chunked → embedded → vector search → LLM narration
  - Sources always cited → no hallucination on historical facts
- **Multilingual from day 1:** Arabic, French, English with multilingual embeddings
- **Nearest-neighbor itinerary optimization** with time/distance/CO₂ constraints
- **Responsible AI:** no invented facts, transparent scoring, "I don't know" fallback

---

## Slide 7: Societal Impact
| Impact Area | How |
|---|---|
| 🏛️ Heritage promotion | AI stories make sites accessible & engaging |
| 🌿 Sustainability | Transparent CO₂ scoring nudges greener choices |
| 🗺️ Crowd dispersion | AI routes tourists to lesser-known sites |
| 🌐 Accessibility | 3 languages + structured content |
| 📊 Data-driven tourism | Feedback + visit data for site managers |

---

## Slide 8: Business Model (Future)
- **B2C:** Freemium app (free itineraries, premium detailed guides)
- **B2B:** Dashboard for tourism offices / municipalities (visitor analytics, site management)
- **Partnerships:** Museums, hotels, local guides (commission on bookings)
- **Data licensing:** Anonymized tourism flow data for urban planning

---

## Slide 9: Roadmap
| Timeline | Milestone |
|---|---|
| Now | MVP: 25+ POIs, 3 languages, itinerary + stories |
| +1 month | Mobile PWA, 200+ POIs, user accounts |
| +3 months | Offline mode, image recognition, audio guides |
| +6 months | B2B dashboard, partnerships with 5 municipalities |
| +12 months | Expand to Morocco, Algeria, Jordan |

---

## Slide 10: Ask & Close
- **What we need:**
  - Access to local heritage archives / cultural data
  - Partnership with tourism offices for pilot
  - Feedback from travelers and heritage professionals
- **Why us:**
  - Working prototype (live demo)
  - Open data → reproducible
  - Responsible AI approach
  - Deep focus on Tunisia's heritage

**TuniHeritage AI — Intelligent tourism for a sustainable future.**
