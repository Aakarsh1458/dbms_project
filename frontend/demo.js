// Fictional classroom data, never sent to the server.
export const teams = [
  "Boston Celtics",
  "Denver Nuggets",
  "Phoenix Suns",
  "Miami Heat",
  "Dallas Mavericks",
  "Chicago Bulls",
].map((name, i) => ({
  name,
  id: i + 1,
  city: name.split(" ")[0],
  abbreviation: ["BOS", "DEN", "PHX", "MIA", "DAL", "CHI"][i],
  conference: [0, 3, 5].includes(i) ? "East" : "West",
  division: [
    "Atlantic",
    "Northwest",
    "Pacific",
    "Southeast",
    "Southwest",
    "Central",
  ][i],
}));
export const players = [
  "Marcus Reed",
  "Isaiah Ellis",
  "Darius Brooks",
  "Andre Hart",
  "Jordan Cole",
  "Jay Ford",
  "Cam Davis",
  "Malik Wells",
  "Noah Jones",
  "Luis Cruz",
  "Devon Bell",
  "Miles Young",
].map((name, i) => ({
  name,
  id: i + 1,
  team_id: (i % 6) + 1,
  position: ["G", "F", "C", "F", "G"][i % 5],
  salary: i === 11 ? null : String(55000000 - i * 4000000),
}));
export const dashboard = {
  team_count: 6,
  player_count: 12,
  known_salary_count: 11,
  roster_count: 12,
  average_salary: "35000000",
  highest_paid: players.slice(0, 5),
  recent_trades: [],
  payroll: teams.map(({ id, name }, i) => ({
    team_id: id,
    name,
    known_payroll: String([86, 78, 70, 62, 54, 35][i] * 1e6),
    known_salaries: i === 5 ? 1 : 2,
    roster_size: 2,
  })),
};

