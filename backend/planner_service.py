from __future__ import annotations

import json
import os
import re
import uuid
from typing import Any, Dict, List, Optional, Tuple

import httpx
from dotenv import load_dotenv

from .database import get_trip, save_trip
from .geo_service import city_has_metro, compute_transit_leg, geocode_place
from .models import (
    BudgetBreakdown,
    CheaperAlternative,
    ItineraryResponse,
    ItineraryStop,
    ReturnJourney,
    TransitLeg,
    TripRequest,
)

load_dotenv()

CATEGORY_IMAGES = {
    "Breakfast": "/images/hero-chai.jpg",
    "Snacks": "/images/hero-chai.jpg",
    "Attraction": "/images/stage2-haveli.jpg",
    "Nature": "/images/stage2-haveli.jpg",
    "Bazaar & Craft": "/images/stage3-bazaar.jpg",
    "Shopping": "/images/stage3-bazaar.jpg",
    "Entertainment": "/images/stage2-haveli.jpg",
    "Lunch": "/images/card-dining.jpg",
    "Dinner": "/images/card-dining.jpg",
}

# Curated Indian city catalog for deterministic fallback + instant verification + swap pools
CITY_CATALOG: Dict[str, Dict[str, List[Dict[str, Any]]]] = {
    "delhi": {
        "breakfast": [
            {
                "name": "Saravana Bhavan, Janpath",
                "locality": "Connaught Place",
                "address": "P-13, Connaught Circus, Janpath, New Delhi",
                "description": "Crisp ghee roast dosa, mini idlis, and brass-tumbler filter coffee before the crowds gather.",
                "cost_pp": 220,
                "range": "₹180–₹260 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration", "Cultural activities"],
                "lat": 28.6295,
                "lon": 77.2189,
            },
            {
                "name": "Paranthe Wali Gali & Old Delhi Chai",
                "locality": "Chandni Chowk",
                "address": "Gali Paranthe Wali, Chandni Chowk, Old Delhi",
                "description": "Skillet-fried stuffed parathas with tamarind-mint chutney followed by kulhad masala chai.",
                "cost_pp": 140,
                "range": "₹110–₹170 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration", "Historical places"],
                "lat": 28.6552,
                "lon": 77.2301,
            },
            {
                "name": "Indian Coffee House, Baba Kharak Singh Marg",
                "locality": "Connaught Place",
                "address": "2nd Floor, Mohan Singh Place, Connaught Place",
                "description": "Heritage cooperative terrace serving vegetable cutlets, omelettes, and old-school brewed coffee.",
                "cost_pp": 130,
                "range": "₹100–₹160 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration", "Historical places"],
                "lat": 28.6290,
                "lon": 77.2145,
            },
        ],
        "attractions": [
            {
                "name": "Humayun's Tomb & Sunder Nursery",
                "locality": "Nizamuddin East",
                "address": "Mathura Road, Nizamuddin East, New Delhi",
                "description": "16th-century sandstone Mughal charbagh garden tomb paired with shaded heritage pavilions.",
                "entry_pp": 40,
                "entry_free": False,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Historical places", "Nature", "Cultural activities"],
                "lat": 28.5933,
                "lon": 77.2507,
            },
            {
                "name": "Lodhi Garden & Lodhi Art District",
                "locality": "Lodhi Road",
                "address": "Lodhi Road, New Delhi",
                "description": "15th-century Sayyid and Lodi tombs across tree-lined lawns and open-air street murals.",
                "entry_pp": 0,
                "entry_free": True,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Nature", "Historical places", "Cultural activities", "Sports"],
                "lat": 28.5931,
                "lon": 77.2197,
            },
            {
                "name": "Agrasen ki Baoli & Jantar Mantar",
                "locality": "Connaught Place",
                "address": "Hailey Road, Connaught Place, New Delhi",
                "description": "108-step symmetrical stone stepwell tucked behind Hailey Road and 18th-century astronomical instruments.",
                "entry_pp": 25,
                "entry_free": False,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Historical places", "Cultural activities"],
                "lat": 28.6261,
                "lon": 77.2250,
            },
            {
                "name": "National Museum, Janpath",
                "locality": "Janpath",
                "address": "Janpath Road, Central Secretariat, New Delhi",
                "description": "Harappan bronzes, Chola sculptures, and miniature painting galleries across quiet climate-controlled wings.",
                "entry_pp": 20,
                "entry_free": False,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Historical places", "Cultural activities"],
                "lat": 28.6119,
                "lon": 77.2193,
            },
            {
                "name": "Smaaash / Mystery Rooms Experience",
                "locality": "Connaught Place",
                "address": "Radisson / M-Block Outer Circle, Connaught Place",
                "description": "Indoor VR cricket, arcade simulators, and timed puzzle-escape challenge for groups.",
                "entry_pp": 0,
                "entry_free": False,
                "activity_pp": 550,
                "status": "ESTIMATED",
                "tags": ["Gaming", "Entertainment", "Adventure", "Sports"],
                "lat": 28.6328,
                "lon": 77.2197,
            },
        ],
        "lunch": [
            {
                "name": "Andhra Bhavan Canteen",
                "locality": "Ashoka Road",
                "address": "1, Ashoka Road, Near India Gate, New Delhi",
                "description": "Iconic state-bhavan unlimited vegetarian thali with gun-powder rice, rasam, and papad.",
                "cost_pp": 220,
                "range": "₹200–₹260 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration", "Cultural activities"],
                "lat": 28.6181,
                "lon": 77.2208,
            },
            {
                "name": "Karim's, Jama Masjid",
                "locality": "Jama Masjid",
                "address": "16, Gali Kababian, Jama Masjid, Old Delhi",
                "description": "Century-old Mughlai kitchen famed for mutton burra, chicken jahangiri, and khameeri roti.",
                "cost_pp": 380,
                "range": "₹320–₹450 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration", "Historical places"],
                "lat": 28.6498,
                "lon": 77.2335,
            },
            {
                "name": "Haldiram's Heritage Counter, Chandni Chowk",
                "locality": "Chandni Chowk",
                "address": "1452/2, Fountain Chowk, Chandni Chowk",
                "description": "Clean heritage-lane dining for raj kachori, chole bhature, and kesar lassi.",
                "cost_pp": 200,
                "range": "₹160–₹240 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration"],
                "lat": 28.6558,
                "lon": 77.2323,
            },
        ],
        "evening": [
            {
                "name": "Dilli Haat INA Craft Bazaar",
                "locality": "INA Market",
                "address": "Sri Aurobindo Marg, Opposite INA Market, New Delhi",
                "description": "Open-air craft courtyard with weavers from 25 states, pottery stalls, and regional state food kiosks.",
                "entry_pp": 30,
                "entry_free": False,
                "shopping_group": 200,
                "status": "VERIFIED",
                "tags": ["Shopping", "Cultural activities", "Food exploration"],
                "lat": 28.5733,
                "lon": 77.2075,
            },
            {
                "name": "Janpath & Tibetan Craft Market Walk",
                "locality": "Connaught Place",
                "address": "Janpath Lane, Connaught Place, New Delhi",
                "description": "Afternoon browsing across oxidized silver, hand-block cotton scarves, and brass curios.",
                "entry_pp": 0,
                "entry_free": True,
                "shopping_group": 150,
                "status": "VERIFIED",
                "tags": ["Shopping", "Cultural activities"],
                "lat": 28.6272,
                "lon": 77.2194,
            },
            {
                "name": "Khari Baoli Spice Market & Fatehpuri Walk",
                "locality": "Old Delhi",
                "address": "Khari Baoli Road, Old Delhi",
                "description": "Asia's largest wholesale spice alley—saffron, whole cardamom, dried figs, and sunlit rooftop views.",
                "entry_pp": 0,
                "entry_free": True,
                "shopping_group": 120,
                "status": "VERIFIED",
                "tags": ["Shopping", "Historical places", "Food exploration"],
                "lat": 28.6577,
                "lon": 77.2225,
            },
        ],
        "snacks": [
            {
                "name": "Wenger's & Keventer's Milkshake Counter",
                "locality": "Connaught Place",
                "address": "A-Block, Inner Circle, Connaught Place",
                "description": "1926 heritage bakery mutton puffs, almond tarts, and glass-bottle cold coffee.",
                "cost_pp": 160,
                "range": "₹120–₹200 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration"],
                "lat": 28.6331,
                "lon": 77.2185,
            },
            {
                "name": "Natraj Dahi Bhalla & Jalebiwala",
                "locality": "Chandni Chowk",
                "address": "Main Road, Near Central Bank, Chandni Chowk",
                "description": "Spongy urad-dal dahi bhalla topped with pomegranate and crisp hot jalebi.",
                "cost_pp": 110,
                "range": "₹90–₹140 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration"],
                "lat": 28.6559,
                "lon": 77.2312,
            },
        ],
        "dinner": [
            {
                "name": "Kake Da Hotel, Outer Circle",
                "locality": "Connaught Place",
                "address": "67, Municipal Market, Connaught Place",
                "description": "Classic charcoal-tandoor North Indian dinner—dal makhani, butter chicken, and tandoori rotis.",
                "cost_pp": 340,
                "range": "₹280–₹420 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration"],
                "lat": 28.6345,
                "lon": 77.2181,
            },
            {
                "name": "Khan Chacha & Street Rolls, Khan Market",
                "locality": "Khan Market",
                "address": "Middle Lane, Khan Market, New Delhi",
                "description": "Chargrilled paneer tikka and seekh roomali rolls in a bustling evening lane.",
                "cost_pp": 280,
                "range": "₹220–₹340 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration"],
                "lat": 28.6001,
                "lon": 77.2270,
            },
            {
                "name": "Hauz Khas Social / Tibetan Cafe, Majnu Ka Tilla",
                "locality": "Hauz Khas Village",
                "address": "9A & 12, Hauz Khas Village, New Delhi",
                "description": "Warm evening plates overlooking the medieval water tank with comforting momos and thukpa.",
                "cost_pp": 420,
                "range": "₹350–₹500 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration", "Entertainment"],
                "lat": 28.5535,
                "lon": 77.1943,
            },
        ],
    },
    "jaipur": {
        "breakfast": [
            {
                "name": "Lassiwala (Original Shop 312) & Samosa",
                "locality": "MI Road",
                "address": "Shop 312, Mirza Ismail Road, Jaipur",
                "description": "Thick clay-kulhad sweet malai lassi paired with crisp pyaz kachori from nearby Rawat.",
                "cost_pp": 120,
                "range": "₹100–₹150 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration", "Cultural activities"],
                "lat": 26.9160,
                "lon": 75.8112,
            },
            {
                "name": "Tapri Central Rooftop",
                "locality": "C-Scheme",
                "address": "B4-E, Prithviraj Road, Opposite Central Park, C-Scheme",
                "description": "Single-estate teas, tadka maggi, bun maska, and sunlit views across Central Park.",
                "cost_pp": 240,
                "range": "₹200–₹290 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration"],
                "lat": 26.9062,
                "lon": 75.8059,
            },
        ],
        "attractions": [
            {
                "name": "Hawa Mahal & Jantar Mantar",
                "locality": "Walled City",
                "address": "Badi Choupad & Jaleb Chowk, Pink City, Jaipur",
                "description": "953-jharokha pink sandstone Wind Palace followed by UNESCO stone astronomical sundials.",
                "entry_pp": 100,
                "entry_free": False,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Historical places", "Cultural activities"],
                "lat": 26.9239,
                "lon": 75.8267,
            },
            {
                "name": "Albert Hall Museum & Ram Niwas Garden",
                "locality": "Ram Niwas Bagh",
                "address": "Museum Road, Ram Niwas Garden, Jaipur",
                "description": "Indo-Saracenic sandstone museum displaying miniature paintings, carpets, and brassware.",
                "entry_pp": 40,
                "entry_free": False,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Historical places", "Cultural activities", "Nature"],
                "lat": 26.9116,
                "lon": 75.8194,
            },
            {
                "name": "Nahargarh Fort Ridge Trail",
                "locality": "Aravalli Hills",
                "address": "Krishna Nagar, Brahampuri, Jaipur",
                "description": "Aravalli hillside fort overlooking the full grid of Jaipur's walled Pink City.",
                "entry_pp": 50,
                "entry_free": False,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Historical places", "Nature", "Adventure"],
                "lat": 26.9373,
                "lon": 75.8155,
            },
            {
                "name": "Patrika Gate & Jawahar Circle Walk",
                "locality": "Jawahar Circle",
                "address": "JLN Marg, Jawahar Circle, Jaipur",
                "description": "Hand-painted Rajasthani archways and shaded circular garden paths.",
                "entry_pp": 0,
                "entry_free": True,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Cultural activities", "Nature"],
                "lat": 26.8427,
                "lon": 75.8027,
            },
        ],
        "lunch": [
            {
                "name": "Laxmi Mishthan Bhandar (LMB)",
                "locality": "Johari Bazaar",
                "address": "No. 98, Johari Bazaar, Pink City, Jaipur",
                "description": "Classic Rajasthani thali with dal baati churma, gatte ki sabzi, and ker sangri.",
                "cost_pp": 380,
                "range": "₹320–₹450 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration", "Cultural activities"],
                "lat": 26.9201,
                "lon": 75.8256,
            },
            {
                "name": "Rawat Mishthan Bhandar Dining Hall",
                "locality": "Sindhi Camp",
                "address": "Station Road, Near Sindhi Camp, Jaipur",
                "description": "Hearty vegetarian Rajasthani meal plates, mirchi bada, and mawa kachori.",
                "cost_pp": 220,
                "range": "₹180–₹260 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration"],
                "lat": 26.9203,
                "lon": 75.7963,
            },
        ],
        "evening": [
            {
                "name": "Johari & Bapu Bazaar Walk",
                "locality": "Pink City",
                "address": "Bapu Bazaar & Johari Bazaar, Jaipur",
                "description": "Block-printed Sanganeri cottons, mojari footwear, lac bangles, and blue-pottery lanes.",
                "entry_pp": 0,
                "entry_free": True,
                "shopping_group": 200,
                "status": "VERIFIED",
                "tags": ["Shopping", "Cultural activities"],
                "lat": 26.9178,
                "lon": 75.8226,
            },
            {
                "name": "Jawahar Kala Kendra Courtyard",
                "locality": "JLN Marg",
                "address": "2, Jawahar Lal Nehru Marg, Jaipur",
                "description": "Charles Correa's navagraha-grid red sandstone arts centre with galleries and open amphitheatre.",
                "entry_pp": 0,
                "entry_free": True,
                "shopping_group": 100,
                "status": "VERIFIED",
                "tags": ["Cultural activities", "Entertainment"],
                "lat": 26.8768,
                "lon": 75.8091,
            },
        ],
        "snacks": [
            {
                "name": "Sahu Chaiwala & Gulab Ji Chai",
                "locality": "Chaura Rasta / MI Road",
                "address": "Chaura Rasta, Pink City, Jaipur",
                "description": "Cardamom-ginger brass-kettle chai and crisp butter toast.",
                "cost_pp": 70,
                "range": "₹60–₹90 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration"],
                "lat": 26.9182,
                "lon": 75.8201,
            },
        ],
        "dinner": [
            {
                "name": "Handi Restaurant, MI Road",
                "locality": "MI Road",
                "address": "Opposite GPO, Mirza Ismail Road, Jaipur",
                "description": "Slow-cooked earthen-pot curries, tandoori breads, and smoky laal maas or paneer handi.",
                "cost_pp": 420,
                "range": "₹350–₹500 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration"],
                "lat": 26.9158,
                "lon": 75.8087,
            },
            {
                "name": "Masala Chowk Open-Air Food Court",
                "locality": "Ram Niwas Garden",
                "address": "Ram Niwas Garden, Near Albert Hall, Jaipur",
                "description": "Curated outdoor gathering of Jaipur's iconic street kitchens under warm evening lanterns.",
                "cost_pp": 210,
                "range": "₹160–₹260 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration", "Entertainment"],
                "lat": 26.9110,
                "lon": 75.8180,
            },
        ],
    },
    "mumbai": {
        "breakfast": [
            {
                "name": "Yazdani Bakery & Irani Chai",
                "locality": "Fort",
                "address": "Fountain Akbarally, Cawasji Patel St, Fort, Mumbai",
                "description": "Wood-fired brun maska, mawa cake, and sweet Irani chai in a 1953 heritage bakehouse.",
                "cost_pp": 140,
                "range": "₹110–₹170 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration", "Historical places"],
                "lat": 18.9347,
                "lon": 72.8336,
            },
            {
                "name": "Kyani & Co., Marine Lines",
                "locality": "Marine Lines",
                "address": "Jer Mahal Estate, JSS Road, Marine Lines, Mumbai",
                "description": "1904 Irani cafe serving keema pav, akuri on toast, and caramelized custard.",
                "cost_pp": 210,
                "range": "₹170–₹260 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration", "Historical places"],
                "lat": 18.9438,
                "lon": 72.8282,
            },
        ],
        "attractions": [
            {
                "name": "CSMVS Museum & Jehangir Art Gallery",
                "locality": "Kala Ghoda",
                "address": "159-161, Mahatma Gandhi Road, Fort, Mumbai",
                "description": "Indo-Saracenic dome galleries of miniature art and sculpture beside Kala Ghoda's art precinct.",
                "entry_pp": 85,
                "entry_free": False,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Historical places", "Cultural activities"],
                "lat": 18.9269,
                "lon": 72.8326,
            },
            {
                "name": "Horniman Circle & Asiatic Library Precinct",
                "locality": "Fort",
                "address": "Horniman Circle Gardens, Fort, Mumbai",
                "description": "Neoclassical colonnades, heritage bookstores, and shaded circular banyan lawns.",
                "entry_pp": 0,
                "entry_free": True,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Historical places", "Nature", "Cultural activities"],
                "lat": 18.9322,
                "lon": 72.8342,
            },
            {
                "name": "Gateway of India & Apollo Bandar Promenade",
                "locality": "Colaba",
                "address": "Apollo Bandar, Colaba, Mumbai",
                "description": "Basalt arch overlooking Mumbai Harbour and wooden sailboats along the sea wall.",
                "entry_pp": 0,
                "entry_free": True,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Historical places", "Nature"],
                "lat": 18.9220,
                "lon": 72.8347,
            },
        ],
        "lunch": [
            {
                "name": "Britannia & Co., Ballard Estate",
                "locality": "Ballard Estate",
                "address": "Wakefield House, 11 Sprott Road, Ballard Estate",
                "description": "Parsi berry pulao, dhansak, and caramel custard under high wooden rafters.",
                "cost_pp": 480,
                "range": "₹400–₹580 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration", "Cultural activities"],
                "lat": 18.9355,
                "lon": 72.8409,
            },
            {
                "name": "Pancham Puriwala, Fort",
                "locality": "Fort",
                "address": "8-10, Perin Nariman Street, Bora Bazar, Fort",
                "description": "1848 heritage kitchen serving five-style puri bhaji thalis and mango lassi.",
                "cost_pp": 190,
                "range": "₹150–₹230 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration"],
                "lat": 18.9358,
                "lon": 72.8364,
            },
        ],
        "evening": [
            {
                "name": "Colaba Causeway & Marine Drive Sunset Walk",
                "locality": "Colaba / Marine Drive",
                "address": "Shahid Bhagat Singh Road to Nariman Point, Mumbai",
                "description": "Antiques, silver trinkets, and brassware along Colaba followed by golden hour along the Queen's Necklace.",
                "entry_pp": 0,
                "entry_free": True,
                "shopping_group": 180,
                "status": "VERIFIED",
                "tags": ["Shopping", "Nature", "Entertainment"],
                "lat": 18.9432,
                "lon": 72.8235,
            },
        ],
        "snacks": [
            {
                "name": "K. Rustom's Ice Cream Sandwich & Chowpatty Bhel",
                "locality": "Churchgate",
                "address": "87, Veer Nariman Road, Churchgate, Mumbai",
                "description": "Hand-cut wafer ice cream slab and crisp puffed-rice bhelpuri near Marine Drive.",
                "cost_pp": 120,
                "range": "₹90–₹150 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration"],
                "lat": 18.9329,
                "lon": 72.8266,
            },
        ],
        "dinner": [
            {
                "name": "Cafe Mondegar, Colaba",
                "locality": "Colaba",
                "address": "5A, Metro House, Shahid Bhagat Singh Road, Colaba",
                "description": "Mario Miranda murals, classic continental-Indian plates, and unhurried Colaba evening energy.",
                "cost_pp": 420,
                "range": "₹350–₹500 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration", "Entertainment"],
                "lat": 18.9234,
                "lon": 72.8316,
            },
            {
                "name": "Bademiya & Mohammed Ali Road Trail",
                "locality": "Colaba",
                "address": "Tulloch Road, Behind Taj Mahal Palace, Colaba",
                "description": "Charcoal seekh kebabs, baida roti, and roomali wraps under warm street lamps.",
                "cost_pp": 260,
                "range": "₹210–₹320 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration"],
                "lat": 18.9226,
                "lon": 72.8325,
            },
        ],
    },
    "bengaluru": {
        "breakfast": [
            {
                "name": "MTR (Mavalli Tiffin Rooms), Lalbagh",
                "locality": "Lalbagh Road",
                "address": "14, Lalbagh Road, Mavalli, Bengaluru",
                "description": "1924 institution for crisp rava idli, masala dosa with pure ghee, and frothy brass-davara filter coffee.",
                "cost_pp": 180,
                "range": "₹150–₹220 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration", "Historical places"],
                "lat": 12.9552,
                "lon": 77.5855,
            },
            {
                "name": "Vidyarthi Bhavan, Basavanagudi",
                "locality": "Basavanagudi",
                "address": "32, Gandhi Bazaar Main Road, Basavanagudi",
                "description": "Iconic thick golden-brown benne masala dosa and warm coconut chutney.",
                "cost_pp": 140,
                "range": "₹110–₹170 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration"],
                "lat": 12.9450,
                "lon": 77.5714,
            },
        ],
        "attractions": [
            {
                "name": "Cubbon Park & State Central Library",
                "locality": "Kasturba Road",
                "address": "Kasturba Road, Behind High Court, Bengaluru",
                "description": "300-acre bamboo groves, rain-tree avenues, and Pompeian-red Gothic heritage library.",
                "entry_pp": 0,
                "entry_free": True,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Nature", "Historical places", "Sports"],
                "lat": 12.9763,
                "lon": 77.5929,
            },
            {
                "name": "Lalbagh Botanical Garden & Glass House",
                "locality": "Mavalli",
                "address": "Mavalli, Bengaluru",
                "description": "240-acre botanical conservatory housing 3,000-million-year-old Peninsular Gneiss rock and Victorian glasshouse.",
                "entry_pp": 30,
                "entry_free": False,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Nature", "Historical places"],
                "lat": 12.9507,
                "lon": 77.5848,
            },
            {
                "name": "National Gallery of Modern Art (NGMA)",
                "locality": "Palace Road",
                "address": "49, Manikyavelu Mansion, Palace Road, Bengaluru",
                "description": "Colonial heritage mansion converted into tranquil modern Indian painting and sculpture wings.",
                "entry_pp": 20,
                "entry_free": False,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Cultural activities", "Historical places"],
                "lat": 12.9896,
                "lon": 77.5880,
            },
        ],
        "lunch": [
            {
                "name": "Indian Coffee House & Blossom Books Lane",
                "locality": "Church Street",
                "address": "11, Church Street, Shanthala Nagar, Bengaluru",
                "description": "Heritage lunch plates of vegetable biryani, cutlets, and classic filter coffee before browsing bookshops.",
                "cost_pp": 220,
                "range": "₹180–₹260 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration", "Cultural activities"],
                "lat": 12.9751,
                "lon": 77.6054,
            },
            {
                "name": "Nagarjuna Chimney, Residency Road",
                "locality": "Residency Road",
                "address": "44/1, Residency Road, Bengaluru",
                "description": "Banana-leaf Andhra meals with fiery pappu, gongura chutney, and ghee rice.",
                "cost_pp": 360,
                "range": "₹310–₹420 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration"],
                "lat": 12.9718,
                "lon": 77.6022,
            },
        ],
        "evening": [
            {
                "name": "Church Street & MG Road Book-Crawl",
                "locality": "MG Road / Church Street",
                "address": "Church Street, Shanthala Nagar, Bengaluru",
                "description": "Independent used bookshops (Blossom & Bookworm), ceramic studios, and shaded sidewalk cafes.",
                "entry_pp": 0,
                "entry_free": True,
                "shopping_group": 180,
                "status": "VERIFIED",
                "tags": ["Shopping", "Cultural activities", "Entertainment"],
                "lat": 12.9750,
                "lon": 77.6046,
            },
            {
                "name": "Indiranagar 100ft Road Craft & Design Walk",
                "locality": "Indiranagar",
                "address": "12th Main & 100 Feet Road, Indiranagar",
                "description": "Local roasteries, handloom studios, and indie vinyl/stationery boutiques.",
                "entry_pp": 0,
                "entry_free": True,
                "shopping_group": 200,
                "status": "VERIFIED",
                "tags": ["Shopping", "Cultural activities"],
                "lat": 12.9784,
                "lon": 77.6408,
            },
        ],
        "snacks": [
            {
                "name": "VV Puram Food Street / Third Wave Filter",
                "locality": "Basavanagudi / Church Street",
                "address": "Sajjan Rao Circle, VV Puram, Bengaluru",
                "description": "Warm akki rotti, bath masala, and rose-milk or single-origin pour-over coffee.",
                "cost_pp": 120,
                "range": "₹90–₹150 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration"],
                "lat": 12.9501,
                "lon": 77.5754,
            },
        ],
        "dinner": [
            {
                "name": "Bheema's or Koshy's Parade Cafe",
                "locality": "St. Marks Road",
                "address": "39, St. Marks Road, Shanthala Nagar, Bengaluru",
                "description": "1940s timber-panelled dining hall for pepper mutton, appam stew, or coastal curries.",
                "cost_pp": 380,
                "range": "₹320–₹460 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration", "Historical places"],
                "lat": 12.9749,
                "lon": 77.6012,
            },
            {
                "name": "Rameshwaram Cafe, Indiranagar",
                "locality": "Indiranagar",
                "address": "2984, 12th Main Road, HAL 2nd Stage, Indiranagar",
                "description": "Ghee podi idli, garlic roast dosa, and comforting filter kaapi under warm evening lights.",
                "cost_pp": 210,
                "range": "₹170–₹260 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration"],
                "lat": 12.9712,
                "lon": 77.6412,
            },
        ],
    },
    "udaipur": {
        "breakfast": [
            {
                "name": "Jheel's Ginger Coffee & Poha at Gangaur Ghat",
                "locality": "Old City",
                "address": "52, Gangaur Ghat Marg, Old City, Udaipur",
                "description": "Lakeside terrace breakfast of masala poha, crisp toast, and ginger-honey tea over Lake Pichola.",
                "cost_pp": 180,
                "range": "₹140–₹220 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration", "Nature"],
                "lat": 24.5792,
                "lon": 73.6818,
            },
        ],
        "attractions": [
            {
                "name": "City Palace Museum & Crystal Courtyard",
                "locality": "Old City",
                "address": "Old City, Udaipur",
                "description": "Towering Mewar marble-and-granite balconies with peacock mosaic courts overlooking Pichola.",
                "entry_pp": 300,
                "entry_free": False,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Historical places", "Cultural activities"],
                "lat": 24.5764,
                "lon": 73.6835,
            },
            {
                "name": "Bagore Ki Haveli & Gangaur Ghat",
                "locality": "Gangaur Ghat",
                "address": "Opposite Gangaur Ghat, Old City, Udaipur",
                "description": "18th-century waterfront haveli with stained-glass chambers, puppetry collections, and ghat steps.",
                "entry_pp": 60,
                "entry_free": False,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Historical places", "Cultural activities"],
                "lat": 24.5795,
                "lon": 73.6819,
            },
            {
                "name": "Ambrai Ghat & Fateh Sagar Lake Walk",
                "locality": "Hanuman Ghat / Fateh Sagar",
                "address": "Ambrai Road, Chandpole, Udaipur",
                "description": "Unobstructed marble promenade across the lake facing the illuminated City Palace silhouette.",
                "entry_pp": 10,
                "entry_free": False,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Nature", "Historical places"],
                "lat": 24.5784,
                "lon": 73.6795,
            },
        ],
        "lunch": [
            {
                "name": "Natraj Dining Hall, Bapu Bazaar",
                "locality": "Bapu Bazaar",
                "address": "22-24, City Station Road, Bapu Bazaar, Udaipur",
                "description": "Wholesome unlimited Rajasthani-Gujarati thali with dal baati, kadhi, and sweet churma.",
                "cost_pp": 280,
                "range": "₹250–₹320 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration"],
                "lat": 24.5788,
                "lon": 73.6941,
            },
        ],
        "evening": [
            {
                "name": "Hathi Pol Bazaar Miniature Art Walk",
                "locality": "Hathi Pol",
                "address": "Hathi Pol Bazaar, Old City, Udaipur",
                "description": "Pichwai miniature painters, hand-dyed Bandhani textiles, and brass bells in quiet old lanes.",
                "entry_pp": 0,
                "entry_free": True,
                "shopping_group": 160,
                "status": "VERIFIED",
                "tags": ["Shopping", "Cultural activities"],
                "lat": 24.5844,
                "lon": 73.6869,
            },
        ],
        "snacks": [
            {
                "name": "Fateh Sagar Kulhad Coffee & Paliwal Kachori",
                "locality": "Fateh Sagar Paal",
                "address": "Fateh Sagar Promenade, Udaipur",
                "description": "Spiced dal kachori and warm frothy kulhad coffee along the breezy lake embankment.",
                "cost_pp": 100,
                "range": "₹80–₹130 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration", "Nature"],
                "lat": 24.5994,
                "lon": 73.6736,
            },
        ],
        "dinner": [
            {
                "name": "Millets of Mewar, Hanuman Ghat",
                "locality": "Hanuman Ghat",
                "address": "Bhim Parmeshwar Marg, Near Hanuman Ghat, Udaipur",
                "description": "Stone-house courtyard serving bajra roti, ker sangri, and local organic Mewari thalis.",
                "cost_pp": 340,
                "range": "₹280–₹400 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration", "Cultural activities"],
                "lat": 24.5789,
                "lon": 73.6799,
            },
        ],
    },
    "pune": {
        "breakfast": [
            {
                "name": "Cafe Goodluck, Deccan Gymkhana",
                "locality": "Deccan Gymkhana",
                "address": "759/75, Goodluck Chowk, FC Road, Pune",
                "description": "1935 Irani institution famous for bun maska, Irani chai, and masala bhurji.",
                "cost_pp": 150,
                "range": "₹120–₹180 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration", "Historical places"],
                "lat": 18.5173,
                "lon": 73.8416,
            },
        ],
        "attractions": [
            {
                "name": "Shaniwar Wada & Vishrambaug Wada",
                "locality": "Kasba Peth",
                "address": "Shaniwar Peth, Pune",
                "description": "18th-century Peshwa fortified gateway, lotus fountains, and carved teak courtyards.",
                "entry_pp": 25,
                "entry_free": False,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Historical places", "Cultural activities"],
                "lat": 18.5195,
                "lon": 73.8553,
            },
            {
                "name": "Aga Khan Palace Gardens",
                "locality": "Kalyani Nagar",
                "address": "Nagar Road, Samrat Ashok Road, Pune",
                "description": "Italianate arches set inside tranquil 19-acre heritage lawns and Gandhi memorial rooms.",
                "entry_pp": 25,
                "entry_free": False,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Historical places", "Nature"],
                "lat": 18.5525,
                "lon": 73.9015,
            },
        ],
        "lunch": [
            {
                "name": "Vaishali, Fergusson College Road",
                "locality": "FC Road",
                "address": "1218/1, Fergusson College Road, Shivajinagar, Pune",
                "description": "Banyan-shaded courtyard for crisp Mysore masala dosa, SPDP chaat, and cold coffee.",
                "cost_pp": 240,
                "range": "₹200–₹290 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration"],
                "lat": 18.5215,
                "lon": 73.8412,
            },
        ],
        "evening": [
            {
                "name": "Tulsi Baug & Laxmi Road Craft Walk",
                "locality": "Budhwar Peth",
                "address": "Tulsi Baug, Laxmi Road, Pune",
                "description": "Heritage brassware shops, Kolhapuri chappals, and traditional Puneri lanes.",
                "entry_pp": 0,
                "entry_free": True,
                "shopping_group": 150,
                "status": "VERIFIED",
                "tags": ["Shopping", "Cultural activities"],
                "lat": 18.5146,
                "lon": 73.8559,
            },
        ],
        "snacks": [
            {
                "name": "Kayani Bakery & Garden Vada Pav",
                "locality": "Camp",
                "address": "6, Dr. Coyaji Road, Camp, Pune",
                "description": "Crisp Shrewsbury biscuits and hot saffron-spiced batata vada.",
                "cost_pp": 110,
                "range": "₹80–₹140 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration"],
                "lat": 18.5149,
                "lon": 73.8794,
            },
        ],
        "dinner": [
            {
                "name": "Shabree or Sukanta Maharashtrian Thali",
                "locality": "Deccan / FC Road",
                "address": "FC Road Lane, Deccan Gymkhana, Pune",
                "description": "Traditional Puneri thali with jowar bhakri, pithla, thecha, and warm puran poli.",
                "cost_pp": 340,
                "range": "₹290–₹400 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration", "Cultural activities"],
                "lat": 18.5228,
                "lon": 73.8412,
            },
        ],
    },
    "pondicherry": {
        "breakfast": [
            {
                "name": "Baker Street & Coromandel Cafe, White Town",
                "locality": "White Town",
                "address": "123, Bussy Street / Romain Rolland St, White Town, Puducherry",
                "description": "Butter croissants, filter coffee, and sunlit French-quarter courtyard breakfast.",
                "cost_pp": 220,
                "range": "₹180–₹270 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration", "Cultural activities"],
                "lat": 11.9317,
                "lon": 79.8336,
            },
            {
                "name": "Surguru Spot, Mission Street",
                "locality": "Heritage Town",
                "address": "104, Sardar Vallabhbhai Patel Salai, Puducherry",
                "description": "Crisp South Indian ghee pongal, mini idli sambar, and brass-tumbler kaapi.",
                "cost_pp": 130,
                "range": "₹100–₹160 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration"],
                "lat": 11.9369,
                "lon": 79.8297,
            },
        ],
        "attractions": [
            {
                "name": "White Town Boulevard & Bharathi Park",
                "locality": "White Town",
                "address": "Rue Romain Rolland & Bharathi Park, Puducherry",
                "description": "Ochre colonial villas, bougainvillea-draped walls, and shaded Aayi Mandapam lawns.",
                "entry_pp": 0,
                "entry_free": True,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Historical places", "Nature", "Cultural activities"],
                "lat": 11.9344,
                "lon": 79.8330,
            },
            {
                "name": "Pondicherry Museum & Promenade Walk",
                "locality": "White Town",
                "address": "1, St. Louis Street, White Town, Puducherry",
                "description": "Arikamedu Roman amphorae, Chola bronzes, and sea-breeze walk along Goubert Avenue.",
                "entry_pp": 10,
                "entry_free": False,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Historical places", "Cultural activities"],
                "lat": 11.9338,
                "lon": 79.8342,
            },
        ],
        "lunch": [
            {
                "name": "Villa Shanti Courtyard Kitchen",
                "locality": "White Town",
                "address": "14, Suffren Street, White Town, Puducherry",
                "description": "Franco-Tamil coastal curries, grilled catch, and serene courtyard shade.",
                "cost_pp": 380,
                "range": "₹320–₹460 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration", "Cultural activities"],
                "lat": 11.9325,
                "lon": 79.8325,
            },
            {
                "name": "Surguru Heritage Meals, Mission Street",
                "locality": "Mission Street",
                "address": "Mission Street, Heritage Town, Puducherry",
                "description": "Wholesome Tamil Nadu full meals with kootu, poriyal, appalam, and payasam.",
                "cost_pp": 180,
                "range": "₹150–₹220 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration"],
                "lat": 11.9369,
                "lon": 79.8297,
            },
        ],
        "evening": [
            {
                "name": "Goubert Market & Promenade Beach Sunset",
                "locality": "Promenade Beach",
                "address": "Goubert Avenue, White Town, Puducherry",
                "description": "Artisanal handmade paper, incense studios, and vehicle-free evening stroll along the Bay of Bengal.",
                "entry_pp": 0,
                "entry_free": True,
                "shopping_group": 160,
                "status": "VERIFIED",
                "tags": ["Shopping", "Nature", "Entertainment"],
                "lat": 11.9324,
                "lon": 79.8358,
            },
        ],
        "snacks": [
            {
                "name": "GMT Gelato & Promenade Sundal Cart",
                "locality": "Goubert Avenue",
                "address": "Beach Road, White Town, Puducherry",
                "description": "Handcrafted dark-chocolate gelato paired with warm spiced beach sundal.",
                "cost_pp": 120,
                "range": "₹90–₹150 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration"],
                "lat": 11.9332,
                "lon": 79.8352,
            },
        ],
        "dinner": [
            {
                "name": "Carte Blanche / Le Dupleix Courtyard",
                "locality": "White Town",
                "address": "5, Rue de la Caserne, White Town, Puducherry",
                "description": "Lantern-lit Creole-Tamil dinner with pepper prawn curry, appam, and fresh lime.",
                "cost_pp": 360,
                "range": "₹300–₹440 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration", "Entertainment"],
                "lat": 11.9315,
                "lon": 79.8339,
            },
        ],
    },
    "kolkata": {
        "breakfast": [
            {
                "name": "Flurys Tearoom, Park Street",
                "locality": "Park Street",
                "address": "18, Park Street, Taltala, Kolkata",
                "description": "1927 heritage tearoom for buttered toast, rum balls, masala omelette, and Darjeeling first-flush.",
                "cost_pp": 240,
                "range": "₹200–₹300 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration", "Historical places"],
                "lat": 22.5529,
                "lon": 88.3523,
            },
            {
                "name": "Maharani Chai & Kachori, Deshapriya Park",
                "locality": "Ballygunge",
                "address": "173A, Sarat Bose Road, Kolkata",
                "description": "Flaky hing kachori with aloo dum and steaming clay-bhar masala chai.",
                "cost_pp": 90,
                "range": "₹70–₹120 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration"],
                "lat": 22.5198,
                "lon": 88.3521,
            },
        ],
        "attractions": [
            {
                "name": "Indian Museum & Park Street Heritage Walk",
                "locality": "Chowringhee",
                "address": "27, Jawaharlal Nehru Road, Park Street Area, Kolkata",
                "description": "India's oldest museum (1814) with Ashokan capitals, Bharhut stupa railings, and fossil galleries.",
                "entry_pp": 75,
                "entry_free": False,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Historical places", "Cultural activities"],
                "lat": 22.5579,
                "lon": 88.3511,
            },
            {
                "name": "Victoria Memorial Gardens & Marble Hall",
                "locality": "Maidan",
                "address": "Victoria Memorial Hall, 1, Queens Way, Maidan, Kolkata",
                "description": "Makrana marble dome set across 64 acres of Maidan lawns and historic Calcutta galleries.",
                "entry_pp": 50,
                "entry_free": False,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Historical places", "Nature", "Cultural activities"],
                "lat": 22.5448,
                "lon": 88.3426,
            },
            {
                "name": "Prinsep Ghat Hooghly Riverfront",
                "locality": "Strand Road",
                "address": "Fort William, Hastings, Strand Road, Kolkata",
                "description": "Palladian riverfront pavilion overlooking Vidyasagar Setu and evening wooden ferries.",
                "entry_pp": 0,
                "entry_free": True,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Nature", "Historical places"],
                "lat": 22.5567,
                "lon": 88.3315,
            },
        ],
        "lunch": [
            {
                "name": "6 Ballygunge Place / Kewpie's Kitchen",
                "locality": "Ballygunge / Elgin",
                "address": "2, Elgin Lane, Sreepally, Bhowanipore, Kolkata",
                "description": "Terracotta-thali Bengali lunch with shukto, chingri malai curry, luchis, and mishti doi.",
                "cost_pp": 380,
                "range": "₹320–₹460 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration", "Cultural activities"],
                "lat": 22.5369,
                "lon": 88.3502,
            },
            {
                "name": "Indian Coffee House, College Street",
                "locality": "College Street",
                "address": "15, Bankim Chatterjee Street, College Street, Kolkata",
                "description": "High-ceilinged adda hall serving mutton kobiraji cutlet, chicken sandwich, and black coffee.",
                "cost_pp": 170,
                "range": "₹140–₹210 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration", "Historical places"],
                "lat": 22.5745,
                "lon": 88.3635,
            },
        ],
        "evening": [
            {
                "name": "College Street Boi Para & New Market Walk",
                "locality": "College Street / Esplanade",
                "address": "College Street & Lindsay Street, Kolkata",
                "description": "Asia's largest secondhand book market followed by 1874 Gothic New Market tea & craft stalls.",
                "entry_pp": 0,
                "entry_free": True,
                "shopping_group": 180,
                "status": "VERIFIED",
                "tags": ["Shopping", "Cultural activities"],
                "lat": 22.5605,
                "lon": 88.3524,
            },
        ],
        "snacks": [
            {
                "name": "Paramount Sherbet & Kusum Kathi Roll",
                "locality": "College Street / Park Street",
                "address": "1/1/1D, Bankim Chatterjee St / 21 Park Street, Kolkata",
                "description": "1918 green-mango dab sherbet and double-egg chicken kathi roll on flaky paratha.",
                "cost_pp": 120,
                "range": "₹90–₹150 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration"],
                "lat": 22.5535,
                "lon": 88.3518,
            },
        ],
        "dinner": [
            {
                "name": "Peter Cat / Mocambo, Park Street",
                "locality": "Park Street",
                "address": "18A, Park Street, Taltala, Kolkata",
                "description": "Mid-century booths serving iconic Chelo Kebab or baked devilled crab under warm neon.",
                "cost_pp": 440,
                "range": "₹380–₹520 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration", "Entertainment"],
                "lat": 22.5535,
                "lon": 88.3521,
            },
        ],
    },
    "hyderabad": {
        "breakfast": [
            {
                "name": "Nimrah Cafe & Irani Chai, Charminar",
                "locality": "Charminar",
                "address": "Beside Charminar, Laad Bazaar Road, Old City, Hyderabad",
                "description": "Steaming Irani chai, warm Osmania biscuits, and bun maska facing the four minarets.",
                "cost_pp": 110,
                "range": "₹85–₹140 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration", "Historical places"],
                "lat": 17.3614,
                "lon": 78.4744,
            },
        ],
        "attractions": [
            {
                "name": "Charminar & Chowmahalla Palace",
                "locality": "Old City",
                "address": "Khilwat, Motigalli, Old City, Hyderabad",
                "description": "1591 Qutb Shahi arches and Nizam's Belgian-chandelier Durbar Hall courtyards.",
                "entry_pp": 85,
                "entry_free": False,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Historical places", "Cultural activities"],
                "lat": 17.3578,
                "lon": 78.4717,
            },
            {
                "name": "Golconda Fort Citadel Climb",
                "locality": "Golconda",
                "address": "Khair Complex, Ibrahim Bagh, Hyderabad",
                "description": "Acoustic diamond-fortress gateways, royal pavilions, and sunset views from Bala Hisar.",
                "entry_pp": 25,
                "entry_free": False,
                "activity_pp": 0,
                "status": "VERIFIED",
                "tags": ["Historical places", "Adventure", "Nature"],
                "lat": 17.3833,
                "lon": 78.4011,
            },
        ],
        "lunch": [
            {
                "name": "Hotel Shadab, High Court Road",
                "locality": "Ghansi Bazaar",
                "address": "21-1-140-144, Near High Court, Madina Circle, Hyderabad",
                "description": "Saffron-layered Hyderabadi dum biryani, mirchi ka salan, and double ka meetha.",
                "cost_pp": 320,
                "range": "₹270–₹380 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration"],
                "lat": 17.3679,
                "lon": 78.4746,
            },
        ],
        "evening": [
            {
                "name": "Laad Bazaar & Pearl Quarter Walk",
                "locality": "Charminar",
                "address": "Laad Bazaar Lane, Old City, Hyderabad",
                "description": "Stone-studded lac bangles, attar perfumers, and Deccani brassware alleys.",
                "entry_pp": 0,
                "entry_free": True,
                "shopping_group": 180,
                "status": "VERIFIED",
                "tags": ["Shopping", "Cultural activities"],
                "lat": 17.3611,
                "lon": 78.4730,
            },
        ],
        "snacks": [
            {
                "name": "Milan Juice Centre & Lukhmi Stall",
                "locality": "Charminar",
                "address": "Pathergatti Road, Charminar, Hyderabad",
                "description": "Crisp square minced-pastry lukhmi and chilled mulberry malai cream.",
                "cost_pp": 110,
                "range": "₹90–₹140 / person",
                "status": "VERIFIED",
                "tags": ["Food exploration"],
                "lat": 17.3631,
                "lon": 78.4742,
            },
        ],
        "dinner": [
            {
                "name": "Banjara Hills / Jubilee Hills Courtyard Kitchen",
                "locality": "Banjara Hills",
                "address": "Road No. 12, Banjara Hills, Hyderabad",
                "description": "Evening haleem/baghara baingan platters and charcoal kebabs under banyan trees.",
                "cost_pp": 360,
                "range": "₹300–₹430 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration", "Entertainment"],
                "lat": 17.4156,
                "lon": 78.4347,
            },
        ],
    },
}


