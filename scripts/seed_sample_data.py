"""Seed the database with ~30 real Tunisian heritage POIs + sample document chunks.

Usage:
    python seed_sample_data.py

Requires: psycopg2, sentence-transformers (for embeddings)
Connects to the DB defined in .env or defaults.
"""
import os
import sys
import json

import psycopg2
from psycopg2.extras import execute_values

DB_URL = os.getenv(
    "DATABASE_URL_SYNC",
    "postgresql://heritage:heritage_dev_2026@localhost:5432/heritage_tourism",
)

# ────────────────────────────────────────────
# Real Tunisian heritage POIs (curated)
# ────────────────────────────────────────────
POIS = [
    # Tunis region
    {
        "name_en": "Bardo National Museum",
        "name_fr": "Musée National du Bardo",
        "name_ar": "المتحف الوطني بباردو",
        "desc_en": "One of the most important museums in the Mediterranean, housing the world's largest collection of Roman mosaics.",
        "desc_fr": "L'un des musées les plus importants de la Méditerranée, abritant la plus grande collection de mosaïques romaines au monde.",
        "lat": 36.8092, "lon": 10.1346,
        "region": "Tunis", "cat": "museum", "dur": 120,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Le_Bardo_Museum.jpg/640px-Le_Bardo_Museum.jpg",
        "wikidata": "Q810901",
        "wiki_url": "https://en.wikipedia.org/wiki/Bardo_National_Museum",
    },
    {
        "name_en": "Medina of Tunis",
        "name_fr": "Médina de Tunis",
        "name_ar": "مدينة تونس العتيقة",
        "desc_en": "UNESCO World Heritage Site since 1979. One of the first Arab-Muslim towns in the Maghreb with over 700 monuments.",
        "desc_fr": "Site du patrimoine mondial de l'UNESCO depuis 1979. L'une des premières villes arabo-musulmanes du Maghreb.",
        "lat": 36.7989, "lon": 10.1717,
        "region": "Tunis", "cat": "medina", "dur": 180,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/f/fa/Medina_of_Tunis.jpg/640px-Medina_of_Tunis.jpg",
        "wikidata": "Q1120977",
        "wiki_url": "https://en.wikipedia.org/wiki/Medina_of_Tunis",
    },
    {
        "name_en": "Zitouna Mosque",
        "name_fr": "Mosquée Zitouna",
        "name_ar": "جامع الزيتونة",
        "desc_en": "The Great Mosque of Tunis, founded in 698 AD. The oldest and most important mosque in the capital.",
        "desc_fr": "La Grande Mosquée de Tunis, fondée en 698. La plus ancienne et la plus importante mosquée de la capitale.",
        "lat": 36.7987, "lon": 10.1710,
        "region": "Tunis", "cat": "mosque", "dur": 45,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/59/Zitouna_Mosque_Tunis.jpg/640px-Zitouna_Mosque_Tunis.jpg",
        "wikidata": "Q936286",
        "wiki_url": "https://en.wikipedia.org/wiki/Al-Zaytuna_Mosque",
    },
    # Carthage / Sidi Bou Said
    {
        "name_en": "Carthage Archaeological Site",
        "name_fr": "Site archéologique de Carthage",
        "name_ar": "موقع قرطاج الأثري",
        "desc_en": "UNESCO World Heritage Site. Ruins of the ancient Phoenician/Roman city including the Antonine Baths and Tophet.",
        "desc_fr": "Site du patrimoine mondial de l'UNESCO. Ruines de l'ancienne cité phénicienne/romaine.",
        "lat": 36.8528, "lon": 10.3233,
        "region": "Tunis", "cat": "roman_ruins", "dur": 150,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Antonine_Baths_Carthage.jpg/640px-Antonine_Baths_Carthage.jpg",
        "wikidata": "Q130221",
        "wiki_url": "https://en.wikipedia.org/wiki/Carthage",
    },
    {
        "name_en": "Sidi Bou Said Village",
        "name_fr": "Village de Sidi Bou Saïd",
        "name_ar": "سيدي بو سعيد",
        "desc_en": "Iconic blue-and-white hillside village overlooking the Gulf of Tunis. Famous for its Andalusian architecture.",
        "desc_fr": "Village emblématique bleu et blanc surplombant le golfe de Tunis.",
        "lat": 36.8703, "lon": 10.3472,
        "region": "Tunis", "cat": "medina", "dur": 90,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/8f/Sidi_Bou_Said_4.jpg/640px-Sidi_Bou_Said_4.jpg",
        "wikidata": "Q734060",
        "wiki_url": "https://en.wikipedia.org/wiki/Sidi_Bou_Said",
    },
    # Sousse
    {
        "name_en": "Medina of Sousse",
        "name_fr": "Médina de Sousse",
        "name_ar": "مدينة سوسة العتيقة",
        "desc_en": "UNESCO World Heritage Site. A typical example of early Islamic urban architecture in the Maghreb.",
        "desc_fr": "Site UNESCO. Un exemple typique de l'architecture urbaine islamique au Maghreb.",
        "lat": 35.8256, "lon": 10.6369,
        "region": "Sousse", "cat": "medina", "dur": 120,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/70/Medina_Sousse.jpg/640px-Medina_Sousse.jpg",
        "wikidata": "Q1121056",
        "wiki_url": "https://en.wikipedia.org/wiki/Medina_of_Sousse",
    },
    {
        "name_en": "Ribat of Sousse",
        "name_fr": "Ribat de Sousse",
        "name_ar": "رباط سوسة",
        "desc_en": "8th-century fortress-monastery. One of the oldest and best-preserved ribats in North Africa.",
        "desc_fr": "Forteresse-monastère du 8e siècle. L'un des ribats les mieux conservés d'Afrique du Nord.",
        "lat": 35.8272, "lon": 10.6383,
        "region": "Sousse", "cat": "fortress", "dur": 60,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a4/Ribat_Sousse.jpg/640px-Ribat_Sousse.jpg",
        "wikidata": "Q2133680",
        "wiki_url": "https://en.wikipedia.org/wiki/Ribat_of_Sousse",
    },
    # Kairouan
    {
        "name_en": "Great Mosque of Kairouan",
        "name_fr": "Grande Mosquée de Kairouan",
        "name_ar": "جامع عقبة بن نافع",
        "desc_en": "UNESCO World Heritage Site. Founded in 670 AD, it is the oldest mosque in the Maghreb and one of the most important in Islam.",
        "desc_fr": "Site UNESCO. Fondée en 670, c'est la plus ancienne mosquée du Maghreb.",
        "lat": 35.6814, "lon": 10.1036,
        "region": "Kairouan", "cat": "mosque", "dur": 90,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/48/Great_Mosque_of_Kairouan_Panorama.jpg/640px-Great_Mosque_of_Kairouan_Panorama.jpg",
        "wikidata": "Q461258",
        "wiki_url": "https://en.wikipedia.org/wiki/Great_Mosque_of_Kairouan",
    },
    {
        "name_en": "Medina of Kairouan",
        "name_fr": "Médina de Kairouan",
        "name_ar": "مدينة القيروان العتيقة",
        "desc_en": "The fourth holiest city in Islam. Its medina has been a UNESCO World Heritage Site since 1988.",
        "desc_fr": "La quatrième ville sainte de l'Islam. Sa médina est classée UNESCO depuis 1988.",
        "lat": 35.6781, "lon": 10.0992,
        "region": "Kairouan", "cat": "medina", "dur": 120,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/36/Kairouan_medina.jpg/640px-Kairouan_medina.jpg",
        "wikidata": "Q170936",
        "wiki_url": "https://en.wikipedia.org/wiki/Kairouan",
    },
    # El Jem
    {
        "name_en": "Amphitheatre of El Jem",
        "name_fr": "Amphithéâtre d'El Jem",
        "name_ar": "مدرج الجم",
        "desc_en": "UNESCO World Heritage Site. The third-largest Roman amphitheatre in the world, built around 238 AD.",
        "desc_fr": "Site UNESCO. Le troisième plus grand amphithéâtre romain du monde, construit vers 238 apr. J.-C.",
        "lat": 35.2962, "lon": 10.7069,
        "region": "El Jem", "cat": "roman_ruins", "dur": 90,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/99/El_Djem_Amphitheatre_aerial_view.jpg/640px-El_Djem_Amphitheatre_aerial_view.jpg",
        "wikidata": "Q193621",
        "wiki_url": "https://en.wikipedia.org/wiki/Amphitheatre_of_El_Jem",
    },
    # Dougga
    {
        "name_en": "Dougga Archaeological Site",
        "name_fr": "Site archéologique de Dougga",
        "name_ar": "موقع دقة الأثري",
        "desc_en": "UNESCO World Heritage Site. The best-preserved Roman small town in North Africa.",
        "desc_fr": "Site UNESCO. La petite ville romaine la mieux conservée d'Afrique du Nord.",
        "lat": 36.4228, "lon": 9.2189,
        "region": "Beja", "cat": "roman_ruins", "dur": 120,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/0a/Dougga_Theatre.jpg/640px-Dougga_Theatre.jpg",
        "wikidata": "Q472505",
        "wiki_url": "https://en.wikipedia.org/wiki/Dougga",
    },
    # Djerba
    {
        "name_en": "El Ghriba Synagogue",
        "name_fr": "Synagogue de la Ghriba",
        "name_ar": "كنيس الغريبة",
        "desc_en": "One of the oldest synagogues in the world, dating back to 586 BC. A pilgrimage site for Jewish communities.",
        "desc_fr": "L'une des plus anciennes synagogues du monde, datant de 586 av. J.-C.",
        "lat": 33.8114, "lon": 10.8578,
        "region": "Djerba", "cat": "synagogue", "dur": 60,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/ab/Ghriba_synagogue_Djerba.jpg/640px-Ghriba_synagogue_Djerba.jpg",
        "wikidata": "Q963104",
        "wiki_url": "https://en.wikipedia.org/wiki/El_Ghriba_synagogue",
    },
    {
        "name_en": "Houmt Souk Market",
        "name_fr": "Souk de Houmt Souk",
        "name_ar": "سوق حومة السوق",
        "desc_en": "The main market town of Djerba island, known for pottery, textiles, and traditional crafts.",
        "desc_fr": "Le principal marché de l'île de Djerba, connu pour sa poterie et ses textiles.",
        "lat": 33.8750, "lon": 10.8575,
        "region": "Djerba", "cat": "market", "dur": 90,
        "image": "",
        "wikidata": "Q1095752",
        "wiki_url": "https://en.wikipedia.org/wiki/Houmt_Souk",
    },
    # Tozeur / South
    {
        "name_en": "Tozeur Old Town (Ouled El Hadef)",
        "name_fr": "Vieille ville de Tozeur (Ouled El Hadef)",
        "name_ar": "المدينة القديمة بتوزر",
        "desc_en": "A 14th-century quarter with unique geometric brickwork architecture. Gateway to the Sahara.",
        "desc_fr": "Un quartier du 14e siècle avec une architecture en briques géométriques unique.",
        "lat": 33.9197, "lon": 8.1336,
        "region": "Tozeur", "cat": "medina", "dur": 90,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9b/Tozeur_oldtown.jpg/640px-Tozeur_oldtown.jpg",
        "wikidata": "Q207633",
        "wiki_url": "https://en.wikipedia.org/wiki/Tozeur",
    },
    {
        "name_en": "Chebika Oasis",
        "name_fr": "Oasis de Chebika",
        "name_ar": "واحة شبيكة",
        "desc_en": "Mountain oasis near Tozeur with stunning waterfalls and palm groves. Star Wars filming location.",
        "desc_fr": "Oasis de montagne près de Tozeur avec des cascades et des palmeraies.",
        "lat": 34.3200, "lon": 7.9350,
        "region": "Tozeur", "cat": "oasis", "dur": 90,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f6/Chebika_oasis.jpg/640px-Chebika_oasis.jpg",
        "wikidata": "Q2961619",
        "wiki_url": "https://en.wikipedia.org/wiki/Chebika",
    },
    {
        "name_en": "Tamerza Oasis",
        "name_fr": "Oasis de Tamerza",
        "name_ar": "واحة تمغزة",
        "desc_en": "The largest mountain oasis in Tunisia, featuring a dramatic canyon and abandoned Berber village.",
        "desc_fr": "La plus grande oasis de montagne de Tunisie, avec un canyon spectaculaire.",
        "lat": 34.3792, "lon": 7.9406,
        "region": "Tozeur", "cat": "oasis", "dur": 75,
        "image": "",
        "wikidata": "Q1503783",
        "wiki_url": "https://en.wikipedia.org/wiki/Tamerza",
    },
    # Tabarka
    {
        "name_en": "Bulla Regia Archaeological Site",
        "name_fr": "Site archéologique de Bulla Regia",
        "name_ar": "موقع بلاريجيا الأثري",
        "desc_en": "Unique Roman site with underground villas built to escape the summer heat. Remarkable mosaics.",
        "desc_fr": "Site romain unique avec des villas souterraines pour fuir la chaleur estivale.",
        "lat": 36.5583, "lon": 8.7556,
        "region": "Jendouba", "cat": "roman_ruins", "dur": 90,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/36/Bulla_Regia_underground.jpg/640px-Bulla_Regia_underground.jpg",
        "wikidata": "Q812108",
        "wiki_url": "https://en.wikipedia.org/wiki/Bulla_Regia",
    },
    # Sbeitla
    {
        "name_en": "Sufetula (Sbeitla) Ruins",
        "name_fr": "Ruines de Sufétula (Sbeïtla)",
        "name_ar": "آثار سبيطلة",
        "desc_en": "Well-preserved Roman ruins featuring three capitoline temples, a triumphal arch, and Byzantine churches.",
        "desc_fr": "Ruines romaines bien conservées avec trois temples capitolins et des églises byzantines.",
        "lat": 35.2281, "lon": 8.8728,
        "region": "Kasserine", "cat": "roman_ruins", "dur": 90,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cd/Sbeitla_temples.jpg/640px-Sbeitla_temples.jpg",
        "wikidata": "Q936397",
        "wiki_url": "https://en.wikipedia.org/wiki/Sbeitla",
    },
    # Bizerte
    {
        "name_en": "Old Port of Bizerte",
        "name_fr": "Vieux Port de Bizerte",
        "name_ar": "الميناء القديم ببنزرت",
        "desc_en": "Charming old fishing port with colorful boats, a kasbah, and Spanish fort. The northernmost city in Africa.",
        "desc_fr": "Charmant vieux port de pêche avec une kasbah et un fort espagnol.",
        "lat": 37.2747, "lon": 9.8739,
        "region": "Bizerte", "cat": "fortress", "dur": 75,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/56/Bizerte_old_port.jpg/640px-Bizerte_old_port.jpg",
        "wikidata": "Q174012",
        "wiki_url": "https://en.wikipedia.org/wiki/Bizerte",
    },
    # Ichkeul
    {
        "name_en": "Ichkeul National Park",
        "name_fr": "Parc National de l'Ichkeul",
        "name_ar": "المنتزه الوطني إشكل",
        "desc_en": "UNESCO World Heritage Site. A unique ecosystem with a lake, marshes, and mountain, home to migratory birds.",
        "desc_fr": "Site UNESCO. Écosystème unique avec lac, marais et montagne, refuge d'oiseaux migrateurs.",
        "lat": 37.1608, "lon": 9.6744,
        "region": "Bizerte", "cat": "natural_site", "dur": 120,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d7/Ichkeul_Lake.jpg/640px-Ichkeul_Lake.jpg",
        "wikidata": "Q213003",
        "wiki_url": "https://en.wikipedia.org/wiki/Ichkeul_National_Park",
    },
    # Monastir
    {
        "name_en": "Ribat of Monastir",
        "name_fr": "Ribat de Monastir",
        "name_ar": "رباط المنستير",
        "desc_en": "8th-century ribat (fortified monastery) overlooking the Mediterranean. One of Tunisia's most photographed monuments.",
        "desc_fr": "Ribat du 8e siècle surplombant la Méditerranée. L'un des monuments les plus photographiés de Tunisie.",
        "lat": 35.7753, "lon": 10.8311,
        "region": "Monastir", "cat": "fortress", "dur": 60,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/71/Ribat_Monastir.jpg/640px-Ribat_Monastir.jpg",
        "wikidata": "Q2133670",
        "wiki_url": "https://en.wikipedia.org/wiki/Ribat_of_Monastir",
    },
    # Hammamet
    {
        "name_en": "Medina of Hammamet",
        "name_fr": "Médina de Hammamet",
        "name_ar": "مدينة الحمامات العتيقة",
        "desc_en": "15th-century walled medina by the sea with a kasbah, artisan souks, and jasmine-scented streets.",
        "desc_fr": "Médina fortifiée du 15e siècle en bord de mer avec une kasbah et des souks.",
        "lat": 36.3942, "lon": 10.6117,
        "region": "Hammamet", "cat": "medina", "dur": 90,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/77/Hammamet_medina.jpg/640px-Hammamet_medina.jpg",
        "wikidata": "Q219597",
        "wiki_url": "https://en.wikipedia.org/wiki/Hammamet,_Tunisia",
    },
    # Kerkouane
    {
        "name_en": "Kerkouane Punic Town",
        "name_fr": "Cité punique de Kerkouane",
        "name_ar": "مدينة كركوان البونية",
        "desc_en": "UNESCO World Heritage Site. The only example of a Phoenicio-Punic city to have survived without Roman modifications.",
        "desc_fr": "Site UNESCO. Le seul exemple de cité phénico-punique ayant survécu sans modifications romaines.",
        "lat": 36.9447, "lon": 11.0997,
        "region": "Nabeul", "cat": "roman_ruins", "dur": 90,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/c2/Kerkouane.jpg/640px-Kerkouane.jpg",
        "wikidata": "Q613052",
        "wiki_url": "https://en.wikipedia.org/wiki/Kerkouane",
    },
    # Matmata
    {
        "name_en": "Matmata Troglodyte Houses",
        "name_fr": "Maisons troglodytes de Matmata",
        "name_ar": "منازل مطماطة الكهفية",
        "desc_en": "Traditional Berber underground dwellings carved into the rock. Famous as a Star Wars filming location.",
        "desc_fr": "Habitations berbères souterraines creusées dans la roche. Célèbre lieu de tournage de Star Wars.",
        "lat": 33.5428, "lon": 9.9756,
        "region": "Gabes", "cat": "natural_site", "dur": 90,
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a5/Matmata_Tunisia.jpg/640px-Matmata_Tunisia.jpg",
        "wikidata": "Q575756",
        "wiki_url": "https://en.wikipedia.org/wiki/Matmata,_Tunisia",
    },
    {
        "name_en": "Thuburbo Majus",
        "name_fr": "Thuburbo Majus",
        "name_ar": "ثوبوربو ماجوس",
        "desc_en": "Roman and Punic archaeological site with impressive capitol, forum, and thermal baths.",
        "desc_fr": "Site archéologique romain et punique avec un capitole, un forum et des thermes impressionnants.",
        "lat": 36.4047, "lon": 9.9053,
        "region": "Zaghouan", "cat": "roman_ruins", "dur": 75,
        "image": "",
        "wikidata": "Q672068",
        "wiki_url": "https://en.wikipedia.org/wiki/Thuburbo_Majus",
    },
]

