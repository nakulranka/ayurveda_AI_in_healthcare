"""
Normalization helpers for botanical and symptom entities.
"""
from __future__ import annotations

import hashlib
import json
import re
from typing import Any, Dict, Optional

def normalize_botanical_name(name: Optional[str]) -> Optional[str]:
    """
    Standardize Latin binomial botanical names.
    Capitalize genus, lowercase species, trim authority / subspecies cleanly.
    Example: 'withania somnifera dunal' -> 'Withania somnifera'
    """
    if not name:
        return None
    name = name.strip()
    # Remove author citations if separated by space after species
    parts = re.split(r"\s+", name)
    if len(parts) >= 2:
        genus = parts[0].capitalize()
        species = parts[1].lower()
        if len(parts) > 2 and parts[2].lower() in ("var.", "subsp.", "f."):
            return f"{genus} {species} {parts[2].lower()} {parts[3].lower()}" if len(parts) > 3 else f"{genus} {species}"
        return f"{genus} {species}"
    return name.capitalize()

def normalize_common_name(name: Optional[str]) -> Optional[str]:
    if not name:
        return None
    name = re.sub(r"\s+", " ", name.strip())
    return name.title()

def compute_provenance_hash(data: Dict[str, Any]) -> str:
    """Compute sha256 checksum of raw record payload for idempotency."""
    serialized = json.dumps(data, sort_keys=True, ensure_ascii=True, default=str)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

def normalize_unit(unit: Optional[str]) -> Optional[str]:
    if not unit:
        return None
    u = unit.lower().strip()
    mapping = {
        "g": "gram",
        "gm": "gram",
        "gms": "gram",
        "grams": "gram",
        "gram": "gram",
        "mg": "milligram",
        "milligram": "milligram",
        "milligrams": "milligram",
        "ml": "milliliter",
        "milliliter": "milliliter",
        "milliliters": "milliliter",
        "l": "liter",
        "liter": "liter",
        "liters": "liter",
        "tsp": "teaspoon",
        "teaspoon": "teaspoon",
        "tbsp": "tablespoon",
        "tablespoon": "tablespoon",
    }
    return mapping.get(u, u)
