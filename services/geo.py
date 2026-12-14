"""Cities around the world (approximate centre coordinates) and distance helpers."""
import math

# "City, Country": (lat, lon)
_CITIES = {
    # Asia
    "Hyderabad, India": (17.3850, 78.4867), "Bengaluru, India": (12.9716, 77.5946),
    "Chennai, India": (13.0827, 80.2707), "Mumbai, India": (19.0760, 72.8777),
    "Delhi, India": (28.6139, 77.2090), "Pune, India": (18.5204, 73.8567),
    "Kolkata, India": (22.5726, 88.3639), "Visakhapatnam, India": (17.6868, 83.2185),
    "Ahmedabad, India": (23.0225, 72.5714), "Jaipur, India": (26.9124, 75.7873),
    "Lucknow, India": (26.8467, 80.9462), "Kochi, India": (9.9312, 76.2673),
    "Thiruvananthapuram, India": (8.5241, 76.9366), "Kozhikode, India": (11.2588, 75.7804),
    "Vijayawada, India": (16.5062, 80.6480), "Coimbatore, India": (11.0168, 76.9558),
    "Chandigarh, India": (30.7333, 76.7794), "Bhubaneswar, India": (20.2961, 85.8245),
    "Karachi, Pakistan": (24.8607, 67.0011), "Lahore, Pakistan": (31.5204, 74.3587),
    "Dhaka, Bangladesh": (23.8103, 90.4125), "Colombo, Sri Lanka": (6.9271, 79.8612),
    "Kathmandu, Nepal": (27.7172, 85.3240), "Singapore, Singapore": (1.3521, 103.8198),
    "Kuala Lumpur, Malaysia": (3.1390, 101.6869), "Jakarta, Indonesia": (-6.2088, 106.8456),
    "Manila, Philippines": (14.5995, 120.9842), "Bangkok, Thailand": (13.7563, 100.5018),
    "Ho Chi Minh City, Vietnam": (10.8231, 106.6297), "Hanoi, Vietnam": (21.0278, 105.8342),
    "Hong Kong, China": (22.3193, 114.1694), "Shanghai, China": (31.2304, 121.4737),
    "Beijing, China": (39.9042, 116.4074), "Seoul, South Korea": (37.5665, 126.9780),
    "Tokyo, Japan": (35.6762, 139.6503), "Osaka, Japan": (34.6937, 135.5023),
    "Taipei, Taiwan": (25.0330, 121.5654),
    # Middle East
    "Dubai, United Arab Emirates": (25.2048, 55.2708), "Abu Dhabi, United Arab Emirates": (24.4539, 54.3773),
    "Riyadh, Saudi Arabia": (24.7136, 46.6753), "Doha, Qatar": (25.2854, 51.5310),
    "Istanbul, Turkey": (41.0082, 28.9784), "Tel Aviv, Israel": (32.0853, 34.7818),
    "Amman, Jordan": (31.9539, 35.9106),
    # Africa
    "Cairo, Egypt": (30.0444, 31.2357), "Lagos, Nigeria": (6.5244, 3.3792),
    "Abuja, Nigeria": (9.0765, 7.3986), "Accra, Ghana": (5.6037, -0.1870),
    "Nairobi, Kenya": (-1.2921, 36.8219), "Addis Ababa, Ethiopia": (8.9806, 38.7578),
    "Kampala, Uganda": (0.3476, 32.5825), "Dar es Salaam, Tanzania": (-6.7924, 39.2083),
    "Kigali, Rwanda": (-1.9441, 30.0619), "Johannesburg, South Africa": (-26.2041, 28.0473),
    "Cape Town, South Africa": (-33.9249, 18.4241), "Casablanca, Morocco": (33.5731, -7.5898),
    "Dakar, Senegal": (14.7167, -17.4677),
    # Europe
    "London, United Kingdom": (51.5074, -0.1278), "Manchester, United Kingdom": (53.4808, -2.2426),
    "Edinburgh, United Kingdom": (55.9533, -3.1883), "Dublin, Ireland": (53.3498, -6.2603),
    "Paris, France": (48.8566, 2.3522), "Lyon, France": (45.7640, 4.8357),
    "Madrid, Spain": (40.4168, -3.7038), "Barcelona, Spain": (41.3874, 2.1686),
    "Lisbon, Portugal": (38.7223, -9.1393), "Porto, Portugal": (41.1579, -8.6291),
    "Rome, Italy": (41.9028, 12.4964), "Milan, Italy": (45.4642, 9.1900),
    "Naples, Italy": (40.8518, 14.2681), "Berlin, Germany": (52.5200, 13.4050),
    "Munich, Germany": (48.1351, 11.5820), "Amsterdam, Netherlands": (52.3676, 4.9041),
    "Brussels, Belgium": (50.8503, 4.3517), "Zurich, Switzerland": (47.3769, 8.5417),
    "Vienna, Austria": (48.2082, 16.3738), "Stockholm, Sweden": (59.3293, 18.0686),
    "Oslo, Norway": (59.9139, 10.7522), "Copenhagen, Denmark": (55.6761, 12.5683),
    "Helsinki, Finland": (60.1699, 24.9384), "Warsaw, Poland": (52.2297, 21.0122),
    "Prague, Czechia": (50.0755, 14.4378), "Budapest, Hungary": (47.4979, 19.0402),
    "Athens, Greece": (37.9838, 23.7275), "Bucharest, Romania": (44.4268, 26.1025),
    "Kyiv, Ukraine": (50.4501, 30.5234),
    # North America
    "New York, United States": (40.7128, -74.0060), "Los Angeles, United States": (34.0522, -118.2437),
    "Chicago, United States": (41.8781, -87.6298), "Houston, United States": (29.7604, -95.3698),
    "San Francisco, United States": (37.7749, -122.4194), "Seattle, United States": (47.6062, -122.3321),
    "Boston, United States": (42.3601, -71.0589), "Atlanta, United States": (33.7490, -84.3880),
    "Miami, United States": (25.7617, -80.1918), "Washington DC, United States": (38.9072, -77.0369),
    "Dallas, United States": (32.7767, -96.7970), "Denver, United States": (39.7392, -104.9903),
    "Des Moines, United States": (41.5868, -93.6250), "Springfield IL, United States": (39.7817, -89.6501),
    "Toronto, Canada": (43.6532, -79.3832), "Vancouver, Canada": (49.2827, -123.1207),
    "Montreal, Canada": (45.5019, -73.5674), "Calgary, Canada": (51.0447, -114.0719),
    "Mexico City, Mexico": (19.4326, -99.1332), "Guadalajara, Mexico": (20.6597, -103.3496),
    # Latin America & Caribbean
    "São Paulo, Brazil": (-23.5505, -46.6333), "Rio de Janeiro, Brazil": (-22.9068, -43.1729),
    "Buenos Aires, Argentina": (-34.6037, -58.3816), "Santiago, Chile": (-33.4489, -70.6693),
    "Lima, Peru": (-12.0464, -77.0428), "Bogotá, Colombia": (4.7110, -74.0721),
    "Quito, Ecuador": (-0.1807, -78.4678), "Kingston, Jamaica": (17.9714, -76.7936),
    # Oceania
    "Sydney, Australia": (-33.8688, 151.2093), "Melbourne, Australia": (-37.8136, 144.9631),
    "Brisbane, Australia": (-27.4698, 153.0251), "Perth, Australia": (-31.9505, 115.8605),
    "Auckland, New Zealand": (-36.8485, 174.7633), "Suva, Fiji": (-18.1248, 178.4501),
}

