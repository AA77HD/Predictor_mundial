import React from 'react';
import {
  RadarChart,
  Radar,
  PolarGrid,
  PolarAngleAxis,
  ResponsiveContainer,
  Tooltip,
} from 'recharts';

const STYLE_CONFIG = {
  'Posesión': {
    color: '#10b981',
    bg: 'from-emerald-900/40 to-emerald-800/20',
    border: 'border-emerald-600',
    icon: '🎯',
    desc: 'Dominio del balón, construcción pausada y presión alta.',
  },
  'Juego Directo': {
    color: '#f59e0b',
    bg: 'from-amber-900/40 to-amber-800/20',
    border: 'border-amber-600',
    icon: '⚡',
    desc: 'Transiciones rápidas, balones largos y juego físico.',
  },
  'Mixto': {
    color: '#6366f1',
    bg: 'from-indigo-900/40 to-indigo-800/20',
    border: 'border-indigo-600',
    icon: '⚖️',
    desc: 'Equilibrio entre posesión y verticalidad según el rival.',
  },
};

function StatBar({ label, value, max, color }) {
  const pct = Math.min((value / max) * 100, 100);
  return (
    <div className="flex flex-col gap-1">
      <div className="flex justify-between text-xs text-gray-400">
        <span>{label}</span>
        <span className="text-white font-medium">{value}</span>
      </div>
      <div className="h-1.5 bg-gray-700 rounded-full overflow-hidden">
        <div
          className="h-full rounded-full transition-all duration-700"
          style={{ width: `${pct}%`, backgroundColor: color }}
        />
      </div>
    </div>
  );
}

export default function StyleCard({ profile, side }) {
  if (!profile) return null;

  const cfg = STYLE_CONFIG[profile.estilo] || STYLE_CONFIG['Mixto'];
  const stats = profile.estadisticas;

  const radarData = [
    { stat: 'Posesión', value: stats.possession },
    { stat: 'Corners', value: stats.corners * 8 },
    { stat: 'Faltas', value: stats.fouls * 4 },
    { stat: 'Goles Marcados', value: stats.goals_for * 20 },
    { stat: 'Remates al Arco', value: stats.shots_on_target * 8 },
  ];

  return (
    <div
      className={`rounded-2xl border ${cfg.border} bg-gradient-to-br ${cfg.bg} p-5 flex flex-col gap-4`}
    >
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <p className="text-xs text-gray-400 uppercase tracking-wider mb-1">
            {side === 'home' ? 'Local' : 'Visitante'}
          </p>
          <div className="flex items-center gap-2">
            {profile.logo && (
              <img src={profile.logo} alt={profile.nombre} className="w-8 h-8 object-contain" />
            )}
            <h3 className="text-lg font-bold text-white">{profile.nombre}</h3>
          </div>
        </div>
        <div className="text-right">
          <span className="text-3xl">{cfg.icon}</span>
        </div>
      </div>

      {/* Style Badge */}
      <div className="flex items-center gap-2">
        <span
          className="px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider"
          style={{ backgroundColor: cfg.color + '33', color: cfg.color, border: `1px solid ${cfg.color}` }}
        >
          {profile.estilo}
        </span>
        <span className="text-xs text-gray-400">{cfg.desc}</span>
      </div>

      {/* Radar Chart */}
      <div className="h-44">
        <ResponsiveContainer width="100%" height="100%">
          <RadarChart data={radarData} outerRadius={60}>
            <PolarGrid stroke="#374151" />
            <PolarAngleAxis dataKey="stat" tick={{ fill: '#9ca3af', fontSize: 10 }} />
            <Radar
              dataKey="value"
              stroke={cfg.color}
              fill={cfg.color}
              fillOpacity={0.2}
              strokeWidth={2}
            />
            <Tooltip
              contentStyle={{ background: '#1f2937', border: 'none', borderRadius: '8px' }}
              labelStyle={{ color: '#e5e7eb' }}
            />
          </RadarChart>
        </ResponsiveContainer>
      </div>

      {/* Stats */}
      <div className="flex flex-col gap-2">
        <StatBar label="Posesión %" value={stats.possession} max={70} color={cfg.color} />
        <StatBar label="Corners (promedio)" value={stats.corners} max={12} color={cfg.color} />
        <StatBar label="Faltas (promedio)" value={stats.fouls} max={22} color={cfg.color} />
        <StatBar label="Goles anotados (promedio)" value={stats.goals_for} max={3} color={cfg.color} />
        <StatBar label="Remates al arco" value={stats.shots_on_target} max={10} color={cfg.color} />
      </div>

      <p className="text-xs text-gray-500 text-right">
        Basado en {profile.partidos_analizados} partidos
      </p>
    </div>
  );
}
