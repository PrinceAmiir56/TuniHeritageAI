<p align="center">
  <img src="https://img.shields.io/badge/AINC'26-Open%20Challenge-orange?style=for-the-badge&logo=trophy" alt="AINC'26"/>
  <img src="https://img.shields.io/badge/Theme-Innovative%20Tourism-blue?style=for-the-badge" alt="Tourism"/>
  <img src="https://img.shields.io/badge/AI-RAG%20%2B%20NLP-green?style=for-the-badge&logo=openai" alt="AI"/>
  <img src="https://img.shields.io/badge/Languages-EN%20%7C%20FR%20%7C%20AR-purple?style=for-the-badge" alt="Multilingual"/>
</p>

<h1 align="center">🏛️ TuniHeritage AI</h1>

<h3 align="center"><em>Smart Heritage & Sustainable Tourism Companion</em></h3>

<p align="center">
  <strong>3,000 years of history. One intelligent companion.</strong><br/>
  AI-powered cultural tourism platform for Tunisia — personalized itineraries, heritage storytelling, and eco-friendly travel.
</p>

---

## 🎯 The Problem

Tunisia has **8 UNESCO World Heritage Sites**, over **200 classified monuments**, and **3,000 years of layered history** — yet:

| Challenge | Impact |
|-----------|--------|
| 🗺️ Generic guidebooks & TripAdvisor | Same itinerary for everyone — 70% of tourists only visit 2 sites |
| 🌍 Language barrier | Heritage stories unavailable in Arabic/French for local & Maghreb visitors |
| 🚗 No eco-awareness | Zero visibility on environmental impact of travel choices |
| 💎 Hidden gems overlooked | Overcrowding at Carthage, emptiness at Bulla Regia, Kerkouane, Thuburbo Majus |

## 💡 Our Solution

**TuniHeritage AI** is an intelligent tourism companion that:

1. **🗺️ Explores** — Interactive map with 25+ curated heritage sites across all Tunisia
2. **🤖 Narrates** — AI-generated heritage stories grounded in real sources (RAG pipeline, no hallucinations)
3. **📍 Plans** — Smart itineraries optimized by interests, time budget & transport mode
4. **🌱 Scores** — Transparent sustainability scoring with CO₂ estimates for every trip
5. **🌐 Speaks** — Trilingual support (English, French, Arabic)

---

## 📸 Screenshots

### 🏠 Home Page
<p align="center">
  <img src="Screenshots/HomePage.png" alt="TuniHeritage AI — Home Page" width="100%"/>
</p>

### 🗺️ Interactive Heritage Map
<p align="center">
  <img src="Screenshots/ExploreMap.png" alt="Explore Heritage Sites with Interactive Map" width="100%"/>
</p>

### 🤖 AI Heritage Story (RAG)
<p align="center">
  <img src="Screenshots/AiStory.png" alt="AI-Generated Heritage Story with Sources" width="100%"/>
</p>

### 📍 Plan a Trip — AI Itinerary Generator
<p align="center">
  <img src="Screenshots/PlanATrip.png" alt="AI-Powered Itinerary Planner with Sustainability Score" width="100%"/>
</p>

---

## 🏗️ Architecture

```
┌──────────────────┐     ┌─────────────────────────────────┐
│   Next.js 14     │────▶│        FastAPI Backend           │
│   Tailwind CSS   │ API │  ┌───────────┐ ┌──────────────┐ │
│   Leaflet Maps   │◀────│  │ RAG Engine│ │  Itinerary   │ │
│   TypeScript     │     │  │ (e5-small)│ │  Optimizer   │ │
└──────────────────┘     │  └─────┬─────┘ └──────┬───────┘ │
                         │        │               │         │
                         │  ┌─────▼───────────────▼───────┐ │
                         │  │  PostgreSQL 18               │ │
                         │  │  • 25+ heritage POIs         │ │
                         │  │  • Wikipedia RAG chunks      │ │
                         │  │  • Multilingual embeddings   │ │
                         │  └─────────────────────────────┘ │
                         └─────────────────────────────────┘
```

### Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | Next.js 14, React 18, Tailwind CSS | Responsive UI with SSR |
| **Map** | Leaflet + OpenStreetMap | Interactive heritage map with categorized markers |
| **Backend** | FastAPI (Python 3.12) | High-performance async REST API |
| **Database** | PostgreSQL 18 + pg_trgm | Structured storage, full-text search |
| **Embeddings** | multilingual-e5-small (384d) | Free, local, trilingual sentence embeddings |
| **RAG** | Sentence-Transformers + cosine similarity | Source-grounded heritage story generation |
| **LLM (optional)** | GPT-4o-mini or local fallback | Story generation with automatic fallback |
| **Sustainability** | DEFRA/BEIS CO₂ factors | Transparent environmental scoring |

