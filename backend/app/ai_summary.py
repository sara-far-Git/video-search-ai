from __future__ import annotations

import os
from functools import lru_cache
from typing import Any, Dict, List

from openai import APIError, OpenAI

DEFAULT_MODEL = os.getenv("OPENAI_SUMMARY_MODEL", "gpt-4o-mini")


@lru_cache(maxsize=1)
def _get_client() -> OpenAI | None:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    return OpenAI(api_key=api_key)


def _build_prompt(summary: Dict[str, Any], detections: List[Dict[str, Any]]) -> str:
    top_lines = []
    for item in summary.get("top_objects", [])[:5]:
        label = item.get("object", "object")
        top_lines.append(
            f"- {label}: ×{item.get('count', 0)} (time {item.get('first_time_label', '00:00')})"
        )

    detection_snippets = []
    for det in detections[:40]:
        detection_snippets.append(
            f"{det.get('object', 'object')} @ {det.get('time', 0)}"
        )

    prompt = f"""
אתה אנליסט וידאו שמסכם תצפיות בעברית ברורה וקצרה. כתוב 2-3 משפטים שמספרים מה קורה בסרטון,
כולל תיאור הסביבה, סוג הפעילות והתרשמות כללית. היה בטוח בעצמך (אל תכתוב 'ייתכן').

עיקרי הממצאים:
מספר זיהויים כולל: {summary.get('total_detections', 0)}
מספר אובייקטים ייחודיים: {summary.get('unique_count', 0)}
אובייקטים מובילים:
{chr(10).join(top_lines) if top_lines else 'אין נתונים'}

דגימות מהרשימה הגולמית:
{chr(10).join(detection_snippets) if detection_snippets else 'אין נתונים'}
"""
    return prompt.strip()


def generate_ai_summary(summary: Dict[str, Any], detections: List[Dict[str, Any]]) -> str | None:
    client = _get_client()
    if client is None or not detections:
        return None

    prompt = _build_prompt(summary, detections)

    try:
        response = client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "אתה עוזר וידאו שמנסח תיאור חד וברור של מה שקורה בסרטון בעברית.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.4,
            max_tokens=220,
        )
    except APIError:
        return None

    content = response.choices[0].message.content if response.choices else None
    if not content:
        return None

    return content.strip()
