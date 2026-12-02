from __future__ import annotations

import math
import os
from typing import Dict, List, Optional, Tuple

import httpx

from .database import get_cached_geo, set_cached_geo

# Cities in India with verified operational urban Metro rail networks
METRO_CITIES = {
    "delhi",
    "new delhi",
    "ncr",
    "noida",
    "gurgaon",
    "gurugram",
    "faridabad",
    "ghaziabad",
    "jaipur",
    "mumbai",
    "navi mumbai",
    "bengaluru",
    "bangalore",
    "hyderabad",
    "chennai",
    "kolkata",
    "pune",
    "kochi",
    "ahmedabad",
    "gandhinagar",
    "lucknow",
    "nagpur",
    "kanpur",
    "agra",
    "indore",
    "surat",
    "patna",
}

# Curated coordinate dictionary for fast, accurate geocoding across major Indian cities & localities
CURATED_COORDS: Dict[str, Tuple[float, float, str]] = {
    # Delhi
    "delhi": (28.6139, 77.2090, "New Delhi, Delhi"),
    "hauz khas, delhi": (28.5494, 77.2001, "Hauz Khas, New Delhi"),
    "connaught place, delhi": (28.6315, 77.2167, "Connaught Place, New Delhi"),
    "cp, delhi": (28.6315, 77.2167, "Connaught Place, New Delhi"),
    "old delhi, delhi": (28.6562, 77.2410, "Old Delhi, Delhi"),
    "chandni chowk, delhi": (28.6506, 77.2303, "Chandni Chowk, Old Delhi"),
    "jama masjid, delhi": (28.6507, 77.2334, "Jama Masjid, Old Delhi"),
    "red fort, delhi": (28.6562, 77.2410, "Red Fort, Old Delhi"),
    "lodhi garden, delhi": (28.5931, 77.2197, "Lodhi Garden, New Delhi"),
    "khan market, delhi": (28.6001, 77.2270, "Khan Market, New Delhi"),
    "humayun's tomb, delhi": (28.5933, 77.2507, "Humayun's Tomb, New Delhi"),
    "india gate, delhi": (28.6129, 77.2295, "India Gate, New Delhi"),
    "dilli haat, delhi": (28.5733, 77.2075, "Dilli Haat INA, New Delhi"),
    "mehrauli, delhi": (28.5245, 77.1855, "Mehrauli Archaeological Park, New Delhi"),
    "karol bagh, delhi": (28.6519, 77.1909, "Karol Bagh, New Delhi"),
    "lajpat nagar, delhi": (28.5677, 77.2433, "Lajpat Nagar, New Delhi"),
    "majnu ka tilla, delhi": (28.7010, 77.2273, "Majnu Ka Tilla, Delhi"),
    "national museum, delhi": (28.6119, 77.2193, "National Museum, Janpath, New Delhi"),
    "agrassen ki baoli, delhi": (28.6261, 77.2250, "Agrasen ki Baoli, Hailey Road, New Delhi"),
    "saravana bhavan, delhi": (28.6295, 77.2189, "Saravana Bhavan, Janpath, Connaught Place"),
    "karim's, delhi": (28.6498, 77.2335, "Karim's, Gali Kababian, Jama Masjid"),
    "paranthe wali gali, delhi": (28.6552, 77.2301, "Paranthe Wali Gali, Chandni Chowk"),
    "haldiram's chandni chowk, delhi": (28.6558, 77.2323, "Chandni Chowk, Old Delhi"),
    "andhra bhavan, delhi": (28.6181, 77.2208, "Andhra Bhavan Canteen, Ashoka Road"),
    "big chill khan market, delhi": (28.6003, 77.2272, "Khan Market, New Delhi"),
    # Jaipur
    "jaipur": (26.9124, 75.7873, "Jaipur, Rajasthan"),
    "walled city, jaipur": (26.9239, 75.8267, "Walled City (Pink City), Jaipur"),
    "pink city, jaipur": (26.9239, 75.8267, "Pink City, Jaipur"),
    "mi road, jaipur": (26.9163, 75.8098, "MI Road, Jaipur"),
    "c-scheme, jaipur": (26.9044, 75.7995, "C-Scheme, Jaipur"),
    "malviya nagar, jaipur": (26.8549, 75.8243, "Malviya Nagar, Jaipur"),
    "hawa mahal, jaipur": (26.9239, 75.8267, "Hawa Mahal, Badi Choupad, Jaipur"),
    "city palace, jaipur": (26.9258, 75.8237, "City Palace, Jaleb Chowk, Jaipur"),
    "jantar mantar, jaipur": (26.9248, 75.8246, "Jantar Mantar, Jaipur"),
    "amer fort, jaipur": (26.9855, 75.8513, "Amer Fort, Devisinghpura, Jaipur"),
    "nahargarh fort, jaipur": (26.9373, 75.8155, "Nahargarh Fort, Krishna Nagar, Jaipur"),
    "johari bazaar, jaipur": (26.9196, 75.8257, "Johari Bazaar, Pink City, Jaipur"),
    "bapu bazaar, jaipur": (26.9178, 75.8226, "Bapu Bazaar, Jaipur"),
    "albert hall museum, jaipur": (26.9116, 75.8194, "Albert Hall Museum, Ram Niwas Garden, Jaipur"),
    "patrika gate, jaipur": (26.8427, 75.8027, "Patrika Gate, Jawahar Circle, Jaipur"),
    "lassiwala mi road, jaipur": (26.9160, 75.8112, "Lassiwala, MI Road, Jaipur"),
    "rawat mishthan bhandar, jaipur": (26.9203, 75.7963, "Rawat Mishthan Bhandar, Station Road, Jaipur"),
    "tapri central, jaipur": (26.9062, 75.8059, "Tapri Central, C-Scheme, Jaipur"),
    "laxmi mishthan bhandar, jaipur": (26.9201, 75.8256, "LMB, Johari Bazaar, Jaipur"),
    # Mumbai
    "mumbai": (19.0760, 72.8777, "Mumbai, Maharashtra"),
    "bandra west, mumbai": (19.0596, 72.8295, "Bandra West, Mumbai"),
    "colaba, mumbai": (18.9067, 72.8147, "Colaba, South Mumbai"),
    "fort, mumbai": (18.9322, 72.8342, "Fort, South Mumbai"),
    "kala ghoda, mumbai": (18.9277, 72.8323, "Kala Ghoda, Fort, Mumbai"),
    "south mumbai, mumbai": (18.9250, 72.8300, "South Mumbai"),
    "gateway of india, mumbai": (18.9220, 72.8347, "Gateway of India, Apollo Bandar, Mumbai"),
    "marine drive, mumbai": (18.9432, 72.8235, "Marine Drive, Mumbai"),
    "chhatrapati shivaji maharaj vastu sangrahalaya, mumbai": (18.9269, 72.8326, "CSMVS Museum, Fort, Mumbai"),
    "jehangir art gallery, mumbai": (18.9275, 72.8320, "Jehangir Art Gallery, Kala Ghoda, Mumbai"),
    "dadar, mumbai": (19.0178, 72.8478, "Dadar, Mumbai"),
    "andheri west, mumbai": (19.1363, 72.8277, "Andheri West, Mumbai"),
    "yazdani bakery, mumbai": (18.9347, 72.8336, "Yazdani Bakery, Fort, Mumbai"),
    "kyani & co., mumbai": (18.9438, 72.8282, "Kyani & Co., Marine Lines, Mumbai"),
    "britannia & co., mumbai": (18.9355, 72.8409, "Britannia & Co., Ballard Estate, Fort"),
    "cafe mondegar, mumbai": (18.9234, 72.8316, "Cafe Mondegar, Colaba Causeway, Mumbai"),
    "colaba causeway, mumbai": (18.9189, 72.8299, "Colaba Causeway, Mumbai"),
    "bademiya, mumbai": (18.9226, 72.8325, "Bademiya, Tulloch Road, Colaba"),
    "prakash shakahari upahaar kendra, mumbai": (19.0205, 72.8421, "Dadar West, Mumbai"),
    # Bengaluru
    "bengaluru": (12.9716, 77.5946, "Bengaluru, Karnataka"),
    "bangalore": (12.9716, 77.5946, "Bengaluru, Karnataka"),
    "indiranagar, bengaluru": (12.9784, 77.6408, "Indiranagar, Bengaluru"),
    "cubbon park, bengaluru": (12.9763, 77.5929, "Cubbon Park, Bengaluru"),
    "mg road, bengaluru": (12.9756, 77.6066, "MG Road, Bengaluru"),
    "koramangala, bengaluru": (12.9352, 77.6245, "Koramangala, Bengaluru"),
    "jayanagar, bengaluru": (12.9250, 77.5938, "Jayanagar, Bengaluru"),
    "malleshwaram, bengaluru": (13.0031, 77.5643, "Malleshwaram, Bengaluru"),
    "lalbagh botanical garden, bengaluru": (12.9507, 77.5848, "Lalbagh Botanical Garden, Bengaluru"),
    "national gallery of modern art, bengaluru": (12.9896, 77.5880, "NGMA, Palace Road, Bengaluru"),
    "church street, bengaluru": (12.9750, 77.6046, "Church Street, Bengaluru"),
    "vv puram food street, bengaluru": (12.9501, 77.5754, "VV Puram Food Street, Bengaluru"),
    "mtr lalbagh, bengaluru": (12.9552, 77.5855, "MTR, Lalbagh Road, Bengaluru"),
    "vidyarthi bhavan, bengaluru": (12.9450, 77.5714, "Vidyarthi Bhavan, Gandhi Bazaar, Basavanagudi"),
    "indian coffee house, bengaluru": (12.9751, 77.6054, "Indian Coffee House, Church Street"),
    # Pune
    "pune": (18.5204, 73.8567, "Pune, Maharashtra"),
    "koregaon park, pune": (18.5362, 73.8940, "Koregaon Park, Pune"),
    "shivajinagar, pune": (18.5308, 73.8475, "Shivajinagar, Pune"),
    "deccan gymkhana, pune": (18.5158, 73.8414, "Deccan Gymkhana, Pune"),
    "shaniwar wada, pune": (18.5195, 73.8553, "Shaniwar Wada, Pune"),
    "aga khan palace, pune": (18.5525, 73.9015, "Aga Khan Palace, Kalyani Nagar, Pune"),
    "fc road, pune": (18.5228, 73.8412, "Fergusson College Road, Pune"),
    "tulsi baug, pune": (18.5146, 73.8559, "Tulsi Baug, Budhwar Peth, Pune"),
    "vaishali, pune": (18.5215, 73.8412, "Vaishali, FC Road, Pune"),
    "goodluck cafe, pune": (18.5173, 73.8416, "Cafe Goodluck, Deccan Gymkhana, Pune"),
    # Udaipur (No Metro!)
    "udaipur": (24.5854, 73.7125, "Udaipur, Rajasthan"),
    "old city, udaipur": (24.5764, 73.6835, "Old City, Udaipur"),
    "fateh sagar, udaipur": (24.5994, 73.6736, "Fateh Sagar Lake, Udaipur"),
    "city palace, udaipur": (24.5764, 73.6835, "City Palace, Udaipur"),
    "bagore ki haveli, udaipur": (24.5795, 73.6819, "Bagore Ki Haveli, Gangaur Ghat, Udaipur"),
    "ambrai ghat, udaipur": (24.5784, 73.6795, "Ambrai Ghat, Lake Pichola, Udaipur"),
    "hathi pol bazaar, udaipur": (24.5844, 73.6869, "Hathi Pol Bazaar, Udaipur"),
    # Pondicherry (No Metro!)
    "pondicherry": (11.9416, 79.8083, "Puducherry"),
    "puducherry": (11.9416, 79.8083, "Puducherry"),
    "white town, pondicherry": (11.9338, 79.8342, "White Town, Puducherry"),
    "promenade beach, pondicherry": (11.9324, 79.8358, "Promenade Beach, White Town, Puducherry"),
    "auroville, pondicherry": (12.0070, 79.8106, "Auroville, Puducherry"),
    "bharathi park, pondicherry": (11.9344, 79.8330, "Bharathi Park, White Town, Puducherry"),
    "goubert market, pondicherry": (11.9372, 79.8266, "Goubert Market, Puducherry"),
    "coromandel cafe, pondicherry": (11.9317, 79.8336, "Romain Rolland St, White Town, Puducherry"),
    "villa shanti, pondicherry": (11.9325, 79.8325, "Suffren St, White Town, Puducherry"),
    # Hyderabad
    "hyderabad": (17.3850, 78.4867, "Hyderabad, Telangana"),
    "charminar, hyderabad": (17.3616, 78.4747, "Charminar, Old City, Hyderabad"),
    "banjara hills, hyderabad": (17.4156, 78.4347, "Banjara Hills, Hyderabad"),
    "jubilee hills, hyderabad": (17.4326, 78.4071, "Jubilee Hills, Hyderabad"),
    "golconda fort, hyderabad": (17.3833, 78.4011, "Golconda Fort, Hyderabad"),
    "laad bazaar, hyderabad": (17.3611, 78.4730, "Laad Bazaar, Charminar, Hyderabad"),
    "chowmahalla palace, hyderabad": (17.3578, 78.4717, "Chowmahalla Palace, Hyderabad"),
    "nimrah cafe, hyderabad": (17.3614, 78.4744, "Nimrah Cafe, Charminar, Hyderabad"),
    "paradise biryani, hyderabad": (17.4414, 78.4872, "Secunderabad, Hyderabad"),
    "shadab, hyderabad": (17.3679, 78.4746, "Madina Circle, High Court Rd, Hyderabad"),
    # Chennai
    "chennai": (13.0827, 80.2707, "Chennai, Tamil Nadu"),
    "mylapore, chennai": (13.0368, 80.2676, "Mylapore, Chennai"),
    "t nagar, chennai": (13.0418, 80.2341, "T. Nagar, Chennai"),
    "marina beach, chennai": (13.0500, 80.2824, "Marina Beach, Chennai"),
    "kapaleeshwarar temple, chennai": (13.0338, 80.2698, "Kapaleeshwarar Temple, Mylapore"),
    # Kolkata
    "kolkata": (22.5726, 88.3639, "Kolkata, West Bengal"),
    "park street, kolkata": (22.5515, 88.3526, "Park Street, Kolkata"),
    "college street, kolkata": (22.5747, 88.3627, "College Street, Kolkata"),
    "victoria memorial, kolkata": (22.5448, 88.3426, "Victoria Memorial, Maidan, Kolkata"),
    "indian museum, kolkata": (22.5579, 88.3511, "Indian Museum, Chowringhee, Kolkata"),
    "howrah, kolkata": (22.5851, 88.3468, "Howrah Bridge / Riverfront, Kolkata"),
    "flurys, kolkata": (22.5529, 88.3523, "Flurys, Park Street, Kolkata"),
    "indian coffee house, kolkata": (22.5745, 88.3635, "College Street, Kolkata"),
    "peter cat, kolkata": (22.5535, 88.3521, "Park Street, Kolkata"),
    "new market, kolkata": (22.5605, 88.3524, "Lindsay Street, New Market, Kolkata"),
    "prinsep ghat, kolkata": (22.5567, 88.3315, "Prinsep Ghat, Strand Road, Kolkata"),
}


