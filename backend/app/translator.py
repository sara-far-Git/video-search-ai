from __future__ import annotations

from typing import Dict

try:
    from deep_translator import GoogleTranslator  # type: ignore
    _DEEP_TRANSLATOR_AVAILABLE = True
except ImportError:
    _DEEP_TRANSLATOR_AVAILABLE = False

FALLBACK_MAP: Dict[str, str] = {
    "אדם": "person",
    "בנאדם": "person",
    "בן אדם": "person",
    "אנשים": "person",
    "חייל": "person",
    "חיילים": "person",
    "חיל": "person",
    "חילים": "person",
    "אוניה": "boat",
    "אוניות": "boat",
    "ספינה": "boat",
    "ספינות": "boat",
    "מכונית": "car",
    "רכב": "car",
    "משאית": "truck",
    "אוטובוס": "bus",
    "אופניים": "bicycle",
    "אופנוע": "motorcycle",
    "כלב": "dog",
    "חתול": "cat",
    "ציפור": "bird",
    "סוס": "horse",
    "בקבוק": "bottle",
    "טלפון": "phone",
    "מחשב": "laptop",
    "טלוויזיה": "tv",
    "ספר": "book",
    "ספל": "cup",
    "שעון": "clock",
    "מטריה": "umbrella",
    "תיק": "backpack",
    "חבילת גב": "backpack",
    "סכין": "knife",
    "מזלג": "fork",
    "מטוס": "airplane",
    "סירה": "boat",
    "רכבת": "train",
    "מיטה": "bed",
}


def hebrew_to_english(value: str) -> str:
    if not value:
        return ""

    cleaned = value.strip()
    lower_cleaned = cleaned.lower()

    if lower_cleaned in FALLBACK_MAP:
        return FALLBACK_MAP[lower_cleaned]

    if not _DEEP_TRANSLATOR_AVAILABLE:
        return cleaned

    try:
        result = GoogleTranslator(source="iw", target="en").translate(cleaned)
        return (result or cleaned).lower()
    except Exception:
        return FALLBACK_MAP.get(lower_cleaned, cleaned)
