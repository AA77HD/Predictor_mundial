import React, { useState } from 'react';
import TeamSelector from './components/TeamSelector';
import StyleCard from './components/StyleCard';
import PredictionPanel from './components/PredictionPanel';
import { fetchTeamProfile, predictMatch } from './api';

export default function App() {
  const [homeId, setHomeId] = useState(null);
  const [awayId, setAwayId] = useState(null);
  const [homeProfile, setHomeProfile] = useState(null);
  const [awayProfile, setAwayProfile] = useState(null);
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  async function handlePredict() {
    if (!homeId || !awayId) {
      setError('Por favor selecciona ambos equipos.');
      return;
    }
    if (homeId === awayId) {
      setError('Los equipos deben ser diferentes.');
      return;
    }
    setError('');
    setLoading(true);
    setPrediction(null);
    setHomeProfile(null);
    setAwayProfile(null);
    try {
      const [home, away, pred] = await Promise.all([
        fetchTeamProfile(homeId),
        fetchTeamProfile(awayId),
        predictMatch(homeId, awayId),
      ]);
      setHomeProfile(home);
      setAwayProfile(away);
      setPrediction(pred);
    } catch (e) {
      const msg = e.response?.data?.detail || e.message || 'Error al conectar con el servidor.';
      setError(`Error: ${msg}`);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen bg-gray-950 text-white">
      {/* Header */}
      <header className="bg-gradient-to-r from-emerald-900 via-gray-900 to-indigo-900 border-b border-gray-800 py-6 px-4">
        <div className="max-w-6xl mx-auto flex items-center gap-4">
          <span className="text-4xl">🏆</span>
          <div>
            <h1 className="text-2xl font-black tracking-tight text-white">
              Predictor Mundial 2026
            </h1>
            <p className="text-sm text-gray-400">
              Predicción basada en estilos de juego · Análisis de últimos 15 partidos
            </p>
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-4 py-8 flex flex-col gap-8">
        {/* Team Selection */}
        <section className="bg-gray-900 rounded-2xl border border-gray-800 p-6">
          <h2 className="text-lg font-bold text-white mb-6">Selecciona los Equipos</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <TeamSelector label="Equipo Local" value={homeId} onChange={setHomeId} />
            <TeamSelector label="Equipo Visitante" value={awayId} onChange={setAwayId} />
          </div>

          {error && (
            <div className="mt-4 px-4 py-3 rounded-lg bg-red-900/40 border border-red-700 text-red-300 text-sm">
              {error}
            </div>
          )}

          <div className="mt-6 flex justify-center">
            <button
              onClick={handlePredict}
              disabled={loading}
              className="px-8 py-3 bg-emerald-600 hover:bg-emerald-500 disabled:bg-gray-700 disabled:cursor-not-allowed rounded-xl font-bold text-white transition-all duration-200 shadow-lg shadow-emerald-900/50 text-base"
            >
              {loading ? (
                <span className="flex items-center gap-2">
                  <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24" fill="none">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z" />
                  </svg>
                  Analizando...
                </span>
              ) : (
                '⚽ Predecir Partido'
              )}
            </button>
          </div>
        </section>

        {/* Results */}
        {(homeProfile || awayProfile || prediction) && (
          <>
            {/* Style Cards */}
            <section>
              <h2 className="text-lg font-bold text-white mb-4">Perfil de Estilos de Juego</h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <StyleCard profile={homeProfile} side="home" />
                <StyleCard profile={awayProfile} side="away" />
              </div>
            </section>

            {/* Prediction Panel */}
            {prediction && (
              <section>
                <h2 className="text-lg font-bold text-white mb-4">Resultado de la Predicción</h2>
                <PredictionPanel prediction={prediction} />
              </section>
            )}

            {/* Methodology Note */}
            <section className="bg-gray-900/50 rounded-xl border border-gray-800 p-4">
              <h3 className="text-sm font-semibold text-gray-300 mb-2">📊 Metodología</h3>
              <p className="text-xs text-gray-500 leading-relaxed">
                La predicción analiza los últimos 15 partidos de cada equipo. Clasifica el estilo de juego
                según posesión ponderada (70%), corners (15%) y faltas (15%). Luego cruza los estilos con
                una matriz de enfrentamiento para calcular probabilidades. Se aplica una ventaja del 5%
                para el equipo local.
              </p>
            </section>
          </>
        )}
      </main>

      <footer className="mt-8 py-4 text-center text-xs text-gray-600 border-t border-gray-800">
        Predictor Mundial 2026 · Datos vía API-Football (RapidAPI) · Solo con fines informativos
      </footer>
    </div>
  );
}
