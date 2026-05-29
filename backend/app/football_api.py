"""
Client for "Free API Live Football Data" on RapidAPI.
Host: free-api-live-football-data.p.rapidapi.com

Endpoint groups available: Leagues, Teams, Fixtures, Statistics,
Events/Matches, Head to Head, Standings.

Run  python -m app.football_api  to probe and print raw JSON responses
for leagues search, Brazil fixtures, and Argentina fixtures.
"""

import os
import json
import httpx
from typing import Any

BASE_URL = os.getenv("RAPIDAPI_BASE_URL", "https://free-api-live-football-data.p.rapidapi.com")
RAPIDAPI_HOST = os.getenv("RAPIDAPI_HOST", "free-api-live-football-data.p.rapidapi.com")


def _headers() -> dict:
    return {
        "X-RapidAPI-Key": os.getenv("RAPIDAPI_KEY", ""),
        "X-RapidAPI-Host": RAPIDAPI_HOST,
    }


# ---------------------------------------------------------------------------
# Low-level GET helper
# ---------------------------------------------------------------------------

async def _get(path: str, params: dict | None = None) -> dict[str, Any]:
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(
            f"{BASE_URL}{path}",
            headers=_headers(),
            params=params or {},
        )
        resp.raise_for_status()
        return resp.json()


# ---------------------------------------------------------------------------
# Leagues
# ---------------------------------------------------------------------------

async def search_league(name: str) -> dict[str, Any]:
    """Search leagues by name, e.g. 'World Cup'."""
    return await _get("/football-get-leagues", {"name": name})


async def get_league_by_id(league_id: int) -> dict[str, Any]:
    return await _get("/football-get-league", {"leagueId": league_id})


# ---------------------------------------------------------------------------
# Teams
# ---------------------------------------------------------------------------

async def search_team(name: str) -> dict[str, Any]:
    """Search for a team by name."""
    return await _get("/football-search-team", {"teamName": name})


async def get_team(team_id: int) -> dict[str, Any]:
    return await _get("/football-get-team", {"teamId": team_id})


async def get_league_teams(league_id: int) -> dict[str, Any]:
    return await _get("/football-get-league-teams", {"leagueId": league_id})


# ---------------------------------------------------------------------------
# Fixtures / Matches
# ---------------------------------------------------------------------------

async def get_team_fixtures(team_id: int, last: int = 15) -> dict[str, Any]:
    """Get last N finished fixtures for a team."""
    return await _get("/football-get-team-fixtures", {"teamId": team_id, "last": last})


async def get_league_fixtures(league_id: int, season: int | None = None) -> dict[str, Any]:
    params: dict = {"leagueId": league_id}
    if season:
        params["season"] = season
    return await _get("/football-get-league-fixtures", params)


async def get_fixture(fixture_id: int) -> dict[str, Any]:
    return await _get("/football-get-fixture", {"fixtureId": fixture_id})


# ---------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------

async def get_fixture_statistics(fixture_id: int) -> dict[str, Any]:
    return await _get("/football-get-fixture-statistics", {"fixtureId": fixture_id})


async def get_team_statistics(team_id: int, league_id: int, season: int | None = None) -> dict[str, Any]:
    params: dict = {"teamId": team_id, "leagueId": league_id}
    if season:
        params["season"] = season
    return await _get("/football-get-team-statistics", params)


# ---------------------------------------------------------------------------
# Head to Head
# ---------------------------------------------------------------------------

async def get_head_to_head(team1_id: int, team2_id: int) -> dict[str, Any]:
    return await _get("/football-get-headtohead", {"team1Id": team1_id, "team2Id": team2_id})


# ---------------------------------------------------------------------------
# Standings
# ---------------------------------------------------------------------------

async def get_standings(league_id: int, season: int | None = None) -> dict[str, Any]:
    params: dict = {"leagueId": league_id}
    if season:
        params["season"] = season
    return await _get("/football-get-standings", params)


# ---------------------------------------------------------------------------
# High-level helpers used by the predictor
# ---------------------------------------------------------------------------

def _parse_fixture_stats(raw: dict, team_id: int) -> dict:
    """
    Normalise fixture statistics from this API's response shape into our
    internal format:
      possession, corners, fouls, shots_on_target, goals_for, goals_against
    """
    # Try to find the stats block for our team
    stats_list = raw.get("response", raw.get("data", raw.get("statistics", [])))

    # Flatten if nested
    if isinstance(stats_list, dict):
        stats_list = list(stats_list.values())

    result = {}
    for block in stats_list:
        if not isinstance(block, dict):
            continue
        block_team_id = (
            block.get("teamId")
            or block.get("team", {}).get("id")
            or block.get("team_id")
        )
        if block_team_id and int(block_team_id) != int(team_id):
            continue

        stats = block.get("statistics", block.get("stats", block))
        if isinstance(stats, list):
            for s in stats:
                key = s.get("type", s.get("name", ""))
                val = s.get("value", s.get("stat", 0))
                result[_normalise_key(key)] = _parse_value(val)
        elif isinstance(stats, dict):
            for k, v in stats.items():
                result[_normalise_key(k)] = _parse_value(v)

    return result