def _normalize_city_key(city: str) -> str:
    c = city.strip().lower()
    if "delhi" in c or "ncr" in c:
        return "delhi"
    if "jaipur" in c:
        return "jaipur"
    if "mumbai" in c or "bombay" in c:
        return "mumbai"
    if "bengaluru" in c or "bangalore" in c:
        return "bengaluru"
    if "udaipur" in c:
        return "udaipur"
    if "pune" in c:
        return "pune"
    if "pondicherry" in c or "puducherry" in c:
        return "pondicherry"
    if "kolkata" in c or "calcutta" in c:
        return "kolkata"
    if "hyderabad" in c:
        return "hyderabad"
    return c


def _build_generic_city_catalog(city: str, dest: str) -> Dict[str, List[Dict[str, Any]]]:
    """Generate realistic, structurally honest Indian day-trip template for cities outside the curated dictionary."""
    area = dest or f"Old Quarter, {city}"
    return {
        "breakfast": [
            {
                "name": f"Heritage Morning Tiffin & Chai House, {area}",
                "locality": area,
                "address": f"Main Market Chowk, {area}, {city}",
                "description": f"Local morning tiffin—fresh steamed idli/poha, spiced chutney, and brass-tumbler masala chai in {city}.",
                "cost_pp": 140,
                "range": "₹110–₹180 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration"],
                "lat": None,
                "lon": None,
            }
        ],
        "attractions": [
            {
                "name": f"{city.title()} Heritage Museum & Old Fort Precinct",
                "locality": area,
                "address": f"Heritage Quarter, {area}, {city}",
                "description": f"Architectural walk through {city}'s historic limestone gateways, regional museum galleries, and shaded courtyard.",
                "entry_pp": 40,
                "entry_free": False,
                "activity_pp": 0,
                "status": "ESTIMATED",
                "tags": ["Historical places", "Cultural activities"],
                "lat": None,
                "lon": None,
            },
            {
                "name": f"{city.title()} Botanical Gardens & Riverfront Walk",
                "locality": f"Central {city}",
                "address": f"Central Park Road, {city}",
                "description": f"Shaded morning-to-afternoon stroll through {city}'s public botanical park and promenade.",
                "entry_pp": 0,
                "entry_free": True,
                "activity_pp": 0,
                "status": "ESTIMATED",
                "tags": ["Nature", "Sports"],
                "lat": None,
                "lon": None,
            },
        ],
        "lunch": [
            {
                "name": f"Regional Thali & Courtyard Kitchen, {area}",
                "locality": area,
                "address": f"Station & Bazaar Road, {city}",
                "description": f"Seasonal regional thali featuring local lentils, hand-rolled rotis, and buttermilk.",
                "cost_pp": 260,
                "range": "₹220–₹320 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration"],
                "lat": None,
                "lon": None,
            }
        ],
        "evening": [
            {
                "name": f"{city.title()} Handloom & Spice Bazaar",
                "locality": f"Old Bazaar, {city}",
                "address": f"Main Bazaar Street, {city}",
                "description": "Late-afternoon exploration of regional textiles, brass craft, and local spice merchants.",
                "entry_pp": 0,
                "entry_free": True,
                "shopping_group": 150,
                "status": "ESTIMATED",
                "tags": ["Shopping", "Cultural activities"],
                "lat": None,
                "lon": None,
            }
        ],
        "snacks": [
            {
                "name": f"Evening Chaat & Kulhad Chai Stall, {area}",
                "locality": area,
                "address": f"Bazaar Chowk, {city}",
                "description": "Crisp local street chaat, roasted peanuts, and evening cardamom chai.",
                "cost_pp": 90,
                "range": "₹70–₹120 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration"],
                "lat": None,
                "lon": None,
            }
        ],
        "dinner": [
            {
                "name": f"Courtyard Heritage Dining Room, {city.title()}",
                "locality": f"Central {city}",
                "address": f"Civil Lines, {city}",
                "description": "Slow-cooked evening curries, charcoal breads, and quiet courtyard hospitality.",
                "cost_pp": 320,
                "range": "₹260–₹390 / person",
                "status": "ESTIMATED",
                "tags": ["Food exploration"],
                "lat": None,
                "lon": None,
            }
        ],
    }


