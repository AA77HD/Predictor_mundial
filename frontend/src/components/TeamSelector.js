import React, { useState } from 'react';

// 2026 FIFA World Cup qualified teams with API-Football IDs
const WORLD_CUP_TEAMS = [
  { id: 1, name: 'Brasil' },
  { id: 6, name: 'Argentina' },
  { id: 9, name: 'España' },
  { id: 10, name: 'Francia' },
  { id: 21, name: 'Alemania' },
  { id: 26, name: 'Inglaterra' },
  { id: 2, name: 'Portugal' },
  { id: 16, name: 'Países Bajos' },
  { id: 27, name: 'Bélgica' },
  { id: 23, name: 'Italia' },
  { id: 18, name: 'Croacia' },
  { id: 25, name: 'Uruguay' },
  { id: 31, name: 'Colombia' },
  { id: 13, name: 'México' },
  { id: 7, name: 'Ecuador' },
  { id: 24, name: 'Perú' },
  { id: 3, name: 'Chile' },
  { id: 49, name: 'Marruecos' },
  { id: 46, name: 'Senegal' },
  { id: 47, name: 'Nigeria' },
  { id: 773, name: 'Australia' },
  { id: 29, name: 'Japón' },
  { id: 30, name: 'Corea del Sur' },
  { id: 45, name: 'Arabia Saudita' },
  { id: 783, name: 'Estados Unidos' },
  { id: 76, name: 'Canadá' },
];

export default function TeamSelector({ label, value, onChange }) {
  const [search, setSearch] = useState('');

  const filtered = WORLD_CUP_TEAMS.filter((t) =>
    t.name.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="flex flex-col gap-2">
      <label className="text-sm font-semibold text-gray-400 uppercase tracking-wider">
        {label}
      </label>
      <input
        type="text"
        placeholder="Buscar equipo..."
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        className="bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-emerald-500"
      />
      <select
        value={value || ''}
        onChange={(e) => onChange(Number(e.target.value))}
        size={6}
        className="bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:ring-2 focus:ring-emerald-500 h-40 overflow-y-auto"
      >
        <option value="" disabled>
          — Selecciona un equipo —
        </option>
        {filtered.map((t) => (
          <option key={t.id} value={t.id}>
            {t.name}
          </option>
        ))}
      </select>
      {value && (
        <p className="text-xs text-emerald-400">
          ✓ {WORLD_CUP_TEAMS.find((t) => t.id === value)?.name}
        </p>
      )}
    </div>
  );
}
