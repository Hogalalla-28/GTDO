LOCATIONS = {
    "A": "Market Area",
    "B": "Hospital Zone",
    "C": "School Zone",
    "D": "Metro Station",
    "E": "Shopping Mall",
    "F": "Apartment Complex",
    "G": "Office Park",
    "H": "Bus Terminal",
}

CHARGING_POINTS = {
    "A": True,
    "B": False,
    "C": True,
    "D": True,
    "E": True,
    "F": False,
    "G": True,
    "H": False,
}

DISTANCES = {
    "A": {"B": 1200, "C": 3000, "D": 4500, "E": 2400, "F": 3000, "G": 5000, "H": 7000},
    "B": {"C": 1100, "D": 3000, "E": 2800, "F": 1500, "G": 2800, "H": 4800},
    "C": {"D": 1200, "E": 3200, "F": 1800, "G": 1500, "H": 3000},
    "D": {"E": 5000, "F": 3200, "G": 1800, "H": 1300},
    "E": {"F": 1000, "G": 2500, "H": 4000},
    "F": {"G": 1200, "H": 2400},
    "G": {"H": 1100},
}