def _score_candidate(item: Dict[str, Any], interests: List[str], budget_per_person: float, dest_hint: str) -> float:
    score = 0.0
    tags = set(item.get("tags", []))
    for interest in interests:
        if interest in tags:
            score += 3.0
    if dest_hint and dest_hint.lower() in (item.get("locality", "") + " " + item.get("name", "")).lower():
        score += 2.5
    cost = item.get("cost_pp", 0) + item.get("entry_pp", 0) + item.get("activity_pp", 0)
    # Prefer budget-aligned choices when budget per person is tight
    if budget_per_person < 900:
        score -= cost * 0.015
    elif budget_per_person > 1800:
        score += 0.2
    return score


def _compute_time_slots(start_time: str, count: int) -> List[str]:
    try:
        hh, mm = [int(x) for x in (start_time or "08:30").split(":")]
    except Exception:
        hh, mm = 8, 30
    cur = hh * 60 + mm
    durations = [60, 105, 90, 75, 90, 45, 75] if count >= 7 else ([60, 100, 75, 60, 75] if count == 5 else [55, 95, 70, 60])
    gaps = [20, 20, 20, 25, 15, 25, 20]
    slots = []
    for i in range(count):
        dur = durations[i] if i < len(durations) else 75
        end = cur + dur
        slots.append(f"{cur // 60:02d}:{cur % 60:02d} – {end // 60:02d}:{end % 60:02d}")
        cur = end + (gaps[i] if i < len(gaps) else 20)
    return slots


