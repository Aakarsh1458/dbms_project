import React from "react";
import {
  ArrowUpRight,
  Ticket,
  FileText,
  CalendarDays,
  Shield,
  Users,
  Inbox,
  SlidersHorizontal,
  BarChart3,
  Clock,
  Landmark,
  ArrowLeftRight,
} from "lucide-react";

const guides = {
  compare:
    "Select up to four players from the directory to compare season totals.",
  teams: "Browse franchises by conference and division.",
  players: "Find a player to review their contracts, stats and team history.",
  contracts: "Explore signing teams, annual salaries and expiration dates.",
  machine: "Select teams, route assets and review the impact before saving.",
  trades: "Track proposals, completed trades and cancellations.",
  "draft-picks":
    "Follow each pick from its original franchise to its current owner.",
  agency: "Review available players and upcoming contract decisions.",
  reports: "Compare team spending, roster composition and player salaries.",
  admin: "Manage player profiles, contracts and salary schedules.",
};

export function CourtHeader({ page, detail }) {
  return (
    <>
      <svg
        className="court"
        viewBox="0 0 400 240"
        fill="none"
        stroke="currentColor"
        strokeWidth="2"
        aria-hidden="true"
      >
        <rect x="2" y="2" width="396" height="236" />
        <path d="M200 2v236M2 17h44a106 106 0 0 1 0 206H2M398 17h-44a106 106 0 0 0 0 206h44" />
        <circle cx="200" cy="120" r="28" />
        {[0, 1].map((i) => (
          <g key={i} transform={i ? "translate(400) scale(-1 1)" : undefined}>
            <path d="M2 82h86v76H2M20 106v28" />
            <circle cx="88" cy="120" r="28" />
            <circle cx="25" cy="120" r="5" />
          </g>
        ))}
      </svg>
      {!detail && <p>{guides[page]}</p>}
    </>
  );
}
export function Blank({ message = "No records found", children }) {
  return (
    <div className="blank">
      <Inbox size={28} />
      <b>{message}</b>
      {children}
    </div>
  );
}
const icons = {
  Roster: Users,
  Payroll: Landmark,
  Contracts: FileText,
  "Draft picks": Ticket,
  Trades: ArrowLeftRight,
  Current: Users,
  Upcoming: CalendarDays,
  Expiring: Clock,
  Positions: Shield,
  "Above average": BarChart3,
  Players: Users,
};
export function TabIcon({ name }) {
  const Icon = icons[name] || SlidersHorizontal;
  return <Icon size={16} />;
}
export function Profile({ x, Portrait, player = false }) {
  const facts = player
    ? [
        ["Position", x.position],
        ["Country", x.country],
        ["Born", x.birth_date],
        ["Draft", x.draft_year],
        ["Height", x.height_inches && x.height_inches + " in"],
        ["Weight", x.weight_lbs && x.weight_lbs + " lb"],
      ]
    : [
        ["Conference", x.conference],
        ["Division", x.division],
        ["City", x.city],
      ];
  return (
    <section className="profile">
      <div className="identity">
        <Portrait item={x} />
        <div>
          <small>{player ? "Player #" + x.id : x.abbreviation}</small>
          <h2>{x.name}</h2>
        </div>
      </div>
      <dl>
        {facts.map(([k, v]) => (
          <div key={k}>
            <dt>{k}</dt>
            <dd>{v || "—"}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}
export function Cards({ rows, path, Portrait, players, actions }) {
  return (
    <div className="tiles">
      {rows.map((x) => (
        <div className="tile" key={x.id}>
          <a
            href={path(players ? "players" : "teams", { id: x.id })}
            className={players ? "person" : "franchise"}
            style={{
              "--accent":
                {
                  ATL: "#c7333d",
                  BKN: "#283040",
                  CHA: "#047889",
                  CLE: "#912048",
                  DET: "#2459ae",
                  GSW: "#195eb4",
                  HOU: "#bd1f41",
                  IND: "#173c83",
                  LAC: "#b3283a",
                  LAL: "#6835a6",
                  MEM: "#5471b4",
                  MIL: "#087148",
                  MIN: "#2464a3",
                  NOP: "#a06a29",
                  NYK: "#165da7",
                  OKC: "#0875be",
                  ORL: "#086ead",
                  PHI: "#2555ac",
                  POR: "#c13132",
                  SAC: "#6f3aa8",
                  SAS: "#576077",
                  TOR: "#bd1540",
                  UTA: "#4c3a97",
                  WAS: "#b62449",
                  BOS: "#027453",
                  DEN: "#284c94",
                  PHX: "#6742a5",
                  MIA: "#ac1645",
                  DAL: "#006ba9",
                  CHI: "#c02140",
                }[x.abbreviation] || "#2054c6",
            }}
          >
            <Portrait item={x} />
            <div>
              <small>{players ? "Player #" + x.id : x.abbreviation}</small>
              <b>{x.name}</b>
              <span>
                {players
                  ? [x.position, x.country].filter(Boolean).join(" · ") ||
                    "Position unavailable"
                  : [x.conference, x.division].filter(Boolean).join(" · ") ||
                    "Division unavailable"}
              </span>
            </div>
            <ArrowUpRight size={17} />
          </a>
          <div className="tileTools">{actions(x)}</div>
        </div>
      ))}
    </div>
  );
}
export function Ledger({ rows, kind, team, path, season, cash, Portrait }) {
  const cols = {
    contracts: [
      "Player",
      "Signing team",
      "Expires",
      "Agency",
      season + " salary",
    ],
    agency: ["Player", "Contract ends", "Designation"],
    "draft-picks": ["Draft", "Original", "Imported", "Current owner"],
    trades: ["Trade", "Participants", "Date", "Status"],
  }[kind];
  return (
    <div className={"ledger " + kind}>
      <div className="labels">
        {cols.map((c) => (
          <span key={c}>{c}</span>
        ))}
      </div>
      {rows.map((x) => {
        const club = (n) => (
          <span className="mini">
            <Portrait item={team(n)} />
            {team(n).abbreviation || team(n).name}
          </span>
        );
        const tag = (
          <span className={"pill " + (x.status || x.free_agency_type || "")}>
            {x.status || x.free_agency_type || "Unclassified"}
          </span>
        );
        const values =
          kind === "contracts"
            ? [
                <>
                  <FileText size={17} />#{x.player_id}
                </>,
                club(x.signing_team_id),
                x.end_date,
                tag,
                cash(x.salaries?.find((s) => s.season_id === season)?.salary),
              ]
            : kind === "agency"
              ? [x.name, x.end_date, tag]
              : kind === "trades"
                ? [
                    <>
                      <ArrowLeftRight size={17} />#{x.id}
                    </>,
                    x.teams?.map((t) => t.abbreviation).join(" / ") ||
                      x.season_id,
                    (x.executed_at || x.created_at)?.slice(0, 10),
                    tag,
                  ]
                : [
                    <>
                      <Ticket size={17} />
                      {x.draft_year} · R{x.round_no}
                    </>,
                    club(x.original_team_id),
                    club(x.real_team_id),
                    club(x.current_team_id),
                  ];
        return (
          <a
            key={x.contract_id || x.id}
            className="row"
            href={path(kind === "agency" ? "contracts" : kind, {
              id: x.contract_id || x.id,
            })}
          >
            {values.map((v, i) => (
              <span key={i} data-label={cols[i]}>
                {v}
              </span>
            ))}
          </a>
        );
      })}
    </div>
  );
}