CITIES = dict(sorted(_CITIES.items()))
CITY_NAMES = list(CITIES)
DEFAULT_CITY = "Hyderabad, India"
COUNTRIES = sorted({name.split(", ")[-1] for name in CITY_NAMES})


def country_of(city):
    return city.split(", ")[-1] if city else ""


def city_index(city):
    return CITY_NAMES.index(city) if city in CITIES else CITY_NAMES.index(DEFAULT_CITY)


def distance_km(a, b):
    """Great-circle distance between (lat, lon) pairs, in km (haversine)."""
    lat1, lon1, lat2, lon2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 6371.0 * 2 * math.asin(math.sqrt(h))


def sort_by_distance(orgs, city):
    """Copies of org dicts with distance_km and serves_you, most relevant first.

    A nationwide program serves every city in its country, so it sorts first there."""
    origin = CITIES[city]
    country = country_of(city)
    out = []
    for o in orgs:
        d = dict(o)
        d["distance_km"] = round(distance_km(origin, (o["lat"], o["lon"])), 1)
        d["serves_you"] = o.get("country") == country and o.get("coverage") == "national"
        out.append(d)
    return sorted(out, key=lambda o: (not o["serves_you"], o.get("country") != country,
                                      o["distance_km"], o["name"]))


def distance_text(org):
    if org.get("serves_you"):
        return "Nationwide"
    return f"{org['distance_km']:,.0f} km" if org["distance_km"] >= 10 else f"{org['distance_km']:g} km"
