"""
---
Type: Evolved Tool
Status: ACTIVE
Version: 1.0.0
Description: 'Integrates multiple longevity biomarkers into a unified HealthSpan Index.'
---
"""

from __future__ import annotations


def execute_tool(params: dict[str, object]) -> dict[str, object]:
    """
    Calculates the HealthSpan Index (0.0 - 1.0).

    Inputs:
        - telomere_length (kb)
        - nad_level (percentage)
        - bio_age_delta (years)
    """
    try:
        t_kb = float(params.get("telomere_length", 10.0))
        nad = float(params.get("nad_level", 50.0))
        age_delta = float(params.get("bio_age_delta", 0.0))

        # Scoring Algorithm:
        # Base score from NAD and Telomeres
        t_score = min(1.0, t_kb / 15.0)
        n_score = nad / 100.0

        # Age delta adjustment (Bonus for being younger than chronological)
        # Assuming -10 years is a strong positive signal
        age_bonus = age_delta * -0.02

        final_index = (t_score * 0.4) + (n_score * 0.4) + age_bonus
        final_index = max(0.0, min(1.0, final_index))

        return {
            "status": "success",
            "healthspan_index": round(final_index, 3),
            "recommendation": "Maintain NMNH protocol" if final_index > 0.7 else "Trigger Senolytics check",
        }
    except (TypeError, ValueError) as exc:
        return {"status": "error", "message": str(exc)}