def _build_deterministic_raw_stops(req: TripRequest) -> List[Dict[str, Any]]:
    city_key = _normalize_city_key(req.city)
    dest = req.starting_area if req.explore_nearby or not req.destination_area else req.destination_area
    catalog = CITY_CATALOG.get(city_key) or _build_generic_city_catalog(req.city, dest)

    per_person_budget = req.total_budget / max(1, req.group_size)
    interests = req.interests or ["Food exploration", "Historical places"]

    def pick_best(pool: List[Dict[str, Any]], exclude: Optional[set] = None) -> Dict[str, Any]:
        exclude = exclude or set()
        avail = [x for x in pool if x["name"] not in exclude] or pool
        ranked = sorted(avail, key=lambda x: _score_candidate(x, interests, per_person_budget, dest), reverse=True)
        seed = req.variation_seed or 0
        if seed > 0 and len(ranked) > 1:
            return ranked[seed % len(ranked)]
        return ranked[0]

    chosen_names: set = set()
    b_item = pick_best(catalog["breakfast"], chosen_names)
    chosen_names.add(b_item["name"])

    a1_item = pick_best(catalog["attractions"], chosen_names)
    chosen_names.add(a1_item["name"])

    a2_item = pick_best(catalog["attractions"], chosen_names)
    chosen_names.add(a2_item["name"])

    l_item = pick_best(catalog["lunch"], chosen_names)
    chosen_names.add(l_item["name"])

    e_item = pick_best(catalog["evening"], chosen_names)
    chosen_names.add(e_item["name"])

    s_item = pick_best(catalog["snacks"], chosen_names)
    chosen_names.add(s_item["name"])

    d_item = pick_best(catalog["dinner"], chosen_names)
    chosen_names.add(d_item["name"])

    if req.duration_type == "half_day" or (req.duration_type == "custom" and (req.custom_hours or 10) <= 5.5):
        seq = [
            ("Morning", "Breakfast", b_item),
            ("Morning", "Attraction", a1_item),
            ("Afternoon", "Lunch", l_item),
            ("Afternoon", "Bazaar & Craft", e_item),
        ]
    elif req.duration_type == "custom" and (req.custom_hours or 10) <= 8.5:
        seq = [
            ("Morning", "Breakfast", b_item),
            ("Morning", "Attraction", a1_item),
            ("Afternoon", "Lunch", l_item),
            ("Evening", "Bazaar & Craft", e_item),
            ("Night", "Dinner", d_item),
        ]
    else:
        seq = [
            ("Morning", "Breakfast", b_item),
            ("Morning", "Attraction", a1_item),
            ("Afternoon", "Attraction", a2_item),
            ("Afternoon", "Lunch", l_item),
            ("Evening", "Bazaar & Craft", e_item),
            ("Evening", "Snacks", s_item),
            ("Night", "Dinner", d_item),
        ]

    slots = _compute_time_slots(req.start_time or "08:30", len(seq))
    raw_stops: List[Dict[str, Any]] = []
    for idx, ((phase, category, item), slot) in enumerate(zip(seq, slots), start=1):
        is_food = category in {"Breakfast", "Lunch", "Dinner", "Snacks"}
        raw_stops.append(
            {
                "order": idx,
                "phase": phase,
                "time_slot": slot,
                "name": item["name"],
                "category": category,
                "locality": item["locality"],
                "address": item["address"],
                "description": item["description"],
                "visit_duration_min": 55 if is_food else 90,
                "entry_cost_per_person": float(item.get("entry_pp", 0)),
                "entry_is_free": bool(item.get("entry_free", False)) and not is_food and float(item.get("entry_pp", 0)) == 0,
                "food_cost_per_person": float(item.get("cost_pp", 0)) if is_food else 0.0,
                "activity_cost_per_person": float(item.get("activity_pp", 0)),
                "shopping_allowance_group": float(item.get("shopping_group", 0)),
                "cost_range_display": item.get("range"),
                "verification_status": item.get("status", "ESTIMATED"),
                "lat": item.get("lat"),
                "lon": item.get("lon"),
            }
        )
    return raw_stops