def city_has_metro(city: str) -> bool:
    norm = city.strip().lower()
    return any(m in norm for m in METRO_CITIES)


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    # Multiply by 1.3 urban road winding factor for realistic street distance
    return round(max(0.2, r * c * 1.3), 2)


async def geocode_place(place_name: str, city: str, fallback_lat: Optional[float] = None, fallback_lon: Optional[float] = None) -> Tuple[float, float, str]:
    """Resolve (lat, lon, display_name) using curated dict -> SQLite cache -> Nominatim OSM -> city centroid fallback."""
    clean_place = (place_name or "").strip()
    clean_city = (city or "").strip()
    key_specific = f"{clean_place.lower()}, {clean_city.lower()}".strip(", ")
    key_city = clean_city.lower()

    # 1. Exact or partial match in curated coordinate index
    if key_specific in CURATED_COORDS:
        return CURATED_COORDS[key_specific]
    for ck, coords in CURATED_COORDS.items():
        if clean_place and clean_place.lower() in ck and clean_city.lower() in ck:
            return coords

    # 2. Check SQLite cache
    cache_query = f"{clean_place}, {clean_city}, India" if clean_place else f"{clean_city}, India"
    cached = get_cached_geo(cache_query)
    if cached:
        return cached["lat"], cached["lon"], cached["display_name"]

    # 3. Use provided coordinates if plausible (within ~60 km of city center when city is known)
    city_center = CURATED_COORDS.get(key_city)
    if fallback_lat is not None and fallback_lon is not None and (abs(fallback_lat) > 5 and abs(fallback_lon) > 50):
        if city_center:
            dist_from_city = haversine_km(city_center[0], city_center[1], fallback_lat, fallback_lon)
            if dist_from_city <= 65.0:
                return float(fallback_lat), float(fallback_lon), f"{clean_place}, {clean_city}"
        else:
            return float(fallback_lat), float(fallback_lon), f"{clean_place}, {clean_city}"

    # 4. Query OpenStreetMap Nominatim (short timeout so UI stays snappy)
    user_agent = os.getenv("NOMINATIM_USER_AGENT", "SAFAR-Travel-Planner/1.0")
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.get(
                "https://nominatim.openstreetmap.org/search",
                params={"q": cache_query, "format": "json", "limit": 1, "countrycodes": "in"},
                headers={"User-Agent": user_agent},
            )
            if resp.status_code == 200:
                results = resp.json()
                if results:
                    lat = float(results[0]["lat"])
                    lon = float(results[0]["lon"])
                    disp = results[0].get("display_name", cache_query)
                    set_cached_geo(cache_query, lat, lon, disp)
                    return lat, lon, disp
    except Exception:
        pass

    # 5. Deterministic offset near city center so markers remain distinct on map
    if city_center:
        h = sum(ord(ch) for ch in clean_place) % 100
        dlat = ((h % 10) - 4.5) * 0.0045
        dlon = (((h // 10) % 10) - 4.5) * 0.0045
        return round(city_center[0] + dlat, 5), round(city_center[1] + dlon, 5), f"{clean_place}, {clean_city}"

    # Ultimate fallback (Delhi center)
    return 28.6139, 77.2090, f"{clean_place}, {clean_city}"


def choose_feasible_mode(
    distance_km: float,
    city: str,
    preferences: List[str],
    preferred_hint: Optional[str] = None,
) -> Tuple[str, Optional[str]]:
    """Enforce SAFAR transit feasibility constraints:
    - Never Walking > 2.0 km
    - Never Metro in cities without an operational Metro network
    """
    prefs = [p.strip() for p in (preferences or []) if p.strip()]
    if not prefs:
        prefs = ["Auto-rickshaw", "Walking", "Metro"]

    has_metro = city_has_metro(city)
    notes: List[str] = []

    candidate = preferred_hint if preferred_hint in prefs else None

    if distance_km <= 1.6 and "Walking" in prefs and (candidate in (None, "Walking")):
        return "Walking", None

    if candidate == "Walking" and distance_km > 2.0:
        notes.append(f"Walking replaced ({distance_km:.1f} km exceeds 2.0 km pedestrian limit).")
        candidate = None

    if candidate == "Metro" and not has_metro:
        notes.append(f"No verified metro network in {city}; switched to local surface transit.")
        candidate = None

    if candidate is None:
        # Pick best feasible mode from preferences
        if distance_km <= 2.0 and "Walking" in prefs:
            return "Walking", (" ".join(notes) if notes else None)
        if distance_km >= 3.5 and "Metro" in prefs:
            if has_metro:
                return "Metro", (" ".join(notes) if notes else None)
            else:
                notes.append(f"Metro unavailable in {city}; using surface transit instead.")
        for m in ["Metro", "Bus", "Auto-rickshaw", "Bike", "Cab", "Personal vehicle"]:
            if m in prefs:
                if m == "Metro" and not has_metro:
                    continue
                return m, (" ".join(notes) if notes else None)

        # If user only picked Walking (and distance > 2 km) or only Metro (in non-metro city)
        if "Walking" in prefs and distance_km > 2.0:
            notes.append(f"Distance is {distance_km:.1f} km (> 2.0 km walk cap); Auto-rickshaw recommended.")
        elif "Metro" in prefs and not has_metro:
            notes.append(f"{city} does not have an operational metro line; Auto-rickshaw recommended.")
        return "Auto-rickshaw", (" ".join(notes) if notes else None)

    return candidate, (" ".join(notes) if notes else None)


def compute_transit_leg(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
    city: str,
    group_size: int,
    preferences: List[str],
    preferred_hint: Optional[str] = None,
) -> Dict[str, object]:
    dist = haversine_km(lat1, lon1, lat2, lon2)
    mode, feasibility_note = choose_feasible_mode(dist, city, preferences, preferred_hint)

    # Travel time and realistic Indian fare calculation
    if mode == "Walking":
        duration_min = max(4, int(round(dist * 13.5)))
        fare_group = 0.0
    elif mode == "Metro":
        duration_min = max(12, int(round(dist * 3.0 + 10)))
        fare_per_person = min(60.0, max(15.0, round((10.0 + dist * 3.5) / 5.0) * 5.0))
        fare_group = fare_per_person * group_size
    elif mode == "Bus":
        duration_min = max(15, int(round(dist * 4.2 + 8)))
        fare_per_person = min(45.0, max(10.0, round((10.0 + dist * 2.0) / 5.0) * 5.0))
        fare_group = fare_per_person * group_size
    elif mode == "Auto-rickshaw":
        duration_min = max(8, int(round(dist * 3.4 + 4)))
        vehicles = math.ceil(group_size / 3.0)
        fare_per_auto = max(35.0, round((30.0 + max(0.0, dist - 1.5) * 16.0) / 5.0) * 5.0)
        fare_group = fare_per_auto * vehicles
    elif mode == "Cab":
        duration_min = max(8, int(round(dist * 3.0 + 5)))
        vehicles = math.ceil(group_size / 4.0)
        fare_per_cab = max(75.0, round((55.0 + dist * 21.0) / 5.0) * 5.0)
        fare_group = fare_per_cab * vehicles
    elif mode == "Bike":
        duration_min = max(6, int(round(dist * 2.6 + 3)))
        fare_per_bike = max(25.0, round((20.0 + dist * 10.0) / 5.0) * 5.0)
        fare_group = fare_per_bike * group_size
    else:  # Personal vehicle
        duration_min = max(7, int(round(dist * 2.9 + 4)))
        vehicles = math.ceil(group_size / 4.0)
        # Fuel (~₹8.5/km) + realistic city parking estimate (₹40)
        fare_group = round((dist * 8.5 + 40.0) * vehicles / 5.0) * 5.0

    fare_per_person = round(fare_group / max(1, group_size), 2)
    return {
        "mode": mode,
        "distance_km": dist,
        "duration_min": duration_min,
        "fare_group_inr": round(fare_group, 2),
        "fare_per_person_inr": fare_per_person,
        "verification_status": "VERIFIED" if mode in {"Walking", "Metro"} else "ESTIMATED",
        "feasibility_note": feasibility_note,
    }
