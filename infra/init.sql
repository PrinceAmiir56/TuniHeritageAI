-- ============================================
-- Heritage Tourism DB Schema
-- Plain PostgreSQL (no PostGIS/pgvector needed)
-- ============================================

CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- ============================================
-- Categories
-- ============================================
CREATE TABLE IF NOT EXISTS categories (
    id SERIAL PRIMARY KEY,
    slug VARCHAR(50) UNIQUE NOT NULL,
    name_en VARCHAR(100) NOT NULL,
    name_fr VARCHAR(100),
    name_ar VARCHAR(100),
    icon VARCHAR(50) DEFAULT 'map-pin'
);

-- ============================================
-- Points of Interest (plain lat/lon)
-- ============================================
CREATE TABLE IF NOT EXISTS pois (
    id SERIAL PRIMARY KEY,
    name_en VARCHAR(255) NOT NULL,
    name_fr VARCHAR(255),
    name_ar VARCHAR(255),
    description_en TEXT,
    description_fr TEXT,
    description_ar TEXT,
    category_id INTEGER REFERENCES categories(id),
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    address TEXT,
    region VARCHAR(100),
    opening_hours VARCHAR(255),
    visit_duration_min INTEGER DEFAULT 60,
    popularity_score FLOAT DEFAULT 0.5,
    image_url TEXT,
    image_attribution TEXT,
    wikidata_id VARCHAR(20),
    wikipedia_url TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_pois_category ON pois (category_id);
CREATE INDEX IF NOT EXISTS idx_pois_region ON pois (region);

-- ============================================
-- Heritage documents / chunks (for RAG)
-- Embeddings stored as TEXT (JSON array); similarity computed in Python
-- ============================================
CREATE TABLE IF NOT EXISTS documents (
    id SERIAL PRIMARY KEY,
    poi_id INTEGER REFERENCES pois(id) ON DELETE CASCADE,
    source VARCHAR(50) NOT NULL,
    source_url TEXT,
    language VARCHAR(5) DEFAULT 'en',
    title TEXT,
    full_text TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS chunks (
    id SERIAL PRIMARY KEY,
    document_id INTEGER REFERENCES documents(id) ON DELETE CASCADE,
    poi_id INTEGER REFERENCES pois(id) ON DELETE SET NULL,
    chunk_index INTEGER NOT NULL,
    content TEXT NOT NULL,
    language VARCHAR(5) DEFAULT 'en',
    embedding TEXT,              -- JSON array of floats; cosine similarity in Python
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_chunks_poi ON chunks (poi_id);
CREATE INDEX IF NOT EXISTS idx_chunks_lang ON chunks (language);

-- ============================================
-- Itineraries
-- ============================================
CREATE TABLE IF NOT EXISTS itineraries (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(64),
    title VARCHAR(255),
    preferences JSONB DEFAULT '{}',
    poi_ids INTEGER[] DEFAULT '{}',
    total_distance_km FLOAT,
    total_duration_min INTEGER,
    co2_estimate_kg FLOAT,
    sustainability_score FLOAT,
    route_geojson JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- User feedback (anonymous)
-- ============================================
CREATE TABLE IF NOT EXISTS feedback (
    id SERIAL PRIMARY KEY,
    poi_id INTEGER REFERENCES pois(id),
    itinerary_id INTEGER REFERENCES itineraries(id),
    rating INTEGER CHECK (rating BETWEEN 1 AND 5),
    comment TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- Seed categories
-- ============================================
INSERT INTO categories (slug, name_en, name_fr, name_ar, icon) VALUES
('roman_ruins',    'Roman Ruins',        'Ruines romaines',     'آثار رومانية',      'landmark'),
('mosque',         'Mosque',             'Mosquée',             'مسجد',              'building'),
('museum',         'Museum',             'Musée',               'متحف',              'building-2'),
('medina',         'Medina / Old Town',  'Médina',              'مدينة قديمة',       'home'),
('beach',          'Beach',              'Plage',               'شاطئ',              'waves'),
('oasis',          'Oasis',              'Oasis',               'واحة',              'tree-palm'),
('fortress',       'Fortress / Ribat',   'Forteresse / Ribat',  'حصن / رباط',       'shield'),
('synagogue',      'Synagogue',          'Synagogue',           'كنيس',              'star'),
('church',         'Church / Basilica',  'Église / Basilique',  'كنيسة',             'cross'),
('natural_site',   'Natural Site',       'Site naturel',        'موقع طبيعي',        'mountain'),
('market',         'Market / Souk',      'Marché / Souk',       'سوق',               'shopping-bag')
ON CONFLICT (slug) DO NOTHING;