async def _call_llm_json(prompt: str) -> Optional[Dict[str, Any]]:
    """Invoke configured LLM provider (Gemini, OpenAI, OpenRouter, or Anthropic) if LLM_API_KEY is present."""
    api_key = os.getenv("LLM_API_KEY", "").strip()
    if not api_key:
        return None

    provider = os.getenv("LLM_PROVIDER", "gemini").strip().lower()
    base_url = os.getenv("LLM_BASE_URL", "").strip().rstrip("/")
    model = os.getenv("LLM_MODEL", "gemini-2.5-flash").strip()

    try:
        async with httpx.AsyncClient(timeout=28.0) as client:
            if provider == "gemini" and not base_url:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                payload = {
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {"responseMimeType": "application/json", "temperature": 0.4},
                }
                resp = await client.post(url, json=payload)
                if resp.status_code == 200:
                    text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                    return json.loads(text)
            elif provider in ("openai", "openrouter") or base_url:
                endpoint = (
                    f"{base_url}/chat/completions"
                    if base_url
                    else (
                        "https://openrouter.ai/api/v1/chat/completions"
                        if provider == "openrouter"
                        else "https://api.openai.com/v1/chat/completions"
                    )
                )
                resp = await client.post(
                    endpoint,
                    headers={"Authorization": f"Bearer {api_key}"},
                    json={
                        "model": model or "gpt-4o-mini",
                        "response_format": {"type": "json_object"},
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0.4,
                    },
                )
                if resp.status_code == 200:
                    text = resp.json()["choices"][0]["message"]["content"]
                    return json.loads(text)
            elif provider == "anthropic":
                resp = await client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={"x-api-key": api_key, "anthropic-version": "2023-06-01"},
                    json={
                        "model": model or "claude-3-5-sonnet-latest",
                        "max_tokens": 2500,
                        "messages": [{"role": "user", "content": prompt}],
                    },
                )
                if resp.status_code == 200:
                    text = resp.json()["content"][0]["text"]
                    m = re.search(r"\{.*\}", text, re.DOTALL)
                    if m:
                        return json.loads(m.group(0))
    except Exception:
        return None
    return None


