DESIGN_CODE = "ASCE7-22"

OCCUPANCY_KEYWORDS = {
    "office": ["office", "open plan", "workspace", "workstation", "meeting", "boardroom", "conference"],
    "residential": ["apartment", "bedroom", "living", "dwelling", "flat", "ensuite", "kitchen", "lounge"],
    "corridor": ["corridor", "hallway", "lobby", "circulation", "stair", "lift", "reception", "entrance"],
    "car_park": ["car park", "parking", "garage", "bay"],
    "roof_terrace": ["roof", "terrace", "rooftop", "podium"],
    "plant_room": ["plant", "mep", "electrical", "mechanical", "riser", "substation", "generator", "ahu"],
    "storage": ["store", "storage", "archive", "warehouse", "cupboard", "bin"]
}

LIVE_LOADS_KN_M2 = {
    "office": 2.40,
    "residential": 1.92,
    "corridor": 3.83,
    "car_park": 2.87,
    "roof_terrace": 1.92,
    "plant_room": 7.18,
    "storage": 7.18
}

LOAD_COMBINATIONS = {
    "ULS-1": {"limit_state": "ULS", "expression": "1.4 * D", "factors": {"D": 1.4, "L": 0.0}},
    "ULS-2": {"limit_state": "ULS", "expression": "1.2 * D + 1.6 * L", "factors": {"D": 1.2, "L": 1.6}},
    "SLS": {"limit_state": "SLS", "expression": "1.0 * D + 1.0 * L", "factors": {"D": 1.0, "L": 1.0}},
}