---

## 🤖 AI Features

### Heritage Stories — RAG Pipeline
```
User clicks "AI Story" on any POI
        ↓
Query embedded with multilingual-e5-small (384 dim)
        ↓
Cosine similarity search across Wikipedia heritage chunks
        ↓
Top-5 relevant passages retrieved with source URLs
        ↓
Story composed from real sources — no hallucinations
        ↓
Delivered in English, French, or Arabic
```

- **Grounded in real data**: Every story is built from Wikipedia, Wikidata, and UNESCO sources
- **Automatic fallback**: Works without OpenAI credits — local RAG generation kicks in seamlessly
- **Cited sources**: Every story includes clickable references

### Itinerary Optimization
- Nearest-neighbor heuristic with time budget constraints
- Category-aware POI selection (Roman ruins, mosques, medinas, oases...)
- Real-time CO₂ estimation per transport mode
- Sustainability scoring (0–100) with actionable eco-tips

### Sustainability Formula
```
CO₂ (kg) = distance_km × emission_factor
  🚶 Walking:          0.000 kg/km
  🚌 Public transport:  0.089 kg/km
  🚗 Car:              0.171 kg/km

Score = 100 × (1 - actual_CO₂ / worst_case_CO₂) + eco_bonus
```

---

## 📊 Data Sources (100% Open)

| Source | License | What We Use |
|--------|---------|-------------|
| **OpenStreetMap** | ODbL | POI coordinates, geography |
| **Wikipedia** | CC BY-SA 3.0 | Heritage descriptions for RAG pipeline |
| **Wikidata** | CC0 | Structured facts, metadata, identifiers |
| **Wikimedia Commons** | CC BY-SA | POI images (with proper attribution) |
| **UNESCO** | Open | World Heritage Site classifications |
| **DEFRA/BEIS** | Open Government | CO₂ emission conversion factors |

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.12+**
- **Node.js 18+** (LTS)
- **PostgreSQL 18** (local or Docker)

### 1. Database Setup

```powershell
# Create database and user
psql -U postgres -c "CREATE USER heritage WITH PASSWORD 'heritage_dev_2026';"
psql -U postgres -c "CREATE DATABASE heritage_tourism OWNER heritage;"
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE heritage_tourism TO heritage;"

# Initialize schema (11 heritage categories, tables, indexes)
psql -U heritage -d heritage_tourism -f infra/init.sql
```

### 2. Backend (FastAPI)

```powershell
cd apps/api
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Configure environment
copy .env.example .env
# Edit .env → set DATABASE_URL and optionally OPENAI_API_KEY

# Start server
python main.py
# → API at http://localhost:8000
# → Swagger docs at http://localhost:8000/docs
```

### 3. Seed Heritage Data

```powershell
# Seeds 25 real Tunisian heritage POIs + 15 Wikipedia RAG chunks with embeddings
python scripts/seed_sample_data.py
```

### 4. Frontend (Next.js)

```powershell
cd apps/web
npm install
copy .env.local.example .env.local
npm run dev
# → App at http://localhost:3000
```

### 5. Open the App

| Page | URL | Description |
|------|-----|-------------|
| 🏠 Home | http://localhost:3000 | Landing page with featured sites |
| 🗺️ Map | http://localhost:3000/map | Interactive heritage explorer |
| 📍 Plan Trip | http://localhost:3000/itinerary | AI itinerary generator |
| 📚 API Docs | http://localhost:8000/docs | Swagger/OpenAPI documentation |

---

## 🔑 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check + DB status |
| `POST` | `/pois/nearby` | Find POIs within radius (Haversine) |
| `GET` | `/pois/{id}` | Get single POI with full details |
| `GET` | `/pois/` | List POIs (filter by region/category) |
| `POST` | `/itinerary/generate` | AI itinerary with sustainability scoring |
| `POST` | `/story` | RAG heritage story generation |
| `POST` | `/search` | Semantic search across knowledge base |
| `POST` | `/feedback/` | Submit anonymous user feedback |

---

## 📁 Project Structure