# ────────────────────────────────────────────
# Sample heritage text chunks for RAG demo
# ────────────────────────────────────────────
SAMPLE_DOCS = [
    {
        "poi_name": "Carthage Archaeological Site",
        "source": "wikipedia",
        "source_url": "https://en.wikipedia.org/wiki/Carthage",
        "language": "en",
        "title": "Carthage - History",
        "chunks": [
            "Carthage was the centre of the ancient Carthaginian civilization, on the eastern side of the Lake of Tunis in what is now Tunisia. The city developed from a Phoenician colony into the capital of a Punic empire which dominated large parts of the Southwest Mediterranean during the first millennium BC.",
            "Founded by the Phoenicians in the 9th century BC, Carthage reached its height in the 4th century BC as one of the largest and richest cities in the ancient Mediterranean world. The city was destroyed by the Roman Republic in 146 BC at the end of the Third Punic War and then re-developed as Roman Carthage, which became the major city of the Roman Empire in the province of Africa.",
            "The archaeological site of Carthage was added to the UNESCO World Heritage List in 1979. Key monuments include the Antonine Baths (the largest Roman baths in Africa), the Tophet (a sacred burial ground), the Punic ports, and the Byrsa Hill with its museum.",
        ],
    },
    {
        "poi_name": "Great Mosque of Kairouan",
        "source": "wikipedia",
        "source_url": "https://en.wikipedia.org/wiki/Great_Mosque_of_Kairouan",
        "language": "en",
        "title": "Great Mosque of Kairouan",
        "chunks": [
            "The Great Mosque of Kairouan, also known as the Mosque of Uqba, is one of the most important mosques in Tunisia, situated in the UNESCO World Heritage town of Kairouan. Established in 670 AD by the Arab general Uqba ibn Nafi, it is the oldest mosque in the Maghreb.",
            "The mosque covers an area of 9,000 square meters and features a massive minaret, a large courtyard, and a prayer hall with 414 ancient columns. The building served as a model for all later mosques in the western Islamic world and is considered a masterpiece of Islamic architecture.",
            "Kairouan is considered the fourth holiest city of Islam after Mecca, Medina, and Jerusalem. The Great Mosque served not only as a place of worship but also as a center of learning, making Kairouan one of the great intellectual capitals of the Islamic Golden Age.",
        ],
    },
    {
        "poi_name": "Amphitheatre of El Jem",
        "source": "wikipedia",
        "source_url": "https://en.wikipedia.org/wiki/Amphitheatre_of_El_Jem",
        "language": "en",
        "title": "Amphitheatre of El Jem",
        "chunks": [
            "The Amphitheatre of El Jem, also known as Thysdrus, is an ancient Roman amphitheatre in the city of El Djem (El Jem) in central Tunisia. It was built around 238 AD and is the third largest amphitheatre in the world after the Colosseum in Rome and the ruined theatre of Capua.",
            "The amphitheatre could seat up to 35,000 spectators and was used for gladiatorial shows and chariot races. It was listed as a UNESCO World Heritage Site in 1979. The building stands 36 meters high with three levels of arcades, remarkably well preserved despite the passage of time.",
            "The amphitheatre reflects the prosperity of the ancient city of Thysdrus, which grew wealthy from olive oil production. It is one of the most impressive monuments of Roman Africa and a major tourist attraction in Tunisia, hosting the annual Symphonic Music Festival of El Jem.",
        ],
    },
    {
        "poi_name": "Bardo National Museum",
        "source": "wikipedia",
        "source_url": "https://en.wikipedia.org/wiki/Bardo_National_Museum",
        "language": "en",
        "title": "Bardo National Museum",
        "chunks": [
            "The Bardo National Museum is a museum of Tunis, located in the suburbs of Le Bardo. It houses one of the world's largest collections of Roman mosaics and many other objects of archaeological interest, tracing the history of Tunisia from Prehistory through the Punic, Roman, Christian, and Islamic periods.",
            "The museum is housed in a 15th-century Hafsid palace, later modified with Ottoman additions. The building itself is an integral part of the exhibition, with its ornate ceilings, tilework, and carved stucco providing a fitting backdrop for the extraordinary collection of artifacts.",
        ],
    },
    {
        "poi_name": "Dougga Archaeological Site",
        "source": "wikipedia",
        "source_url": "https://en.wikipedia.org/wiki/Dougga",
        "language": "en",
        "title": "Dougga - Thugga",
        "chunks": [
            "Dougga or Thugga is an ancient Roman city in northern Tunisia, inscribed on the UNESCO World Heritage List since 1997. It is the best-preserved Roman small town in North Africa. The site covers 65 hectares and includes remarkably well-preserved monuments.",
            "Key monuments include the Capitol (a Roman temple dedicated to Jupiter, Juno, and Minerva with an impressive facade), the Theatre (seating 3,500 spectators with stunning views), the Licinian Baths, and the Libyo-Punic Mausoleum which predates the Roman presence.",
        ],
    },
    {
        "poi_name": "Sidi Bou Said Village",
        "source": "wikipedia",
        "source_url": "https://en.wikipedia.org/wiki/Sidi_Bou_Said",
        "language": "en",
        "title": "Sidi Bou Said",
        "chunks": [
            "Sidi Bou Said is a town in northeastern Tunisia, known for its extensive use of blue and white in its buildings. The town was named after a religious figure, Abou Said ibn Khalef ibn Yahia Ettamimi el Beji, who lived there. It is located about 20 km from the capital Tunis.",
            "The village became famous when the French painter and musicologist Baron Rodolphe d'Erlanger settled there in the early 20th century and introduced regulations to preserve the white-and-blue Andalusian architectural style. Today it is one of Tunisia's most visited tourist attractions, offering stunning views over the Gulf of Tunis, traditional cafés (especially Café des Nattes), and art galleries.",
        ],
    },
]


