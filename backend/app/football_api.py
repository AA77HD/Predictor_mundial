import os
import httpx
from typing import Any

RAPIDAPI_HOST = "api-football-v1.p.rapidapi.com"
BASE_URL = f"https://{RAPIDAPI_HOST}/v3"


def _headers() -> dict:
    key = os.getenv("RAPIDAPI_KEY", "")
    return {
        "X-RapidAPI-Key": key,
        "X-RapidAPI-Host": RAPIDAPI_HOST,
    }


async def fetch_last_matches(team_id: int, last: int = 15) -> list[dict[str, Any]]:
    """Fetch last N fixtures for a team including statistics."""
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(
            f"{BASE_URL}/fixtures",
            headers=_headers(),
            params={
                "team": team_id,
                "last": last,
                "status": "FT",
            },
        )
        resp.raise_for_status()
        data = resp.json()
        fixtures = data.get("response", [])

    # Fetch stats for each fixture
    enriched = []
    async with httpx.AsyncClient(timeout=30) as client:
        for fixture in fixtures:
            fix_id = fixture["fixture"]["id"]
            stats_resp = await client.get(
                f"{BASE_URL}/fixtures/statistics",
                headers=_headers(),
                params={"fixture": fix_id, "team": team_id},
            )
            if stats_resp.status_code == 200:
                stats_data = stats_resp.json().get("response", [])
                stats = _parse_stats(stats_data)
            else:
                stats = {}
            enriched.append({**fixture, "team_stats": stats})
    return enriched


async def fetch_team_info(team_id: int) -> dict[str, Any]:
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(
            f"{BASE_URL}/teams",
            headers=_headers(),
            params={"id": team_id},
        )
        resp.raise_for_status()
        data = resp.json()
        teams = data.get("response", [])
        if teams:
            return teams[0]["team"]
    return {}


def _parse_stats(stats_response: list) -> dict:
    """Flatten the statistics array into a dict."""
    result = {}
    for team_block in stats_response:
        for stat in team_block.get("statistics", []):
            key = stat["type"]
            value = stat["value"]
            if value is None:
                value = 0
            elif isinstance(value, str) and value.endswith("%"):
                try:
                    value = float(value.rstrip("%"))
                except ValueError:
                    value = 0.0
            result[key] = value
    return result
