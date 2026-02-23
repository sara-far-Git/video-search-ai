<<<<<<< HEAD
from __future__ import annotations

from functools import lru_cache
from typing import Dict

try:
    from googletrans import Translator  # type: ignore
except ImportError:  # pragma: no cover
    Translator = None  # type: ignore

# Popular YOLO classes mapped to common Hebrew terms for offline fallback.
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


@lru_cache(maxsize=1)
def _get_translator() -> Translator | None:
    if Translator is None:
        return None
    return Translator()


def hebrew_to_english(value: str) -> str:
    """Translate Hebrew search terms to English (fallback to original)."""
    if not value:
        return ""

    cleaned = value.strip()
    lower_cleaned = cleaned.lower()

    if lower_cleaned in FALLBACK_MAP:
        return FALLBACK_MAP[lower_cleaned]

    translator = _get_translator()
    if translator is None:
        return cleaned

    try:
        result = translator.translate(cleaned, src="iw", dest="en")
        return result.text.lower()
    except Exception:
        return FALLBACK_MAP.get(lower_cleaned, cleaned)


translate_to_english = hebrew_to_english
=======
from __future__ import annotations

from functools import lru_cache
from typing import Dict

try:
    from googletrans import Translator  # type: ignore
except ImportError:  # pragma: no cover
    Translator = None  # type: ignore

# Popular YOLO classes mapped to common Hebrew terms for offline fallback.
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


@lru_cache(maxsize=1)
def _get_translator() -> Translator | None:
    if Translator is None:
        return None
    return Translator()


def hebrew_to_english(value: str) -> str:
    """Translate Hebrew search terms to English (fallback to original)."""
    if not value:
        return ""

    cleaned = value.strip()
    lower_cleaned = cleaned.lower()

    if lower_cleaned in FALLBACK_MAP:
        return FALLBACK_MAP[lower_cleaned]

    translator = _get_translator()
    if translator is None:
        return cleaned

    try:
        result = translator.translate(cleaned, src="iw", dest="en")
        return result.text.lower()
    except Exception:
        return FALLBACK_MAP.get(lower_cleaned, cleaned)
>>>>>>> 829d308 (feat: add AI-powered summaries)