def seed():
    print("Connecting to database...")
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    # Check if already seeded
    cur.execute("SELECT COUNT(*) FROM pois")
    count = cur.fetchone()[0]
    if count > 0:
        print(f"Database already has {count} POIs. Skipping seed (delete rows to re-seed).")
        conn.close()
        return

    print(f"Inserting {len(POIS)} POIs...")
    for p in POIS:
        cur.execute("SELECT id FROM categories WHERE slug = %s", (p["cat"],))
        cat_row = cur.fetchone()
        cat_id = cat_row[0] if cat_row else None

        cur.execute(
            """
            INSERT INTO pois (name_en, name_fr, name_ar, description_en, description_fr,
                              category_id, latitude, longitude, region, visit_duration_min, popularity_score,
                              image_url, wikidata_id, wikipedia_url)
            VALUES (%s, %s, %s, %s, %s, %s,
                    %s, %s,
                    %s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (
                p["name_en"], p["name_fr"], p["name_ar"],
                p["desc_en"], p.get("desc_fr", ""),
                cat_id,
                p["lat"], p["lon"],
                p["region"], p["dur"],
                round(0.5 + (0.5 if "UNESCO" in p["desc_en"] else 0), 2),
                p["image"] if p["image"] else None,
                p.get("wikidata"),
                p.get("wiki_url"),
            ),
        )
        poi_id = cur.fetchone()[0]
        print(f"  ✓ {p['name_en']} (id={poi_id})")

    conn.commit()
    print(f"\n✓ Inserted {len(POIS)} POIs")

    # ── Insert documents + chunks ──
    # Try to create embeddings; skip if model not available
    embed_fn = None
    try:
        from sentence_transformers import SentenceTransformer
        print("\nLoading embedding model (multilingual-e5-small)...")
        model = SentenceTransformer("intfloat/multilingual-e5-small")

        def embed_fn(text):
            return model.encode(f"passage: {text}", normalize_embeddings=True).tolist()

        print("  ✓ Embedding model loaded")
    except ImportError:
        print("\n⚠ sentence-transformers not installed — inserting chunks WITHOUT embeddings")
        print("  Install with: pip install sentence-transformers")

    print(f"\nInserting {len(SAMPLE_DOCS)} documents with chunks...")
    for doc in SAMPLE_DOCS:
        # Find POI id by name
        cur.execute("SELECT id FROM pois WHERE name_en = %s", (doc["poi_name"],))
        row = cur.fetchone()
        poi_id = row[0] if row else None

        cur.execute(
            """
            INSERT INTO documents (poi_id, source, source_url, language, title, full_text)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (poi_id, doc["source"], doc["source_url"], doc["language"],
             doc["title"], "\n\n".join(doc["chunks"])),
        )
        doc_id = cur.fetchone()[0]

        for i, chunk_text in enumerate(doc["chunks"]):
            embedding = embed_fn(chunk_text) if embed_fn else None
            if embedding:
                cur.execute(
                    """
                    INSERT INTO chunks (document_id, poi_id, chunk_index, content, language, embedding)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (doc_id, poi_id, i, chunk_text, doc["language"], json.dumps(embedding)),
                )
            else:
                cur.execute(
                    """
                    INSERT INTO chunks (document_id, poi_id, chunk_index, content, language)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (doc_id, poi_id, i, chunk_text, doc["language"]),
                )

        print(f"  ✓ {doc['poi_name']}: {len(doc['chunks'])} chunks")

    conn.commit()
    conn.close()
    print(f"\n✅ Seed complete! {len(POIS)} POIs + {sum(len(d['chunks']) for d in SAMPLE_DOCS)} chunks inserted.")


if __name__ == "__main__":
    seed()
