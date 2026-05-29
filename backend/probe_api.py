"""
Run from backend/ directory:
    python probe_api.py

Requires: pip install httpx python-dotenv
Reads credentials from .env
"""

import asyncio
import httpx
import json
import os
import sys
from dotenv import load_dotenv

load_dotenv()

KEY  = os.getenv("RAPIDAPI_KEY", "")
HOST = os.getenv("RAPIDAPI_HOST", "free-api-live-football-data.p.rapidapi.com")
BASE = os.getenv("RAPIDAPI_BASE_URL", "https://free-api-live-football-data.p.rapidapi.com")
HEADERS = {"X-RapidAPI-Key": KEY, "X-RapidAPI-Host": HOST}

SEP = "=" * 70


async def get(client: httpx.AsyncClient, path: str, params: dict = {}) -> tuple[int, dict | str]:
    r = await client.get(f"{BASE}{path}", headers=HEADERS, params=params)
    try:
        return r.status_code, r.json()
    except Exception:
        return r.status_code, r.text


def jprint(data, max_chars=3000):
    s = json.dumps(data, indent=2, ensure_ascii=False)
    if len(s) > max_chars:
        print(s[:max_chars])
        print(f"\n... [truncated — {len(s)} total chars] ...")
    else:
        print(s)


async def main():
    async with httpx.AsyncClient(timeout=30) as client:

        # ── STEP 1: Full leagues list ────────────────────────────────────────
        print(f"\n{SEP}")
        print("STEP 1 — /football-get-all-leagues (FULL RESPONSE)")
        print(SEP)

        status, data = await get(client, "/football-get-all-leagues")
        print(f"Status: {status}\n")
        if status == 200:
            # Print full JSON (no truncation for this one — user needs it)
            print(json.dumps(data, indent=2, ensure_ascii=False))

            # Search for World Cup / FIFA
            print(f"\n{SEP}")
            print("STEP 1b — Searching for 'world cup' / 'FIFA' in response")
            print(SEP)
            raw_str = json.dumps(data).lower()
            # Try to walk the structure
            leagues = []
            if isinstance(data, dict):
                for key in ("response", "data", "leagues", "result"):
                    if key in data:
                        leagues = data[key]
                        break
                if not leagues:
                    leagues = list(data.values())[0] if data else []
            elif isinstance(data, list):
                leagues = data

            found = []
            for item in (leagues if isinstance(leagues, list) else []):
                name = str(item).lower()
                if "world" in name or "fifa" in name or "mundial" in name:
                    found.append(item)

            if found:
                print(f"Found {len(found)} World Cup related league(s):")
                print(json.dumps(found, indent=2, ensure_ascii=False))
            else:
                print("No 'world cup' / 'FIFA' match found — check full response above manually")
        else:
            print(f"Error: {data}")
            sys.exit(1)

        # ── STEP 2: Team endpoint patterns ──────────────────────────────────
        print(f"\n{SEP}")
        print("STEP 2 — Brute-force team endpoints (Brazil teamId candidates)")
        print(SEP)

        # Brazil's likely fotmob IDs: 239070 (fotmob national), or try small IDs
        brazil_ids  = [239070, 39, 6, 1, 58, 4755]
        arg_ids     = [239066, 37, 6, 26, 4756]

        team_patterns = [
            "/football-get-team-details",
            "/football-get-team",
            "/football-get-team-info",
            "/football-get-team-form",
            "/football-get-team-statistics",
            "/football-get-team-fixtures",
            "/football-get-team-last-fixtures",
            "/football-get-last-fixtures",
            "/football-get-team-matches",
        ]

        # Try each pattern with id= and teamId= variants, first Brazil candidate
        working_team_endpoints = []
        for pattern in team_patterns:
            for param_name in ("id", "teamId"):
                for tid in [brazil_ids[0], brazil_ids[1]]:
                    status, resp = await get(client, pattern, {param_name: tid})
                    label = f"{pattern} ?{param_name}={tid}"
                    if status == 200:
                        print(f"\n✅ [{status}] {label}")
                        jprint(resp, 1500)
                        working_team_endpoints.append((pattern, param_name, tid, resp))
                        break  # found working param name, skip other tid
                    elif status == 404:
                        print(f"⚠️  [404] {label}")
                    elif status == 422:
                        print(f"⚠️  [422] {label}  (wrong param?)")
                    # skip 403 silently
                if status == 200:
                    break

        # ── STEP 3: Fixtures / matches endpoint patterns ─────────────────────
        print(f"\n{SEP}")
        print("STEP 3 — Brute-force fixtures endpoints")
        print(SEP)

        fixture_patterns = [
            "/football-get-league-fixtures",
            "/football-get-league-matches",
            "/football-get-matches-by-league",
            "/football-get-fixtures-by-league",
            "/football-get-fixtures",
            "/football-get-recent-fixtures",
            "/football-get-team-recent-form",
        ]

        # Try with league id=1 as a placeholder (will need real id after step 1)
        for pattern in fixture_patterns:
            for param_name in ("id", "leagueId"):
                status, resp = await get(client, pattern, {param_name: 1})
                label = f"{pattern} ?{param_name}=1"
                if status == 200:
                    print(f"\n✅ [{status}] {label}")
                    jprint(resp, 1000)
                elif status == 404:
                    print(f"⚠️  [404] {label}")
                elif status == 422:
                    print(f"⚠️  [422] {label}")
                # skip 403

        # ── STEP 4: Try fixture stats endpoint ───────────────────────────────
        print(f"\n{SEP}")
        print("STEP 4 — Fixture statistics endpoint patterns")
        print(SEP)

        stat_patterns = [
            "/football-get-fixture-statistics",
            "/football-get-match-statistics",
            "/football-get-match-stats",
            "/football-get-event-statistics",
        ]
        for pattern in stat_patterns:
            for param_name in ("id", "fixtureId", "matchId"):
                status, resp = await get(client, pattern, {param_name: 1})
                label = f"{pattern} ?{param_name}=1"
                if status == 200:
                    print(f"\n✅ [{status}] {label}")
                    jprint(resp, 800)
                elif status == 404:
                    print(f"⚠️  [404] {label}")

        # ── Summary ──────────────────────────────────────────────────────────
        print(f"\n{SEP}")
        print("DONE — Paste this full output back to Claude")
        print(SEP)


if __name__ == "__main__":
    asyncio.run(main())
