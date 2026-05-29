import axios from 'axios';

const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export async function fetchTeamProfile(teamId) {
  const { data } = await axios.get(`${API_BASE}/team/${teamId}/profile`);
  return data;
}

export async function predictMatch(teamHomeId, teamAwayId) {
  const { data } = await axios.post(`${API_BASE}/predict`, {
    team_home_id: teamHomeId,
    team_away_id: teamAwayId,
  });
  return data;
}
