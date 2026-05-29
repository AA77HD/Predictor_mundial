import React from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from 'recharts';

const CONFIDENCE_COLOR = (score) => {
  if (score >= 70) return '#10b981';
  if (score >= 50) return '#f59e0b';
  return '#ef4444';
};

export default function PredictionPanel({ prediction }) {
  if (!prediction) return null;

  const probData = [
    { name: prediction.equipo_local, value: prediction.probabilidad_local, color: '#10b981' },
    { name: 'Empate', value: prediction.probabilidad_empate, color: '#6366f1' },
    { name: prediction.equipo_visitante, value: prediction.probabilidad_visitante, color: '#f59e0b' },
  ];

  const confColor = CONFIDENCE_COLOR(prediction.confianza);

  return (
    <div className="rounded-2xl border border-gray-700 bg-gray-900 p-6 flex flex-col gap-6">
      <h2 className="text-xl font-bold text-white text-center">⚽ Predicción del Partido</h2>

      {/* Scoreline */}
      <div className="flex items-center justify-center gap-6">
        <div className="text-center">
          <p className="text-sm text-gray-400 mb-1">{prediction.equipo_local}</p>
          <p className="text-xs text-emerald-400">{prediction.estilo_local}</p>
        </div>
        <div className="text-center">
          <div className="bg-gray-800 border border-gray-600 rounded-2xl px-8 py-4">
            <p className="text-4xl font-black text-white tracking-widest">
              {prediction.marcador_predicho}
            </p>
          </div>
          <p className="text-sm text-gray-400 mt-2">Marcador predicho</p>
        </div>
        <div className="text-center">
          <p className="text-sm text-gray-400 mb-1">{prediction.equipo_visitante}</p>
          <p className="text-xs text-amber-400">{prediction.estilo_visitante}</p>
        </div>
      </div>

      {/* Winner Badge */}
      <div className="text-center">
        <span className="inline-block px-6 py-2 rounded-full text-sm font-bold bg-white/10 border border-white/20 text-white">
          Favorito: {prediction.ganador_predicho}
        </span>
      </div>

      {/* Confidence */}
      <div className="flex flex-col items-center gap-2">
        <p className="text-sm text-gray-400">Confianza de predicción</p>
        <div className="relative w-32 h-32">
          <svg viewBox="0 0 120 120" className="w-full h-full -rotate-90">
            <circle cx="60" cy="60" r="50" fill="none" stroke="#374151" strokeWidth="10" />
            <circle
              cx="60" cy="60" r="50"
              fill="none"
              stroke={confColor}
              strokeWidth="10"
              strokeDasharray={`${(prediction.confianza / 100) * 314} 314`}
              strokeLinecap="round"
              className="transition-all duration-1000"
            />
          </svg>
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <span className="text-2xl font-black" style={{ color: confColor }}>
              {prediction.confianza}%
            </span>
          </div>
        </div>
      </div>

      {/* Probability Bar Chart */}
      <div>
        <p className="text-sm text-gray-400 mb-3 text-center">Probabilidades (%)</p>
        <div className="h-44">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={probData} margin={{ top: 5, right: 10, left: -20, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="name" tick={{ fill: '#9ca3af', fontSize: 11 }} />
              <YAxis domain={[0, 100]} tick={{ fill: '#9ca3af', fontSize: 11 }} />
              <Tooltip
                contentStyle={{ background: '#1f2937', border: 'none', borderRadius: '8px' }}
                formatter={(v) => [`${v}%`]}
              />
              <Bar dataKey="value" radius={[6, 6, 0, 0]}>
                {probData.map((entry, i) => (
                  <Cell key={i} fill={entry.color} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* xG */}
      <div className="grid grid-cols-2 gap-4">
        <div className="bg-gray-800 rounded-xl p-3 text-center">
          <p className="text-xs text-gray-400 mb-1">Goles esperados (Local)</p>
          <p className="text-2xl font-bold text-emerald-400">{prediction.goles_esperados_local}</p>
        </div>
        <div className="bg-gray-800 rounded-xl p-3 text-center">
          <p className="text-xs text-gray-400 mb-1">Goles esperados (Visitante)</p>
          <p className="text-2xl font-bold text-amber-400">{prediction.goles_esperados_visitante}</p>
        </div>
      </div>
    </div>
  );
}
