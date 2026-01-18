import re

# Canonical categories
CATEGORIES = [
    "food", "transport", "shopping", "rent", "internet", "utilities",
    "health", "entertainment", "education", "subscription", "other"
]

# Simple keyword mapping (French + common brands)
KEYWORDS = {
    "food": [
        "mcd", "mcdo", "restaurant", "pizza", "snack", "café", "cafe", "repas", "déjeuner", "diner", "dîner",
        "uber eats", "glovo", "marjane", "carrefour", "courses", "supermarché", "supermarche"
    ],
    "transport": [
        "transport", "taxi", "uber", "careem", "tram", "bus", "train", "essence", "carburant",
        "parking", "autoroute", "péage", "peage"
    ],
    "shopping": [
        "shopping", "vêtements", "vetements", "zara", "bershka", "pull", "chaussures", "nike", "adidas",
        "amazon", "jumia"
    ],
    "rent": ["loyer", "rent"],
    "internet": ["internet", "wifi", "fibre", "iam", "orange", "inwi"],
    "utilities": ["eau", "electricite", "électricité", "lydec", "redal", "facture"],
    "health": ["pharmacie", "medecin", "médecin", "docteur", "clinique", "dentiste", "santé", "sante"],
    "entertainment": ["cinema", "cinéma", "netflix", "spotify", "ps5", "playstation", "jeux", "gaming"],
    "education": ["cours", "formation", "udemy", "livre", "école", "ecole", "université", "universite"],
    "subscription": ["abonnement", "subscription", "prime", "icloud", "google one"],
}

def normalize_text(s: str) -> str:
    s = s.lower().strip()
    s = re.sub(r"\s+", " ", s)
    return s

def guess_category(description: str) -> str:
    d = normalize_text(description)
    for cat, words in KEYWORDS.items():
        for w in words:
            if w in d:
                return cat
    return "other"
