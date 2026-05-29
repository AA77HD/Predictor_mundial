"""
Matchup matrix and scoreline prediction logic.

Matrix encodes the expected advantage when style_A faces style_B.
Values represent probability weight for team A winning.

         vs Posesión  vs Mixto  vs Juego Directo
Posesión    0.50        0.55        0.60
Mixto       0.45        0.50        0.55
Directo     0.40        0.45        0.50
"""

from .classifier import STYLE_POSESION, STYLE_DIRECTO, STYLE_MIXTO, classify_style

_STYLES = [STYLE_POSESION, STYLE_MIXTO, STYLE_DIRECTO]

_MATRIX: dict[tuple[str, str], float] = {
    (STYLE_POSESION, STYLE_POSESION): 0.50,
    (STYLE_POSESION, STYLE_MIXTO):    0.55,
    (STYLE_POSESION, STYLE_DIRECTO):  0.62,
    (STYLE_MIXTO,    STYLE_POSESION): 0.45,
    (STYLE_MIXTO,    STYLE_MIXTO):    0.50,
    (STYLE_MIXTO,    STYLE_DIRECTO):  0.55,
    (STYLE_DIRECTO,  STYLE_POSESION): 0.38,
    (STYLE_DIRECTO,  STYLE_MIXTO):    0.45,
    (STYLE_DIRECTO,  STYLE_DIRECTO):  0.50,
}

# Home advantage boost
HOME_ADVANTAGE = 0.05


def predict_match(
    home_profile: dict,
    away_profile: dict,
) -> dict:
    """
    Given two team profiles (output of build_profile), return a prediction dict.
    """
    home_style = home_profile["estilo"]
    away_style = away_profile["estilo"]
    home_stats = home_profile["estadisticas"]
    away_stats = away_profile["estadisticas"]

    base_home_win_prob = _MATRIX.get((home_style, away_style), 0.50)
    home_win_prob = min(base_home_win_prob + HOME_ADVANTAGE, 0.95)
    away_win_prob = 1.0 - home_win_prob

    # Draw probability carved from both sides proportionally
    draw_prob = _draw_probability(home_style, away_style)
    h = home_win_prob * (1 - draw_prob)
    a = away_win_prob * (1 - draw_prob)
    d = draw_prob

    # Normalize
    total = h + a + d
    h, a, d = h / total, a / total, d / total

    # Predicted scoreline based on average goals and style modifiers
    home_xg = _expected_goals(home_stats, home_style, attacking=True)
    away_xg = _expected_goals(away_stats, away_style, attacking=True)

    # Style adjustments for attack vs defense matchup
    home_xg = home_xg * _attack_modifier(home_style, away_style)
    away_xg = away_xg * _attack_modifier(away_style, home_style)

    home_score = max(0, round(home_xg))
    away_score = max(0, round(away_xg))

    # Ensure scoreline is consistent with winner
    if h > a and h > d and home_score <= away_score:
        home_score = away_score + 1
    elif a > h and a > d and away_score <= home_score:
        away_score = home_score + 1
    elif d > h and d > a and home_score != away_score:
        # Force draw
        avg = (home_score + away_score) // 2
        home_score = avg
        away_score = avg

    winner_label = _winner_label(h, a, d, home_profile["nombre"], away_profile["nombre"])
    confidence = round(max(h, a, d) * 100, 1)

    return {
        "equipo_local": home_profile["nombre"],
        "equipo_visitante": away_profile["nombre"],
        "estilo_local": home_style,
        "estilo_visitante": away_style,
        "probabilidad_local": round(h * 100, 1),
        "probabilidad_empate": round(d * 100, 1),
        "probabilidad_visitante": round(a * 100, 1),
        "marcador_predicho": f"{home_score} - {away_score}",
        "ganador_predicho": winner_label,
        "confianza": confidence,
        "goles_esperados_local": round(home_xg, 2),
        "goles_esperados_visitante": round(away_xg, 2),
    }


def _draw_probability(style_a: str, style_b: str) -> float:
    """Similar styles → more likely to draw."""
    if style_a == style_b:
        return 0.30
    if {style_a, style_b} == {STYLE_POSESION, STYLE_MIXTO}:
        return 0.26
    if {style_a, style_b} == {STYLE_DIRECTO, STYLE_MIXTO}:
        return 0.26
    # Posesión vs Directo — more decisive
    return 0.22


def _expected_goals(stats: dict, style: str, attacking: bool) -> float:
    avg_scored = stats.get("goals_for", 1.2)
    shots_on_target = stats.get("shots_on_target", 4.0)
    # Blend raw average with shot-based estimate
    shot_xg = shots_on_target * 0.25
    return round((avg_scored * 0.65 + shot_xg * 0.35), 2)


def _attack_modifier(attacker_style: str, defender_style: str) -> float:
    """How well attacker's style exploits defender's style."""
    modifiers = {
        (STYLE_POSESION, STYLE_DIRECTO):  1.15,
        (STYLE_POSESION, STYLE_MIXTO):    1.05,
        (STYLE_POSESION, STYLE_POSESION): 0.95,
        (STYLE_DIRECTO,  STYLE_POSESION): 0.90,
        (STYLE_DIRECTO,  STYLE_MIXTO):    1.05,
        (STYLE_DIRECTO,  STYLE_DIRECTO):  1.00,
        (STYLE_MIXTO,    STYLE_POSESION): 1.00,
        (STYLE_MIXTO,    STYLE_DIRECTO):  1.05,
        (STYLE_MIXTO,    STYLE_MIXTO):    1.00,
    }
    return modifiers.get((attacker_style, defender_style), 1.0)


def _winner_label(h: float, a: float, d: float, home_name: str, away_name: str) -> str:
    if d >= h and d >= a:
        return "Empate"
    if h >= a:
        return home_name
    return away_name