def _build_llm_prompt(req: TripRequest) -> str:
    dest = req.starting_area if req.explore_nearby or not req.destination_area else req.destination_area
    stop_count = 4 if req.duration_type == "half_day" else (5 if req.duration_type == "custom" and (req.custom_hours or 10) <= 8 else 7)
    return f"""You are SAFAR, an expert Indian city day-trip planner.
Plan a realistic {req.duration_type} itinerary ({stop_count} stops) in {req.city}, India.
- Starting locality: {req.starting_area}
- Preferred destination area: {dest} (explore_nearby={req.explore_nearby})
- Total Group Budget: ₹{req.total_budget} for {req.group_size} person(s) (₹{round(req.total_budget / req.group_size)}/person)
- Interests: {', '.join(req.interests)}
- Allowed transit modes: {', '.join(req.transit_preferences)}
- Start time: {req.start_time or '08:30'}
{f"- Creative variation seed: {req.variation_seed} (pick fresh alternative venues compared to obvious defaults)" if req.variation_seed else ""}

STRICT RULES:
1. Only suggest real, named Indian places, restaurants, cafes, monuments, parks, and markets in {req.city}.
2. NEVER output 0 cost for meals (Breakfast, Lunch, Dinner, Snacks) or paid tickets. Only genuinely free public parks/streets/free monuments may have entry_cost_per_person=0 with entry_is_free=true.
3. Mark each stop's verification_status as "VERIFIED" only for standard fixed public fees/iconic staples, otherwise "ESTIMATED" with a realistic cost_range_display like "₹220–₹320 / person".
4. Sequence stops geographically to avoid crisscrossing {req.city}.

Return strictly valid JSON with keys:
{{
  "title": "Short editorial trip title",
  "stops": [
    {{
      "order": 1,
      "phase": "Morning|Afternoon|Evening|Night",
      "time_slot": "08:30 – 09:30",
      "name": "Exact place name",
      "category": "Breakfast|Attraction|Lunch|Bazaar & Craft|Snacks|Dinner|Entertainment|Nature|Shopping",
      "locality": "Neighborhood",
      "address": "Street address in {req.city}",
      "description": "1-2 concise editorial sentences",
      "visit_duration_min": 60,
      "entry_cost_per_person": 0,
      "entry_is_free": false,
      "food_cost_per_person": 180,
      "activity_cost_per_person": 0,
      "shopping_allowance_group": 0,
      "cost_range_display": "₹150–₹220 / person",
      "verification_status": "ESTIMATED"
    }}
  ]
}}"""


def _sanitize_stop_costs(raw: Dict[str, Any], group_size: int) -> Dict[str, Any]:
    """Enforce strict anti-hallucination rules: never allow ₹0 for meals or paid venues."""
    cat = raw.get("category", "Attraction")
    name_lower = (raw.get("name", "") + " " + cat).lower()

    entry_pp = max(0.0, float(raw.get("entry_cost_per_person") or 0.0))
    food_pp = max(0.0, float(raw.get("food_cost_per_person") or 0.0))
    act_pp = max(0.0, float(raw.get("activity_cost_per_person") or 0.0))
    shop_grp = max(0.0, float(raw.get("shopping_allowance_group") or 0.0))
    status = raw.get("verification_status", "ESTIMATED")
    if status not in ("VERIFIED", "ESTIMATED"):
        status = "ESTIMATED"

    # Rule: Never ₹0 for meals
    if cat in {"Breakfast", "Lunch", "Dinner", "Snacks"} and food_pp <= 0:
        defaults = {"Breakfast": 150.0, "Snacks": 100.0, "Lunch": 260.0, "Dinner": 320.0}
        food_pp = defaults[cat]
        status = "ESTIMATED"
        raw["cost_range_display"] = f"₹{int(food_pp * 0.85)}–₹{int(food_pp * 1.2)} / person"

    # Rule: Gaming / Arcade / Paid entertainment must never silently be ₹0
    if cat in {"Gaming", "Entertainment"} and act_pp <= 0 and entry_pp <= 0 and "walk" not in name_lower and "garden" not in name_lower and "beach" not in name_lower:
        act_pp = 350.0
        status = "ESTIMATED"

    # Determine genuine free-entry status only for public free spaces
    free_keywords = ("garden", "park", "bazaar", "market", "beach", "ghat", "drive", "gate", "square", "circle", "street", "walk", "temple", "library", "promenade")
    is_public_free = any(k in name_lower for k in free_keywords)
    entry_is_free = bool(entry_pp == 0 and cat not in {"Breakfast", "Lunch", "Dinner", "Snacks"} and act_pp == 0 and is_public_free)

    # If paid monument/museum had 0 accidentally from LLM without free keyword
    if cat == "Attraction" and entry_pp == 0 and not is_public_free and act_pp == 0:
        entry_pp = 40.0
        status = "ESTIMATED"

    if food_pp > 0 and not raw.get("cost_range_display") and status == "ESTIMATED":
        raw["cost_range_display"] = f"₹{int(food_pp * 0.85)}–₹{int(food_pp * 1.15)} / person"

    return {
        **raw,
        "entry_cost_per_person": round(entry_pp, 2),
        "entry_cost_group": round(entry_pp * group_size, 2),
        "entry_is_free": entry_is_free,
        "food_cost_per_person": round(food_pp, 2),
        "food_cost_group": round(food_pp * group_size, 2),
        "activity_cost_per_person": round(act_pp, 2),
        "activity_cost_group": round(act_pp * group_size, 2),
        "shopping_allowance_group": round(shop_grp, 2),
        "verification_status": status,
        "image_url": raw.get("image_url") or CATEGORY_IMAGES.get(cat, "/images/stage2-haveli.jpg"),
    }