const picks = teams.map((t) => ({
  id: t.id,
  draft_year: 2028,
  round_no: 1,
  original_team_id: t.id,
  real_team_id: t.id,
  current_team_id: t.id,
  source: "Demo",
}));
const contracts = players.map((p) => ({
  id: p.id,
  player_id: p.id,
  signing_team_id: p.team_id,
  start_date: "2025-07-01",
  end_date: "2027-06-30",
  source: "Demo",
  free_agency_type: p.id % 2 ? "UFA" : "RFA",
  salaries: p.salary ? [{ season_id: 2026, salary: p.salary }] : [],
}));
const trades = [
  {
    id: 101,
    season_id: 2026,
    status: "proposed",
    created_at: "2026-10-03",
    teams: teams.slice(0, 2),
    players: players.slice(0, 2).map((p) => ({
      asset_id: p.id,
      name: p.name,
      from_team_id: p.team_id,
      to_team_id: 3 - p.team_id,
    })),
    picks: [],
  },
];
dashboard.recent_trades = trades;
dashboard.payroll.forEach((t) => {
  t.salary_cap = "72000000";
  t.luxury_tax = "81000000";
  t.first_apron = "85000000";
  t.second_apron = "89000000";
  t.simplified_cap_space = String(72000000 - t.known_payroll);
});
players.forEach((p) => (p.player_id = p.id));
export function mock(path, q, body) {
  const [, kind, key, sub] = path.split("/"),
    id = Number(key);
  const person = players.find((p) => p.id === id);
  const roster = players.filter((p) => p.team_id === id);
  const expiry = contracts.map((c) => ({
    ...c,
    name: players[c.player_id - 1].name,
    contract_id: c.id,
  }));
  if (path === "/trades/preview") {
    const moves = [...body.players, ...body.picks];
    return {
      valid: false,
      warnings: [
        "Illustrative totals from fictional rosters. Connect the API for trade validation and saving.",
      ],
      violations: [],
      teams: teams
        .filter((t) =>
          moves.some((m) => [m.from_team_id, m.to_team_id].includes(t.id)),
        )
        .map((team) => {
          const pay = dashboard.payroll[team.id - 1];
          // Isolated demo fixtures use whole USD. Live responses always come from FastAPI.
          const outgoing = body.players.filter(
            (m) => m.from_team_id === team.id,
          );
          const incoming = body.players.filter((m) => m.to_team_id === team.id);
          const value = (id) => players.find((p) => p.id === id)?.salary;
          const known = (assets) =>
            assets.reduce((sum, m) => sum + Number(value(m.asset_id) ?? 0), 0);
          const complete =
            pay.known_salaries === pay.roster_size &&
            [...incoming, ...outgoing].every((m) => value(m.asset_id) != null);
          const projected =
            Number(pay.known_payroll) + known(incoming) - known(outgoing);
          return {
            team,
            current_roster: pay.roster_size,
            projected_roster:
              pay.roster_size + incoming.length - outgoing.length,
            incoming_known_salary: String(known(incoming)),
            outgoing_known_salary: String(known(outgoing)),
            current_payroll: pay.known_payroll,
            current_cap_space:
              pay.known_salaries === pay.roster_size
                ? pay.simplified_cap_space
                : null,
            projected_payroll: complete ? String(projected) : null,
            projected_cap_space: complete
              ? String(Number(pay.salary_cap) - projected)
              : null,
          };
        }),
    };
  }
  const sets = {
    seasons: [{ id: 2026, label: "2026–27" }],
    dashboard,
    teams,
    players,
    contracts,
    trades,
    "draft-picks": picks,
    "free-agents": [],
    reports: {
      payroll: dashboard.payroll,
      "roster-composition": Object.values(
        Object.groupBy(players, (p) => p.team_id + "-" + p.position),
      ).map((group) => {
        const p = group[0];
        return {
          ...p,
          player_count: group.length,
          name: teams[p.team_id - 1].name,
        };
      }),
      "above-average-salaries": players.filter((p) => +p.salary > 35000000),
    },
  };
  let data = sets[kind];
  if (kind === "reports") data = data[key];
  if (key === "upcoming" || key === "expiring") data = expiry;
  if (id) {
    data = data.find((x) => x.id === id);
    if (!data) throw Error("Record not found");
    if (kind === "players")
      data = {
        ...person,
        country: ["USA", "Canada", "France", "Australia"][id % 4],
        birth_date: 1995 + id + "-03-12",
        draft_year: 2014 + id,
        height_inches: { G: 75, F: 80, C: 83 }[person.position],
        weight_lbs: 190 + id * 3,
        contracts: [contracts[id - 1]],
        memberships: [
          {
            team_name: teams[person.team_id - 1].name,
            season_id: 2026,
            joined_on: "2026-07-01",
          },
        ],
      };
    if (sub)
      data = {
        roster,
        payroll: dashboard.payroll[id - 1],
        contracts: contracts.filter((c) => c.signing_team_id === id),
        "draft-picks": picks.filter((p) => p.current_team_id === id),
        trades: trades.filter((t) => t.teams.some((x) => x.id === id)),
        statistics: [
          {
            season_id: 2026,
            games: 21 - ((id * 3) % 7),
            points: 500 - id * 26,
            rebounds: 42 + ((id * 49) % 150),
            assists: 146 - ((id * 37) % 125),
          },
        ],
        history: { simulated_moves: [] },
      }[sub];
  }
  if (!Array.isArray(data)) return data;
  data = data.filter((x) =>
    Object.entries(q).every(([k, v]) => {
      if (!v || ["season", "limit", "offset", "sort"].includes(k)) return true;
      if (k === "through") return x.end_date <= v;
      if (k === "search") return x.name.toLowerCase().includes(v.toLowerCase());
      return (
        String(
          x[
            k === "team_id"
              ? kind === "contracts"
                ? "signing_team_id"
                : "current_team_id"
              : k
          ],
        ) === String(v)
      );
    }),
  );
  if (q.sort && q.sort !== "id")
    data.sort(
      (a, b) => a.name.localeCompare(b.name) * (q.sort === "name" ? 1 : -1),
    );
  return data.slice(+q.offset || 0, (+q.offset || 0) + (+q.limit || 200));
}