def _normalise_key(raw: str) -> str:
    mapping = {
        "ball possession": "Ball Possession",
        "possession": "Ball Possession",
        "corner kicks": "Corner Kicks",
        "corners": "Corner Kicks",
        "fouls": "Fouls",
        "shots on goal": "Shots on Goal",
        "shots on target": "Shots on Goal",
        "total shots on target": "Shots on Goal",
    }
    return mapping.get(raw.lower().strip(), raw)


def _parse_value(v: Any) -> float:
    if v is None:
        return 0.0
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        v = v.strip().rstrip("%")
        try:
            return float(v)
        except ValueError:
            return 0.0
    return 0.0


def _extract_goals(fixture_raw: dict, team_id: int) -> tuple[int, int]:
    """Return (goals_for, goals_against) for team_id from a fixture object."""
    goals = fixture_raw.get("goals", fixture_raw.get("score", {}))
    home_id = (
        fixture_raw.get("teams", {}).get("home", {}).get("id")
        or fixture_raw.get("homeTeamId")
    )
    home_goals = int(goals.get("home", goals.get("homeScore", 0)) or 0)
    away_goals = int(goals.get("away", goals.get("awayScore", 0)) or 0)
    if home_id and int(home_id) == int(team_id):
        return home_goals, away_goals
    return away_goals, home_goals


async def fetch_last_matches(team_id: int, last: int = 15) -> list[dict[str, Any]]:
    """
    Fetch the last N finished matches for a team, enriched with per-match
    statistics, normalised to the internal format expected by classifier.py.
    """
    raw = await get_team_fixtures(team_id, last=last)
    fixtures = raw.get("response", raw.get("data", raw.get("fixtures", raw)))

    if isinstance(fixtures, dict):
        # Some APIs wrap in {"fixtures": [...]}
        fixtures = fixtures.get("fixtures", list(fixtures.values()))

    if not isinstance(fixtures, list):
        return []

    enriched: list[dict] = []
    async with httpx.AsyncClient(timeout=30) as client:
        for fix in fixtures[:last]:
            fix_id = (
                fix.get("fixtureId")
                or fix.get("fixture", {}).get("id")
                or fix.get("id")
            )
            # Fetch per-match statistics
            team_stats: dict = {}
            if fix_id:
                try:
                    stats_resp = await client.get(
                        f"{BASE_URL}/football-get-fixture-statistics",
                        headers=_headers(),
                        params={"fixtureId": fix_id},
                    )
                    if stats_resp.status_code == 200:
                        team_stats = _parse_fixture_stats(stats_resp.json(), team_id)
                except Exception:
                    pass

            gf, ga = _extract_goals(fix, team_id)

            enriched.append({
                "fixture_id": fix_id,
                "team_stats": team_stats,
                "goals": {"for": gf, "against": ga},
                # Keep the raw fixture for debugging
                "_raw": fix,
            })

    return enriched


async def fetch_team_info(team_id: int) -> dict[str, Any]:
    """Return {"name": ..., "logo": ...} for a team."""
    raw = await get_team(team_id)
    team = raw.get("response", raw.get("data", raw.get("team", raw)))
    if isinstance(team, list) and team:
        team = team[0]
    if isinstance(team, dict):
        return {
            "name": team.get("name", team.get("teamName", f"Equipo {team_id}")),
            "logo": team.get("logo", team.get("crest", team.get("image", ""))),
        }
    return {"name": f"Equipo {team_id}", "logo": ""}


# ---------------------------------------------------------------------------
# CLI probe — run with:  python -m app.football_api
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import asyncio
    from dotenv import load_dotenv
    load_dotenv()

    ENDPOINTS_TO_PROBE = [
        # Leagues
        ("/football-get-leagues", {}),
        ("/football-get-all-leagues", {}),
        ("/football-search-league", {"name": "World Cup"}),
        ("/football-get-league-list", {}),
        ("/football-search-leagues", {"query": "World Cup"}),
        ("/football-get-league", {"leagueId": 1}),
        # Teams
        ("/football-search-team", {"teamName": "Brazil"}),
        ("/football-get-team", {"teamId": 6}),
        # Fixtures
        ("/football-get-team-fixtures", {"teamId": 6, "last": 3}),
        ("/football-get-team-last-fixtures", {"teamId": 6}),
        ("/football-get-fixtures-by-team", {"teamId": 6}),
    ]

    async def probe():
        print(f"\n{'='*60}")
        print(f"Probing: {BASE_URL}")
        print(f"Key: ...{os.getenv('RAPIDAPI_KEY','')[-8:]}")
        print(f"{'='*60}\n")

        async with httpx.AsyncClient(timeout=15) as client:
            for path, params in ENDPOINTS_TO_PROBE:
                url = f"{BASE_URL}{path}"
                try:
                    r = await client.get(url, headers=_headers(), params=params)
                    status = r.status_code
                    body = r.text[:300]
                    print(f"[{status}] {path}  params={params}")
                    if status == 200:
                        print("  ✅ RESPONSE:")
                        try:
                            print(json.dumps(r.json(), indent=2, ensure_ascii=False)[:1000])
                        except Exception:
                            print(f"  {body}")
                    elif status == 403:
                        deny = r.headers.get("x-deny-reason", "")
                        print(f"  ❌ 403 {deny}")
                    elif status == 404:
                        print(f"  ⚠️  404 Not Found")
                    else:
                        print(f"  ⚠️  {body[:200]}")
                except Exception as e:
                    print(f"  💥 Exception: {e}")
                print()

    asyncio.run(probe())