def compute_budget_breakdown(stops: List[ItineraryStop], return_journey: ReturnJourney, total_budget: float, group_size: int) -> BudgetBreakdown:
    b = BudgetBreakdown(total_budget=round(total_budget, 2))
    for st in stops:
        if st.category == "Breakfast":
            b.breakfast += st.food_cost_group
        elif st.category == "Lunch":
            b.lunch += st.food_cost_group
        elif st.category == "Dinner":
            b.dinner += st.food_cost_group
        elif st.category == "Snacks":
            b.snacks += st.food_cost_group
        else:
            b.breakfast += 0
            if st.food_cost_group > 0:
                b.snacks += st.food_cost_group

        b.entry_tickets += st.entry_cost_group
        b.activity_charges += st.activity_cost_group
        b.shopping_allowance += st.shopping_allowance_group
        b.total_transportation += st.transit_from_prev.fare_group_inr

    b.total_transportation += return_journey.fare_group_inr

    b.breakfast = round(b.breakfast, 2)
    b.lunch = round(b.lunch, 2)
    b.dinner = round(b.dinner, 2)
    b.snacks = round(b.snacks, 2)
    b.entry_tickets = round(b.entry_tickets, 2)
    b.activity_charges = round(b.activity_charges, 2)
    b.shopping_allowance = round(b.shopping_allowance, 2)
    b.total_transportation = round(b.total_transportation, 2)

    total_exp = round(
        b.breakfast + b.lunch + b.dinner + b.snacks + b.entry_tickets + b.activity_charges + b.shopping_allowance + b.total_transportation,
        2,
    )
    b.total_estimated_expenses = total_exp
    b.total_group_cost = total_exp
    b.cost_per_person = round(total_exp / max(1, group_size), 2)
    b.budget_remaining = round(total_budget - total_exp, 2)
    b.is_over_budget = total_exp > total_budget
    b.overage_amount = round(max(0.0, total_exp - total_budget), 2)
    return b


def build_cheaper_alternatives(stops: List[ItineraryStop], return_journey: ReturnJourney, req: TripRequest, budget: BudgetBreakdown) -> List[CheaperAlternative]:
    alts: List[CheaperAlternative] = []
    # 1. Dining swap savings estimate
    dining_stops = [s for s in stops if s.category in {"Breakfast", "Lunch", "Dinner"}]
    dining_spend = sum(s.food_cost_group for s in dining_stops)
    if dining_spend > 260 * req.group_size:
        est_save = round(dining_spend * 0.30, 0)
        if est_save >= 40:
            alts.append(
                CheaperAlternative(
                    id="alt-dining",
                    title="Swap to Heritage Local Eateries",
                    description="Replace pricier sit-down dining stops with verified local tiffin halls, state bhavans, or heritage street kitchens.",
                    estimated_savings_inr=est_save,
                    action_type="cheaper_dining",
                )
            )

    # 2. Transit savings estimate
    cab_auto_spend = sum(
        s.transit_from_prev.fare_group_inr for s in stops if s.transit_from_prev.mode in {"Cab", "Auto-rickshaw"}
    ) + (return_journey.fare_group_inr if return_journey.mode in {"Cab", "Auto-rickshaw"} else 0)
    if cab_auto_spend > 80:
        has_metro = city_has_metro(req.city)
        target_label = "Metro & Bus" if has_metro else "Shared Bus & Short Walks"
        alts.append(
            CheaperAlternative(
                id="alt-transit",
                title=f"Switch Long Legs to {target_label}",
                description=f"Shift cab/auto legs to {target_label} (plus walking where distance <= 2.0 km).",
                estimated_savings_inr=round(cab_auto_spend * 0.55, 0),
                action_type="cheaper_transit",
            )
        )

    # 3. Paid activity / shopping rescue
    paid_stops = sorted(
        stops,
        key=lambda s: s.entry_cost_group + s.activity_cost_group + s.shopping_allowance_group,
        reverse=True,
    )
    if paid_stops:
        top = paid_stops[0]
        top_cost = top.entry_cost_group + top.activity_cost_group + top.shopping_allowance_group
        if top_cost >= 80:
            alts.append(
                CheaperAlternative(
                    id="alt-stop",
                    title=f"Replace {top.name} with Free Heritage Walk",
                    description="Swap the highest-ticket stop or shopping allowance for an uncharged public garden, promenade, or architectural precinct.",
                    estimated_savings_inr=round(top_cost * 0.85, 0),
                    action_type="swap_paid_stop",
                    target_stop_order=top.order,
                )
            )
    return alts


async def _verify_and_finalize_itinerary(
    trip_id: str,
    title: str,
    raw_stops: List[Dict[str, Any]],
    req: TripRequest,
    generation_source: str,
    is_favorite: bool = False,
    created_at: Optional[str] = None,
    user_id: Optional[str] = None,
) -> ItineraryResponse:
    dest = req.starting_area if req.explore_nearby or not req.destination_area else req.destination_area
    start_lat, start_lon, start_disp = await geocode_place(req.starting_area, req.city)
    start_coords = {"lat": start_lat, "lon": start_lon, "label": f"{req.starting_area}, {req.city}"}

    planner_notes: List[str] = []
    if not city_has_metro(req.city) and "Metro" in req.transit_preferences:
        planner_notes.append(f"Metro is not operational in {req.city}; SAFAR automatically routed legs via feasible surface transport.")

    stops: List[ItineraryStop] = []
    prev_lat, prev_lon = start_lat, start_lon

    for idx, raw in enumerate(raw_stops, start=1):
        clean = _sanitize_stop_costs(raw, req.group_size)
        clean["order"] = idx
        lat, lon, _ = await geocode_place(
            clean["name"],
            req.city,
            fallback_lat=clean.get("lat"),
            fallback_lon=clean.get("lon"),
        )
        leg_dict = compute_transit_leg(
            prev_lat,
            prev_lon,
            lat,
            lon,
            req.city,
            req.group_size,
            req.transit_preferences,
            preferred_hint=raw.get("preferred_mode"),
        )
        if leg_dict.get("feasibility_note") and leg_dict["feasibility_note"] not in planner_notes:
            planner_notes.append(str(leg_dict["feasibility_note"]))

        stop = ItineraryStop(
            order=idx,
            phase=clean.get("phase", "Morning"),
            time_slot=clean.get("time_slot", "09:00 – 10:00"),
            name=clean["name"],
            category=clean.get("category", "Attraction"),
            locality=clean.get("locality", dest),
            address=clean.get("address", f"{clean.get('locality', dest)}, {req.city}"),
            description=clean.get("description", ""),
            visit_duration_min=int(clean.get("visit_duration_min", 60)),
            entry_cost_per_person=clean["entry_cost_per_person"],
            entry_cost_group=clean["entry_cost_group"],
            entry_is_free=clean["entry_is_free"],
            food_cost_per_person=clean["food_cost_per_person"],
            food_cost_group=clean["food_cost_group"],
            activity_cost_per_person=clean["activity_cost_per_person"],
            activity_cost_group=clean["activity_cost_group"],
            shopping_allowance_group=clean["shopping_allowance_group"],
            cost_range_display=clean.get("cost_range_display"),
            verification_status=clean["verification_status"],
            lat=lat,
            lon=lon,
            image_url=clean["image_url"],
            transit_from_prev=TransitLeg(**leg_dict),
        )
        stops.append(stop)
        prev_lat, prev_lon = lat, lon

    last_stop = stops[-1]
    ret_dict = compute_transit_leg(
        last_stop.lat,
        last_stop.lon,
        start_lat,
        start_lon,
        req.city,
        req.group_size,
        req.transit_preferences,
    )
    return_journey = ReturnJourney(
        from_place=last_stop.name,
        to_locality=f"{req.starting_area}, {req.city}",
        mode=str(ret_dict["mode"]),
        distance_km=float(ret_dict["distance_km"]),
        duration_min=int(ret_dict["duration_min"]),
        fare_group_inr=float(ret_dict["fare_group_inr"]),
        fare_per_person_inr=float(ret_dict["fare_per_person_inr"]),
        verification_status=str(ret_dict["verification_status"]),  # type: ignore[arg-type]
        feasibility_note=ret_dict.get("feasibility_note"),  # type: ignore[arg-type]
    )

    budget = compute_budget_breakdown(stops, return_journey, req.total_budget, req.group_size)
    if budget.is_over_budget:
        planner_notes.append(
            f"Estimated total (₹{int(budget.total_estimated_expenses):,}) exceeds your ₹{int(req.total_budget):,} budget by ₹{int(budget.overage_amount):,}. Use one-click Budget Rescue options below."
        )

    alternatives = build_cheaper_alternatives(stops, return_journey, req, budget)
    dur_label = "Half Day (4–5 hrs)" if req.duration_type == "half_day" else (
        f"Custom ({req.custom_hours or 8} hrs)" if req.duration_type == "custom" else "Full Day (10–12 hrs)"
    )

    resp = ItineraryResponse(
        trip_id=trip_id,
        title=title,
        city=req.city.strip().title(),
        starting_area=req.starting_area.strip(),
        destination_area=dest.strip(),
        group_size=req.group_size,
        duration_label=dur_label,
        request_payload=req,
        start_coords=start_coords,
        stops=stops,
        return_journey=return_journey,
        budget=budget,
        cheaper_alternatives=alternatives,
        planner_notes=planner_notes,
        generation_source=generation_source,  # type: ignore[arg-type]
        is_fallback=(generation_source == "curated_engine"),
        over_budget=budget.is_over_budget,
        is_favorite=is_favorite,
        created_at=created_at,
    )
    save_trip(resp.model_dump(), user_id=user_id)
    return resp


async def generate_itinerary(req: TripRequest, user_id: Optional[str] = None) -> ItineraryResponse:
    dest = req.starting_area if req.explore_nearby or not req.destination_area else req.destination_area
    trip_id = f"safar-{uuid.uuid4().hex[:10]}"

    llm_data = await _call_llm_json(_build_llm_prompt(req))
    if llm_data and isinstance(llm_data.get("stops"), list) and len(llm_data["stops"]) >= 3:
        title = str(llm_data.get("title") or f"{req.city.title()} — {dest}")
        raw_stops = llm_data["stops"]
        source = "llm"
    else:
        title = f"{req.city.title()} Day Dossier — {dest}"
        raw_stops = _build_deterministic_raw_stops(req)
        source = "curated_engine"

    return await _verify_and_finalize_itinerary(trip_id, title, raw_stops, req, source, user_id=user_id)


