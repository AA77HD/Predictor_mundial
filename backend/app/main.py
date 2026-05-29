import json
import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .database import get_connection, init_db
from .football_api import fetch_last_matches, fetch_team_info
from .classifier import aggregate_stats, classify_style
from .predictor import predict_match

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Predictor Mundial 2026",
    description="Predicción de partidos del Mundial 2026 basada en estilos de juego",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class PredictRequest(BaseModel):
    team_home_id: int
    team_away_id: int


async def _build_team_profile(team_id: int) -> dict:
    """Return team profile from cache or fetch from API."""
    conn = get_connection()
    try:
        row = conn.execute(
            """SELECT data_json FROM team_cache
               WHERE team_id = ?
               AND cached_at > DATETIME('now', '-24 hours')""",
            (team_id,),
        ).fetchone()
        if row:
            return json.loads(row["data_json"])

        # Fetch from API
        matches = await fetch_last_matches(team_id, last=15)
        team_info = await fetch_team_info(team_id)

        avg = aggregate_stats(matches)
        style, poss_score = classify_style(avg)

        profile = {
            "id": team_id,
            "nombre": team_info.get("name", f"Equipo {team_id}"),
            "logo": team_info.get("logo", ""),
            "estilo": style,
            "puntaje_posesion": poss_score,
            "estadisticas": avg,
            "partidos_analizados": len(matches),
        }

        conn.execute(
            """INSERT OR REPLACE INTO team_cache (team_id, team_name, data_json, cached_at)
               VALUES (?, ?, ?, DATETIME('now'))""",
            (team_id, profile["nombre"], json.dumps(profile)),
        )
        conn.commit()
        return profile
    finally:
        conn.close()


@app.get("/team/{team_id}/profile", summary="Perfil de equipo")
async def get_team_profile(team_id: int):
    """Devuelve el perfil de estilo de juego de un equipo."""
    if not os.getenv("RAPIDAPI_KEY"):
        raise HTTPException(
            status_code=503,
            detail="RAPIDAPI_KEY no configurada. Revisa el archivo .env",
        )
    try:
        return await _build_team_profile(team_id)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Error al obtener datos: {exc}") from exc


@app.post("/predict", summary="Predecir partido")
async def predict(req: PredictRequest):
    """Predice el resultado de un partido entre dos equipos."""
    if not os.getenv("RAPIDAPI_KEY"):
        raise HTTPException(
            status_code=503,
            detail="RAPIDAPI_KEY no configurada. Revisa el archivo .env",
        )

    # Check prediction cache
    conn = get_connection()
    try:
        cached = conn.execute(
            """SELECT result_json FROM prediction_cache
               WHERE team_home = ? AND team_away = ?
               AND cached_at > DATETIME('now', '-24 hours')""",
            (req.team_home_id, req.team_away_id),
        ).fetchone()
        if cached:
            return json.loads(cached["result_json"])
    finally:
        conn.close()

    try:
        home_profile, away_profile = await _build_team_profile(req.team_home_id), None
        away_profile = await _build_team_profile(req.team_away_id)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Error al obtener perfiles: {exc}") from exc

    result = predict_match(home_profile, away_profile)

    conn = get_connection()
    try:
        conn.execute(
            """INSERT OR REPLACE INTO prediction_cache (team_home, team_away, result_json, cached_at)
               VALUES (?, ?, ?, DATETIME('now'))""",
            (req.team_home_id, req.team_away_id, json.dumps(result)),
        )
        conn.commit()
    finally:
        conn.close()

    return result


@app.get("/health")
async def health():
    return {"estado": "ok", "version": "1.0.0"}


@app.delete("/cache/{team_id}", summary="Limpiar caché de equipo")
async def clear_cache(team_id: int):
    """Elimina el caché de un equipo para forzar actualización."""
    conn = get_connection()
    try:
        conn.execute("DELETE FROM team_cache WHERE team_id = ?", (team_id,))
        conn.execute(
            "DELETE FROM prediction_cache WHERE team_home = ? OR team_away = ?",
            (team_id, team_id),
        )
        conn.commit()
    finally:
        conn.close()
    return {"mensaje": f"Caché del equipo {team_id} eliminado"}