```
Open Challenge/
├── 📄 README.md
├── 📄 docker-compose.yml
├── 📄 .env.example
├── 📂 Screenshots/              ← App screenshots
├── 📂 apps/
│   ├── 📂 api/                  ← FastAPI Backend (Python)
│   │   ├── main.py              # Server entry point
│   │   ├── config.py            # Settings (pydantic-settings)
│   │   ├── database.py          # Async SQLAlchemy engine
│   │   ├── models.py            # ORM models (POI, Document, Chunk...)
│   │   ├── schemas.py           # Request/response schemas
│   │   ├── routers/
│   │   │   ├── pois.py          # /pois/ endpoints
│   │   │   ├── itinerary.py     # /itinerary/generate
│   │   │   ├── story.py         # /story + /search (RAG)
│   │   │   ├── feedback.py      # /feedback/
│   │   │   └── health.py        # /health
│   │   ├── services/
│   │   │   ├── rag.py           # RAG: embed → retrieve → generate
│   │   │   ├── itinerary_planner.py  # Nearest-neighbor optimizer
│   │   │   └── sustainability.py     # CO₂ + Haversine calculations
│   │   └── prompts/
│   │       └── templates.py     # LLM prompt templates (3 languages)
│   └── 📂 web/                  ← Next.js Frontend (TypeScript)
│       ├── src/app/
│       │   ├── page.tsx         # 🏠 Landing page
│       │   ├── map/page.tsx     # 🗺️ Interactive map explorer
│       │   └── itinerary/page.tsx  # 📍 AI trip planner
│       ├── src/components/
│       │   ├── MapView.tsx      # Leaflet map with category markers
│       │   ├── POICard.tsx      # Heritage site card
│       │   ├── StoryModal.tsx   # AI story overlay modal
│       │   └── SustainabilityBadge.tsx  # Eco-score display
│       └── src/lib/
│           ├── api.ts           # API client
│           └── types.ts         # Shared TypeScript types
├── 📂 scripts/
│   ├── seed_sample_data.py      # Seeds 25+ real Tunisian POIs + RAG chunks
│   ├── ingest_osm.py           # Fetch POIs from OpenStreetMap
│   └── ingest_wikipedia.py     # Fetch + chunk Wikipedia for RAG
├── 📂 infra/
│   └── init.sql                # Database schema + categories
└── 📂 docs/
    ├── PITCH_DECK.md           # 10-slide pitch outline
    ├── DEMO_SCRIPT.md          # 90-second demo video script
    └── JUDGES_QA.md            # Judges Q&A preparation
```

---

## 🌍 Heritage Sites Covered

Our curated database includes **25 real Tunisian heritage sites** across **11 categories**:

| Category | Count | Examples |
|----------|-------|---------|
| 🏛️ Roman Ruins | 6 | Carthage, Dougga, El Jem Amphitheatre, Bulla Regia, Sbeitla, Kerkouane |
| 🕌 Mosques | 2 | Great Mosque of Kairouan, Zitouna Mosque |
| 🏛️ Museums | 1 | Bardo National Museum |
| 🏘️ Medinas | 5 | Tunis, Sousse, Kairouan, Hammamet, Tozeur |
| 🏰 Fortresses | 3 | Ribat of Sousse, Ribat of Monastir, Old Port of Bizerte |
| 🌴 Oases | 2 | Chebika, Tamerza |
| ✡️ Synagogues | 1 | El Ghriba (one of the world's oldest) |
| 🏔️ Natural Sites | 2 | Ichkeul National Park (UNESCO), Matmata Troglodyte Houses |
| 🛍️ Markets | 1 | Houmt Souk, Djerba |
| 🏘️ Villages | 1 | Sidi Bou Said |
| 🏛️ Archaeological | 1 | Thuburbo Majus |

*All data sourced from OpenStreetMap, Wikipedia, and UNESCO open datasets.*

---

## 🏆 AINC'26 Challenge Deliverables

- [x] **Working prototype** — Full-stack web app (FastAPI + Next.js)
- [x] **Interactive map** — Leaflet-powered explorer with categorized heritage markers
- [x] **AI storytelling** — RAG pipeline with local fallback (works offline from LLM)
- [x] **Smart itineraries** — Optimized routes with sustainability scoring
- [x] **Trilingual support** — English, French, Arabic
- [x] **Open data only** — OSM, Wikipedia, Wikidata, UNESCO (all properly licensed)
- [x] **Sustainability scoring** — Transparent CO₂ formula with eco-tips
- [x] **Pitch deck** — `docs/PITCH_DECK.md`
- [x] **Demo script** — `docs/DEMO_SCRIPT.md`
- [x] **Judges Q&A** — `docs/JUDGES_QA.md`

---

## 🔮 Roadmap / Future Vision

| Phase | Features |
|-------|----------|
| **v1.1** | Mobile-responsive PWA, offline mode, AR heritage overlays |
| **v1.2** | User accounts, saved itineraries, social sharing |
| **v2.0** | Real-time crowding predictions, local guide marketplace |
| **v2.5** | Voice-guided tours (AI narration), accessibility features |
| **v3.0** | B2B dashboard for Ministry of Tourism + heritage site managers |

---

## 👥 Team

Built with ❤️ for **AINC'26 Open Challenge — Innovative Tourism**

---

<p align="center">
  <strong>🏛️ TuniHeritage AI — Where History Meets Intelligence 🤖</strong><br/>
  <em>Empowering sustainable cultural tourism through AI</em>
</p>
