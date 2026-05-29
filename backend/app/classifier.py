"""
Classifies a team's playing style based on aggregated match statistics.

Scoring weights:
  Possession %       → high = Possession
  Corners            → high = Direct Play (wide, long ball)
  Fouls              → high = Direct Play (aggressive, physical)
  Goals scored       → bonus for any style but normalized
  Goals against      → inverse weight

Style thresholds:
  score >= 0.55  → Posesión
  score <= 0.40  → Juego Directo
  else           → Mixto
"""

from typing import Any


STYLE_POSESION = "Posesión"
STYLE_DIRECTO = "Juego Directo"
STYLE_MIXTO = "Mixto"


def aggregate_stats(matches: list[dict[str, Any]]) -> dict:
    """Average key stats across matches for a team."""
    totals = {
        "possession": 0.0,
        "corners": 0.0,
        "fouls": 0.0,
        "goals_for": 0.0,
        "goals_against": 0.0,
        "shots_on_target": 0.0,
    }
    count = len(matches)
    if count == 0:
        return totals

    for m in matches:
        stats = m.get("team_stats", {})
        goals = m.get("goals", {})

        totals["possession"] += float(stats.get("Ball Possession", 0) or 0)
        totals["corners"] += float(stats.get("Corner Kicks", 0) or 0)
        totals["fouls"] += float(stats.get("Fouls", 0) or 0)
        totals["shots_on_target"] += float(stats.get("Shots on Goal", 0) or 0)

        # Goals already resolved to for/against by football_api.fetch_last_matches
        totals["goals_for"] += float(goals.get("for", goals.get("home", 0)) or 0)
        totals["goals_against"] += float(goals.get("against", goals.get("away", 0)) or 0)

    return {k: round(v / count, 2) for k, v in totals.items()}


def classify_style(avg_stats: dict) -> tuple[str, float]:
    """
    Returns (style_label, possession_score).
    possession_score is the raw normalized 0-1 value used for the matrix.
    """
    possession = avg_stats.get("possession", 50.0)
    corners = avg_stats.get("corners", 5.0)
    fouls = avg_stats.get("fouls", 12.0)

    # Normalize to 0-1 (approximate league ranges)
    norm_poss = min(max((possession - 30) / 40, 0), 1)   # 30%–70% range
    norm_corners = min(max((corners - 2) / 10, 0), 1)     # 2–12 range
    norm_fouls = min(max((fouls - 8) / 14, 0), 1)         # 8–22 range

    # Possession style score: high possession = Posesión
    # Direct play score: high corners + high fouls = Juego Directo
    possession_score = norm_poss * 0.70 + (1 - norm_corners) * 0.15 + (1 - norm_fouls) * 0.15
    direct_score = (1 - norm_poss) * 0.50 + norm_corners * 0.30 + norm_fouls * 0.20

    if possession_score >= 0.60:
        style = STYLE_POSESION
    elif direct_score >= 0.55:
        style = STYLE_DIRECTO
    else:
        style = STYLE_MIXTO

    return style, round(possession_score, 3)
