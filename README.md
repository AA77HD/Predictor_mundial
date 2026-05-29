# ⚽ Predictor Mundial 2026

Aplicación web para predecir resultados de partidos del Mundial 2026 basada en el análisis de estilos de juego de cada selección.

## Estructura del Proyecto

```
Predictor_mundial/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI entrypoint
│   │   ├── database.py      # SQLite con caché 24h
│   │   ├── football_api.py  # Cliente API-Football (RapidAPI)
│   │   ├── classifier.py    # Clasificador de estilos de juego
│   │   └── predictor.py     # Matriz de enfrentamientos y predicción
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── components/
│   │   │   ├── TeamSelector.js   # Selector de equipos con búsqueda
│   │   │   ├── StyleCard.js      # Tarjeta de perfil con gráfico radar
│   │   │   └── PredictionPanel.js # Panel de predicción con gráficos
│   │   ├── App.js
│   │   ├── api.js
│   │   └── index.js
│   └── package.json
└── README.md
```

## Configuración

### 1. Clave de API

1. Regístrate en [RapidAPI](https://rapidapi.com) y suscríbete a **API-Football**
2. Copia tu clave de API
3. Configura el backend:

```bash
cd backend
cp .env.example .env
# Edita .env y reemplaza "tu_clave_aqui" con tu clave de RapidAPI
```

Tu archivo `.env` debe verse así:
```
RAPIDAPI_KEY=abc123xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### 2. Backend (Python + FastAPI)

**Requisitos:** Python 3.11+

```bash
cd backend
python -m venv venv
source venv/bin/activate   # En Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

El API estará disponible en: `http://localhost:8000`
Documentación interactiva: `http://localhost:8000/docs`

### 3. Frontend (React)

**Requisitos:** Node.js 18+

```bash
cd frontend
npm install
npm start
```

La app estará disponible en: `http://localhost:3000`

---

## Endpoints de la API

| Método | Ruta | Descripción |
|--------|------|-------------|
| `GET` | `/team/{id}/profile` | Perfil de estilo de juego de un equipo |
| `POST` | `/predict` | Predicción de un partido |
| `DELETE` | `/cache/{team_id}` | Limpiar caché de un equipo |
| `GET` | `/health` | Estado del servicio |

### Ejemplo: Predecir un partido

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"team_home_id": 6, "team_away_id": 10}'
```

**Respuesta:**
```json
{
  "equipo_local": "Argentina",
  "equipo_visitante": "Francia",
  "estilo_local": "Posesión",
  "estilo_visitante": "Mixto",
  "probabilidad_local": 52.1,
  "probabilidad_empate": 26.3,
  "probabilidad_visitante": 21.6,
  "marcador_predicho": "2 - 1",
  "ganador_predicho": "Argentina",
  "confianza": 52.1,
  "goles_esperados_local": 1.85,
  "goles_esperados_visitante": 1.42
}
```

---

## Lógica de Predicción

### 1. Recopilación de datos
Se obtienen los últimos **15 partidos** de cada equipo vía API-Football, incluyendo:
- Posesión de balón (%)
- Corners (promedio)
- Faltas (promedio)
- Goles a favor y en contra (promedio)
- Remates al arco (promedio)

### 2. Clasificación de estilo

Cada equipo recibe una puntuación basada en pesos:

| Métrica | Peso | Indica |
|---------|------|--------|
| Posesión % | 70% | → Posesión |
| Corners (inverso) | 15% | → Posesión |
| Faltas (inverso) | 15% | → Posesión |

**Umbrales:**
- Puntuación ≥ 0.60 → **Posesión**
- Puntuación directo ≥ 0.55 → **Juego Directo**
- Resto → **Mixto**

### 3. Matriz de enfrentamientos

| Local \ Visitante | Posesión | Mixto | Juego Directo |
|-------------------|----------|-------|---------------|
| **Posesión**      | 50%      | 55%   | 62%           |
| **Mixto**         | 45%      | 50%   | 55%           |
| **Juego Directo** | 38%      | 45%   | 50%           |

Se aplica un **+5% de ventaja local** sobre la probabilidad base.

---

## Caché SQLite

- Los perfiles de equipo se almacenan durante **24 horas**
- Las predicciones también se cachean durante 24 horas
- Para forzar actualización: `DELETE /cache/{team_id}`

## IDs de equipos (referencia rápida)

| Equipo | ID |
|--------|----|
| Argentina | 6 |
| Brasil | 1 |
| España | 9 |
| Francia | 10 |
| Alemania | 21 |
| Inglaterra | 26 |
| Portugal | 2 |

Para obtener el ID de cualquier equipo, consulta la documentación de API-Football.
