import re
from typing import List, Dict
from category import guess_category

_AMOUNT_RE = re.compile(
    r"(?P<amount>\d+(?:[.,]\d+)?)\s*(?:dh|dhs|mad|dirham|dirhams)?",
    re.IGNORECASE
)

# Split paragraph into “items” by commas / semicolons / " et " (rough but robust)
_SPLIT_RE = re.compile(r"\s*(?:,|;|\bet\b|\+)\s*", re.IGNORECASE)

def _to_float(x: str) -> float:
    return float(x.replace(",", "."))

def parse_paragraph(text: str) -> List[Dict]:
    """
    Returns list of {amount, description, category}
    Accepts inputs like:
    "J'ai dépensé 120 DH transport, 85 DH chez McDo, 300 DH courses..."
    """
    raw = text.strip()
    if not raw:
        return []

    parts = [p.strip() for p in _SPLIT_RE.split(raw) if p.strip()]
    results: List[Dict] = []

    for p in parts:
        m = _AMOUNT_RE.search(p)
        if not m:
            continue

        amount = _to_float(m.group("amount"))
        # Description: remove the amount token from the string
        desc = p[:m.start()] + p[m.end():]
        desc = desc.strip(" .:-–—")
        if not desc:
            desc = "Dépense"

        category = guess_category(desc)
        results.append({
            "amount": amount,
            "description": desc,
            "category": category
        })

    return results
