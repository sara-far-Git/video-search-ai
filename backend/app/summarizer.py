from __future__ import annotations

from collections import Counter
from typing import List, Dict, Any

HEBREW_LABELS: Dict[str, str] = {
    "person": "אנשים",
    "truck": "משאיות",
    "car": "מכוניות",
    "boat": "ספינות",
    "ship": "ספינות",
    "bus": "אוטובוסים",
    "airplane": "מטוסים",
    "bicycle": "אופניים",
    "motorcycle": "אופנועים",
    "dog": "כלבים",
    "cat": "חתולים",
    "train": "רכבות",
    "horse": "סוסים",
    "bench": "ספסלים",
}

SCENARIO_HINTS: Dict[str, str] = {
    "person": "נראה שמדובר באזור הומה פעילות אנושית.",
    "truck": "ייתכן שמדובר בנמל, אזור לוגיסטי או כביש ראשי.",
    "boat": "הזיהויים מרמזים על סביבה ימית – אולי נמל או סירת דייג.",
    "car": "נראה שמדובר בכביש או חניון פעיל.",
    "bus": "ייתכן שמדובר בתחנת הסעה או תנועה עירונית.",
    "airplane": "הסרטון כנראה צולם בסמוך לשדה תעופה או מזח טיסה.",
}


def _format_timestamp(seconds: float) -> str:
    seconds = max(seconds or 0, 0)
    mins = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{mins:02d}:{secs:02d}"


def _label_in_hebrew(name: str) -> str:
    return HEBREW_LABELS.get(name.lower(), name)


def _join_hebrew(parts: List[str]) -> str:
    if not parts:
        return ""
    if len(parts) == 1:
        return parts[0]
    return ", ".join(parts[:-1]) + " ו" + parts[-1]


def summarize_detections(detections: List[Dict[str, Any]], top_n: int = 3) -> Dict[str, Any]:
    if not detections:
        return {
            "text": "הסרטון לא הכיל זיהויים ברורים, נסו להעלות סרטון חד יותר או ארוך יותר.",
            "unique_count": 0,
            "top_objects": [],
            "total_detections": 0,
        }

    counter: Counter[str] = Counter()
    first_seen: Dict[str, float] = {}

    for detection in detections:
        obj = (detection.get("object") or "").strip()
        if not obj:
            continue
        time_val = float(detection.get("time") or 0)
        counter[obj] += 1
        if obj not in first_seen or time_val < first_seen[obj]:
            first_seen[obj] = time_val

    if not counter:
        return {
            "text": "הסרטון לא הכיל זיהויים ברורים, נסו להעלות סרטון חד יותר או ארוך יותר.",
            "unique_count": 0,
            "top_objects": [],
            "total_detections": 0,
        }

    top_objects = []
    for obj, count in counter.most_common(top_n):
        top_objects.append({
            "object": obj,
            "count": count,
            "first_time": round(first_seen.get(obj, 0.0), 2),
            "first_time_label": _format_timestamp(first_seen.get(obj, 0.0)),
        })

    unique_count = len(counter)
    total_detections = sum(counter.values())

    sentences: List[str] = []
    dominant = top_objects[0]
    dominant_label = _label_in_hebrew(dominant["object"])
    sentences.append(
        f"הסרטון מדגיש בעיקר {dominant_label} – {dominant['count']} זיהויים שמופיעים כבר ב-{dominant['first_time_label']}."
    )

    if len(top_objects) > 1:
        other_parts = [
            f"{_label_in_hebrew(item['object'])} (×{item['count']}, {item['first_time_label']})"
            for item in top_objects[1:]
        ]
        sentences.append(f"בנוסף נראים גם {_join_hebrew(other_parts)}.")

    sentences.append(
        f"בסך הכול זוהו {total_detections} עצמים מכ-{unique_count} סוגים שונים לאורך הסרטון."
    )

    hint = SCENARIO_HINTS.get(dominant["object"].lower())
    if hint:
        sentences.append(hint)

    text = " ".join(sentences)

    return {
        "text": text,
        "unique_count": unique_count,
        "top_objects": top_objects,
        "total_detections": total_detections,
    }