async def swap_stop_in_trip(trip_id: str, stop_order: int, preference_hint: Optional[str] = None, user_id: Optional[str] = None) -> Optional[ItineraryResponse]:
    existing = get_trip(trip_id, user_id=user_id)
    if not existing:
        return None
    req = TripRequest(**existing["request_payload"])
    stops = existing["stops"]
    idx = next((i for i, s in enumerate(stops) if s["order"] == stop_order), None)
    if idx is None:
        return None

    target = stops[idx]
    cat = target["category"]
    city_key = _normalize_city_key(req.city)
    catalog = CITY_CATALOG.get(city_key)

    pool_key = {
        "Breakfast": "breakfast",
        "Lunch": "lunch",
        "Dinner": "dinner",
        "Snacks": "snacks",
        "Bazaar & Craft": "evening",
        "Shopping": "evening",
    }.get(cat, "attractions")

    existing_names = {s["name"] for s in stops}
    replacement: Optional[Dict[str, Any]] = None

    if catalog and catalog.get(pool_key):
        candidates = [c for c in catalog[pool_key] if c["name"] not in existing_names]
        if candidates:
            # Prefer a lower-cost option if currently over budget
            if existing["budget"]["is_over_budget"]:
                candidates.sort(key=lambda c: c.get("cost_pp", 0) + c.get("entry_pp", 0) + c.get("activity_pp", 0))
            replacement = candidates[0]

    if replacement is None:
        # Try LLM single-stop swap if configured, else synthesize clean local alternative
        llm_prompt = f"""Suggest ONE alternative Indian stop in {req.city} to replace "{target['name']}" (category: {cat}, phase: {target['phase']}).
Avoid these already-planned places: {', '.join(existing_names)}.
Return strictly JSON: {{"name":"...","locality":"...","address":"...","description":"...","entry_cost_per_person":0,"entry_is_free":false,"food_cost_per_person":180,"activity_cost_per_person":0,"shopping_allowance_group":0,"verification_status":"ESTIMATED"}}"""
        llm_rep = await _call_llm_json(llm_prompt)
        if llm_rep and llm_rep.get("name") and llm_rep["name"] not in existing_names:
            replacement = {
                "name": llm_rep["name"],
                "locality": llm_rep.get("locality", target["locality"]),
                "address": llm_rep.get("address", f"{target['locality']}, {req.city}"),
                "description": llm_rep.get("description", target["description"]),
                "entry_pp": llm_rep.get("entry_cost_per_person", 0),
                "entry_free": llm_rep.get("entry_is_free", False),
                "cost_pp": llm_rep.get("food_cost_per_person", 0),
                "activity_pp": llm_rep.get("activity_cost_per_person", 0),
                "shopping_group": llm_rep.get("shopping_allowance_group", 0),
                "status": llm_rep.get("verification_status", "ESTIMATED"),
            }

    if replacement is None:
        # Deterministic neighborhood variation
        replacement = {
            "name": f"Local Heritage Walk & Artisans Lane ({target['locality']})" if cat not in {"Breakfast", "Lunch", "Dinner", "Snacks"} else f"Neighborhood Local Kitchen ({target['locality']})",
            "locality": target["locality"],
            "address": f"Main Lane, {target['locality']}, {req.city}",
            "description": f"Quieter, budget-friendly local alternative in {target['locality']} curated around your pace.",
            "entry_pp": 0,
            "entry_free": cat not in {"Breakfast", "Lunch", "Dinner", "Snacks"},
            "cost_pp": 160 if cat in {"Breakfast", "Lunch", "Dinner", "Snacks"} else 0,
            "activity_pp": 0,
            "shopping_group": 0,
            "status": "ESTIMATED",
        }

    is_food = cat in {"Breakfast", "Lunch", "Dinner", "Snacks"}
    stops[idx] = {
        "order": target["order"],
        "phase": target["phase"],
        "time_slot": target["time_slot"],
        "name": replacement["name"],
        "category": cat,
        "locality": replacement.get("locality", target["locality"]),
        "address": replacement.get("address", target["address"]),
        "description": replacement.get("description", target["description"]),
        "visit_duration_min": target["visit_duration_min"],
        "entry_cost_per_person": float(replacement.get("entry_pp", 0)),
        "entry_is_free": bool(replacement.get("entry_free", False)),
        "food_cost_per_person": float(replacement.get("cost_pp", 0)) if is_food else 0.0,
        "activity_cost_per_person": float(replacement.get("activity_pp", 0)),
        "shopping_allowance_group": float(replacement.get("shopping_group", 0)),
        "cost_range_display": replacement.get("range"),
        "verification_status": replacement.get("status", "ESTIMATED"),
        "lat": replacement.get("lat"),
        "lon": replacement.get("lon"),
    }

    return await _verify_and_finalize_itinerary(
        trip_id,
        existing["title"],
        stops,
        req,
        existing.get("generation_source", "curated_engine"),
        is_favorite=existing.get("is_favorite", False),
        created_at=existing.get("created_at"),
        user_id=user_id,
    )


async def rescue_trip_budget(trip_id: str, action_type: str, target_stop_order: Optional[int] = None, user_id: Optional[str] = None) -> Optional[ItineraryResponse]:
    existing = get_trip(trip_id, user_id=user_id)
    if not existing:
        return None
    req = TripRequest(**existing["request_payload"])
    stops = existing["stops"]
    city_key = _normalize_city_key(req.city)
    catalog = CITY_CATALOG.get(city_key)

    def apply_cheaper_dining() -> None:
        for s in stops:
            if s["category"] in {"Breakfast", "Lunch", "Dinner", "Snacks"}:
                pool_key = s["category"].lower()
                if catalog and catalog.get(pool_key):
                    cheapest = min(catalog[pool_key], key=lambda x: x.get("cost_pp", 9999))
                    if cheapest["cost_pp"] < s["food_cost_per_person"]:
                        s["name"] = cheapest["name"]
                        s["locality"] = cheapest["locality"]
                        s["address"] = cheapest["address"]
                        s["description"] = cheapest["description"]
                        s["food_cost_per_person"] = float(cheapest["cost_pp"])
                        s["cost_range_display"] = cheapest.get("range")
                        s["verification_status"] = cheapest.get("status", "ESTIMATED")
                        s["lat"] = cheapest.get("lat")
                        s["lon"] = cheapest.get("lon")
                        continue
                # Fallback realistic budget eatery floor (never ₹0)
                floor_map = {"Breakfast": 110.0, "Snacks": 80.0, "Lunch": 180.0, "Dinner": 210.0}
                new_pp = max(floor_map[s["category"]], round(s["food_cost_per_person"] * 0.68 / 10.0) * 10.0)
                if new_pp < s["food_cost_per_person"]:
                    s["name"] = f"{s['name']} (Local Budget Plate)"
                    s["food_cost_per_person"] = new_pp
                    s["cost_range_display"] = f"₹{int(new_pp * 0.85)}–₹{int(new_pp * 1.15)} / person"
                    s["verification_status"] = "ESTIMATED"

    def apply_cheaper_transit() -> None:
        # Prioritize Metro / Bus / Walking in preferences
        prefs = list(req.transit_preferences)
        for m in ["Walking", "Metro", "Bus", "Auto-rickshaw"]:
            if m not in prefs:
                prefs.append(m)
        prefs = [m for m in prefs if m not in {"Cab"}] or ["Auto-rickshaw", "Bus", "Walking"]
        req.transit_preferences = prefs
        for s in stops:
            s["preferred_mode"] = "Metro" if city_has_metro(req.city) else "Bus"

    def apply_swap_paid_stop() -> None:
        target = None
        if target_stop_order:
            target = next((s for s in stops if s["order"] == target_stop_order), None)
        if not target:
            target = max(
                stops,
                key=lambda s: s["entry_cost_group"] + s["activity_cost_group"] + s["shopping_allowance_group"],
            )
        if target:
            if target["shopping_allowance_group"] > 0:
                target["shopping_allowance_group"] = 0.0
            if target["activity_cost_per_person"] > 0 or target["entry_cost_per_person"] > 40:
                # Pick free attraction from catalog if available
                free_cand = None
                if catalog and catalog.get("attractions"):
                    existing_names = {x["name"] for x in stops}
                    frees = [a for a in catalog["attractions"] if a.get("entry_pp", 0) == 0 and a.get("activity_pp", 0) == 0 and a["name"] not in existing_names]
                    if frees:
                        free_cand = frees[0]
                if free_cand:
                    target["name"] = free_cand["name"]
                    target["locality"] = free_cand["locality"]
                    target["address"] = free_cand["address"]
                    target["description"] = free_cand["description"]
                    target["entry_cost_per_person"] = 0.0
                    target["activity_cost_per_person"] = 0.0
                    target["entry_is_free"] = True
                    target["lat"] = free_cand.get("lat")
                    target["lon"] = free_cand.get("lon")
                else:
                    target["name"] = f"Public Heritage Walk & Gardens ({target['locality']})"
                    target["description"] = f"Open-air heritage promenade in {target['locality']} with zero entry fee."
                    target["entry_cost_per_person"] = 0.0
                    target["activity_cost_per_person"] = 0.0
                    target["entry_is_free"] = True

    if action_type == "cheaper_dining":
        apply_cheaper_dining()
    elif action_type == "cheaper_transit":
        apply_cheaper_transit()
    elif action_type == "swap_paid_stop":
        apply_swap_paid_stop()
    elif action_type == "full_rescue":
        apply_cheaper_dining()
        apply_cheaper_transit()
        apply_swap_paid_stop()

    return await _verify_and_finalize_itinerary(
        trip_id,
        existing["title"],
        stops,
        req,
        existing.get("generation_source", "curated_engine"),
        is_favorite=existing.get("is_favorite", False),
        created_at=existing.get("created_at"),
        user_id=user_id,
    )


async def rebudget_existing_trip(trip_id: str, new_budget: float, user_id: Optional[str] = None) -> Optional[ItineraryResponse]:
    existing = get_trip(trip_id, user_id=user_id)
    if not existing:
        return None
    req = TripRequest(**existing["request_payload"])
    req.total_budget = float(new_budget)
    return await _verify_and_finalize_itinerary(
        trip_id,
        existing["title"],
        existing["stops"],
        req,
        existing.get("generation_source", "curated_engine"),
        is_favorite=existing.get("is_favorite", False),
        created_at=existing.get("created_at"),
        user_id=user_id,
    )
