import React, { useState, useContext, createContext } from "react";
import { createRoot } from "react-dom/client";
import {
  QueryClient,
  QueryClientProvider,
  useQuery,
  useMutation,
} from "@tanstack/react-query";
import { motion, useReducedMotion, MotionConfig } from "motion/react";
import {
  LayoutDashboard,
  Shield,
  Users,
  FileText,
  ArrowLeftRight,
  History,
  Ticket,
  UserRoundSearch,
  ChartColumn,
  Settings2,
  Menu,
  X,
  CalendarDays,
  Wallet,
  ChevronRight,
  ArrowUpRight,
  RefreshCw,
  Plus,
  Trash2,
  Activity,
} from "lucide-react";
import "@fontsource-variable/inter/index.css";
import "@fontsource/barlow-condensed/latin-700.css";
import CountUp from "./CountUp";
import { demo, request } from "./api";
import "./style.css";
import { Payroll, Positions, AmountBars, color } from "./Charts";
import "./visuals.css";

const client = new QueryClient({
  defaultOptions: {
    queries: { retry: false, refetchOnWindowFocus: false, staleTime: 15000 },
  },
});
const Context = createContext();
const q = Object.fromEntries(new URLSearchParams(location.search));
const pages = {
  dashboard: ["Overview", LayoutDashboard],
  teams: ["Teams", Shield],
  players: ["Players", Users],
  contracts: ["Contracts", FileText],
  machine: ["Trade machine", ArrowLeftRight],
  trades: ["Trade history", History],
  "draft-picks": ["Draft assets", Ticket],
  agency: ["Free agency", UserRoundSearch],
  reports: ["Analytics", ChartColumn],
  admin: ["Administration", Settings2],
};
const page = Object.hasOwn(pages, q.page) ? q.page : "dashboard";
const id = Number(q.id);
const path = (p = page, params = {}) =>
  "?" +
  new URLSearchParams({
    ...(demo ? { demo: 1 } : {}),
    ...(q.season ? { season: q.season } : {}),
    page: p,
    ...params,
  });
const cash = (x) =>
  x == null
    ? "Unavailable"
    : Number(x).toLocaleString("en-US", {
        style: "currency",
        currency: "USD",
        minimumFractionDigits: 0,
      });
const date = (x) => x?.slice(0, 10) || "—";
const pick = (x) => x.draft_year + " · Round " + x.round_no;
function useData(route, params = {}, body) {
  return useQuery({
    queryKey: [route, params, body],
    queryFn: () => request(route, params, body),
    enabled: !!route,
  });
}
function Load({ result, children }) {
  if (result.error)
    return (
      <div role="alert">
        {result.error.message}{" "}
        <button onClick={() => result.refetch()}>
          <RefreshCw size={15} />
          Retry
        </button>
      </div>
    );
  if (result.isPending) return <p role="status">Loading…</p>;
  return children(result.data);
}
function Data({ route, params, body, children }) {
  return <Load result={useData(route, params, body)}>{children}</Load>;
}
function Portrait({ item }) {
  const [failed, fail] = useState(false);
  const src = item.logo_url || item.headshot_url;
  return src && !failed ? (
    <img alt="" src={src} onError={() => fail(true)} />
  ) : (
    <span className={"avatar c" + ((item.team_id || item.id || 0) % 6)}>
      {item.abbreviation ||
        item.name
          ?.split(" ")
          .map((w) => w[0])
          .slice(0, 2)}
    </span>
  );
}
function Panel({ name, link, children }) {
  return (
    <section>
      <h2>
        {name}
        {link && (
          <a href={path(link)}>
            View all <ArrowUpRight size={15} />
          </a>
        )}
      </h2>
      {children}
    </section>
  );
}
function Row({ item, href, name, sub, end }) {
  const Tag = href ? "a" : "div";
  return (
    <Tag href={href} className="row">
      {item && <Portrait item={item} />}
      <span className="grow">
        {name || item?.name}
        <small>{sub}</small>
      </span>
      {end}
      {href && <ChevronRight size={15} />}
    </Tag>
  );
}
function tabs(opts) {
  return (
    <div className="tabs">
      {opts.map((t, i) => (
        <a
          key={t}
          className={(q.tab || opts[0]) === t ? "active" : ""}
          href={path(page, { ...(id ? { id } : {}), tab: t })}
        >
          {t}
        </a>
      ))}
    </div>
  );
}
function App() {
  const [open, toggle] = useState(false);
  const seasons = useData("/seasons"),
    teams = useData("/teams", { limit: 200 });
  const season =
    seasons.data?.find((s) => s.id === +q.season) ||
    seasons.data?.slice().sort((a, b) => b.id - a.id)[0];
  const team = (n) =>
    teams.data?.find((t) => t.id === n) || { name: "Team #" + n, id: n };
  return (
    <>
      {open && (
        <button
          className="shade"
          aria-label="Dismiss menu"
          onClick={() => toggle(false)}
        />
      )}
      <aside className={open ? "open" : ""}>
        <header>
          <div className="mark">FO</div>FRONT OFFICE
          <button aria-label="Close" onClick={() => toggle(false)}>
            <X />
          </button>
        </header>
        {Object.entries(pages).map(([key, [label, Icon]], i) => (
          <React.Fragment key={key}>
            {[0, 4, 8].includes(i) && (
              <small>{["League", "Transactions", "Workspace"][i / 4]}</small>
            )}
            <a
              aria-current={page === key ? "page" : undefined}
              className={page === key ? "active" : ""}
              href={path(key)}
            >
              <Icon size={18} />
              {label}
            </a>
          </React.Fragment>
        ))}
        <footer>NBA / Basketball operations</footer>
      </aside>
      <main>
        <nav>
          <button aria-label="Menu" onClick={() => toggle(true)}>
            <Menu />
          </button>
          <b>
            Basketball operations <ChevronRight size={14} /> {pages[page][0]}
          </b>
          <span className="grow" />
          <a className="badge" href={demo ? "/" : "?demo=1"}>
            {demo ? "Demo data · Connect API" : "Try demo"}
          </a>
          {season && (
            <>
              <CalendarDays size={17} />
              <select
                aria-label="Season"
                value={season.id}
                onChange={(e) =>
                  (location.search = new URLSearchParams({
                    ...q,
                    offset: 0,
                    season: e.target.value,
                  }))
                }
              >
                {seasons.data.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.label}
                  </option>
                ))}
              </select>
            </>
          )}
        </nav>
        <motion.article
          initial={{ opacity: 0, y: 6 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <Load result={seasons}>
            {() =>
              !season ? (
                <p>
                  No seasons imported. <a href="?demo=1">Open demo</a>
                </p>
              ) : (
                <Load result={teams}>
                  {(list) => (
                    <Context.Provider value={{ season: season.id, team, list }}>
                      <div
                        className={
                          "hero " + (page === "dashboard" ? "big" : "")
                        }
                      >
                        <div>
                          <small>
                            NBA &nbsp; / &nbsp; {season.label} SEASON
                          </small>
                          <h1>
                            {page === "dashboard"
                              ? "League overview"
                              : pages[page][0]}
                          </h1>
                        </div>
                        {page === "dashboard" && (
                          <>
                            <div className="ball" />
                            <a className="action" href={path("machine")}>
                              <ArrowLeftRight size={15} /> Build a trade
                            </a>
                            <a className="action ghost" href={path("reports")}>
                              Analytics <ArrowUpRight size={15} />
                            </a>
                          </>
                        )}
                      </div>
                      {page === "dashboard" ? (
                        <Data route="/dashboard" params={{ season: season.id }}>
                          {(d) => <Dashboard d={d} />}
                        </Data>
                      ) : page === "machine" ? (
                        <Machine />
                      ) : page === "admin" ? (
                        <Admin />
                      ) : id ? (
                        <Detail />
                      ) : (
                        <Directory />
                      )}
                    </Context.Provider>
                  )}
                </Load>
              )
            }
          </Load>
        </motion.article>
      </main>
    </>
  );
}
function Dashboard({ d }) {
  const reduce = useReducedMotion();
  const { team, season } = useContext(Context);
  return (
    <>
      <div className="stats">
        {[
          ["Franchises", d.team_count, Shield],
          ["Players", d.player_count, Users],
          ["Known salaries", d.known_salary_count, Activity],
          ["Average salary", d.average_salary, Wallet],
        ].map(([label, n, Icon], i) => (
          <section key={label}>
            <Icon size={20} />
            {label}
            <strong>
              {n == null ? (
                "Unavailable"
              ) : i === 3 ? (
                cash(n)
              ) : reduce ? (
                n
              ) : (
                <CountUp to={n} duration={0.65} />
              )}{" "}
              {i === 2 && <em>/ {d.roster_count}</em>}
            </strong>
          </section>
        ))}
      </div>
      <div className="columns">
        <Panel name="Payroll vs. cap" link="reports">
          <Payroll
            rows={d.payroll}
            team={team}
            link={(id) => path("teams", { id, tab: "Payroll" })}
            summary
          />
        </Panel>
        <Panel name="Roster mix">
          <Data route="/reports/roster-composition" params={{ season }}>
            {(data) => <Positions data={data} />}
          </Data>
          <a className="compare" href={path("reports", { tab: "Positions" })}>
            Compare team positions <ArrowUpRight size={15} />
          </a>
        </Panel>
      </div>
      <div className="columns">
        <Panel name="Highest paid" link="players">
          <Rows data={d.highest_paid.slice(0, 6)} type="players" />
        </Panel>
        <div>
          <Panel name="Recent simulations" link="trades">
            <Rows data={d.recent_trades} type="trades" />
          </Panel>
          <Panel name="Salary coverage">
            <div className="coverage">
              <strong>
                {d.roster_count
                  ? Math.round((100 * d.known_salary_count) / d.roster_count) +
                    "%"
                  : "—"}
              </strong>
              <span>
                {d.known_salary_count} of {d.roster_count} roster salaries known
              </span>
            </div>
            <span className="track">
              <i
                style={{
                  width:
                    (d.roster_count
                      ? (100 * d.known_salary_count) / d.roster_count
                      : 0) + "%",
                }}
              />
            </span>
            <p>Payroll and rankings use reported salaries only.</p>
          </Panel>
        </div>
      </div>
    </>
  );
}
function Empty() {
  return <p>No records found.</p>;
}
function Rows({ data, type }) {
  const { team, season } = useContext(Context);
  if (!data.length) return <Empty />;
  return data.map((x, i) => {
    const href = path(type, { id: x.id });
    let row;
    switch (type) {
      case "teams":
        row = {
          item: x,
          href,
          sub: [x.conference, x.division].filter(Boolean).join(" · "),
          end: x.abbreviation,
        };
        break;
      case "players":
        row = {
          item: x,
          href: path(type, { id: x.player_id || x.id }),
          sub: [x.position, x.team_id && team(x.team_id).abbreviation]
            .filter(Boolean)
            .join(" · "),
          end: "salary" in x ? cash(x.salary) : null,
        };
        break;
      case "contracts":
        row = {
          href,
          name: "Player #" + x.player_id + " · " + team(x.signing_team_id).name,
          sub: x.end_date + " · " + (x.free_agency_type || "Unclassified"),
          end: cash(x.salaries?.find((s) => s.season_id === season)?.salary),
        };
        break;
      case "draft-picks":
        row = {
          href,
          name: pick(x),
          sub:
            "Original " +
            team(x.original_team_id).name +
            " · Imported " +
            team(x.real_team_id).name,
          end: team(x.current_team_id).name,
        };
        break;
      case "agency":
        row = {
          href: path("contracts", { id: x.contract_id || x.id }),
          name: x.name,
          sub: x.end_date,
          end: x.free_agency_type || "Unclassified",
        };
        break;
      case "trades":
        row = {
          href,
          name:
            "Trade #" +
            x.id +
            " · " +
            (x.teams?.map((t) => t.abbreviation).join(" / ") || x.season_id),
          sub: date(x.executed_at || x.created_at),
          end: <span className="badge">{x.status}</span>,
        };
        break;
      case "payroll":
        row = {
          item: team(x.team_id),
          name: x.name,
          sub:
            x.known_salaries +
            "/" +
            x.roster_size +
            " known · Cap " +
            cash(x.salary_cap) +
            " · Space " +
            (x.known_salaries < x.roster_size
              ? "Incomplete"
              : cash(x.simplified_cap_space)),
          end: cash(x.known_payroll),
        };
        break;
    }
    return <Row key={i} {...row} />;
  });
}
function Composition({ data }) {
  if (!data.length) return <Empty />;
  return Object.values(Object.groupBy(data, (x) => x.team_id)).map((group) => {
    const total = group.reduce((s, x) => s + x.player_count, 0);
    return (
      <Row
        key={group[0].team_id}
        name={group[0].name}
        end={total}
        sub={
          <>
            {group
              .map((x) => (x.position || "Unknown") + " " + x.player_count)
              .join(" · ")}
            <span className="track">
              {group.map((x) => (
                <i
                  key={x.position}
                  style={{
                    width: (x.player_count * 100) / total + "%",
                    background: color(x.position),
                  }}
                />
              ))}
            </span>
          </>
        }
      />
    );
  });
}
function Directory() {
  const { season, list } = useContext(Context);
  const opts = {
    agency: ["Current", "Upcoming", "Expiring"],
    reports: ["Payroll", "Positions", "Above average"],
  }[page];
  const idx = Math.max(0, opts?.indexOf(q.tab) || 0);
  const fields = {
    teams: ["search", "conference", "division"],
    players: ["search", "position", "sort"],
    contracts: ["player_id", "team_id"],
    "draft-picks": ["draft_year", "team_id"],
    agency: idx ? ["through"] : [],
    trades: ["status"],
    reports: [],
  }[page];
  const choices = {
    conference: [...new Set(list.map((t) => t.conference).filter(Boolean))],
    division: [...new Set(list.map((t) => t.division).filter(Boolean))],
    sort: ["name", "-name", "id"],
    status: ["proposed", "completed", "cancelled"],
  };
  const route =
    page === "agency"
      ? ["/free-agents", "/free-agents/upcoming", "/contracts/expiring"][idx]
      : page === "reports"
        ? "/reports/" +
          ["payroll", "roster-composition", "above-average-salaries"][idx]
        : "/" + page;
  const offset = +q.offset || 0,
    paged = page !== "reports" || idx === 2;
  const params = Object.fromEntries(fields.map((k) => [k, q[k] || ""]));
  if (page === "reports" || page === "trades" || (page === "agency" && !idx))
    params.season = season;
  if (paged) Object.assign(params, { limit: 25, offset });
  const next = (n) => path(page, { ...q, offset: n });
  return (
    <>
      {opts && tabs(opts)}
      {fields.length > 0 && (
        <form
          onSubmit={(e) => {
            e.preventDefault();
            location.href = path(page, {
              ...q,
              ...Object.fromEntries(new FormData(e.target)),
              offset: 0,
            });
          }}
        >
          {fields.map((k) => (
            <label key={k}>
              {k.replaceAll("_", " ")}
              {choices[k] || k.endsWith("team_id") ? (
                <select name={k} defaultValue={q[k]}>
                  <option value="">Any</option>
                  {choices[k]?.map((v) => <option key={v}>{v}</option>) ||
                    list.map((t) => (
                      <option key={t.id} value={t.id}>
                        {t.name}
                      </option>
                    ))}
                </select>
              ) : (
                <input
                  name={k}
                  defaultValue={q[k]}
                  type={
                    k === "through"
                      ? "date"
                      : k === "draft_year" || k === "player_id"
                        ? "number"
                        : "search"
                  }
                />
              )}
            </label>
          ))}
          <button>Apply</button>
          <a href={path()}>Reset</a>
        </form>
      )}
      <Panel name={opts?.[idx] || "Directory"}>
        <Data route={route} params={params}>
          {(data) => (
            <>
              {page === "reports" && idx === 0 && (
                <Payroll
                  rows={data}
                  team={(n) => list.find((t) => t.id === n) || {}}
                  link={(id) => path("teams", { id, tab: "Payroll" })}
                />
              )}
              {page === "reports" && idx === 1 && <Positions data={data} />}
              {page === "teams" && data.length ? (
                <div className="clubs">
                  {data.map((t) => (
                    <a key={t.id} href={path("teams", { id: t.id })}>
                      <Portrait item={t} />
                      <span>
                        {t.name}
                        <small>
                          {[t.conference, t.division]
                            .filter(Boolean)
                            .join(" · ") || t.abbreviation}
                        </small>
                      </span>
                      <ChevronRight size={16} />
                    </a>
                  ))}
                </div>
              ) : page === "reports" && idx === 1 ? (
                <Composition data={data} />
              ) : (
                <Rows
                  type={
                    page === "reports"
                      ? idx === 0
                        ? "payroll"
                        : "players"
                      : page
                  }
                  data={data}
                />
              )}
              {paged && (
                <div className="tabs">
                  {offset > 0 && <a href={next(offset - 25)}>Previous</a>}
                  {data.length === 25 && <a href={next(offset + 25)}>Next</a>}
                </div>
              )}
            </>
          )}
        </Data>
      </Panel>
    </>
  );
}

function Detail() {
  const { season, team } = useContext(Context);
  const base = "/" + page + "/" + id;
  const opts = ["Roster", "Payroll", "Contracts", "Draft picks", "Trades"];
  const idx = Math.max(0, opts.indexOf(q.tab));
  const sub = ["roster", "payroll", "contracts", "draft-picks", "trades"][idx];
  return (
    <>
      <div className="tabs">
        <a href={path()}>← All {pages[page][0]}</a>
      </div>
      <Data route={base}>
        {(x) => {
          if (page === "teams")
            return (
              <Panel name={x.name}>
                {tabs(opts)}
                <Data
                  route={base + "/" + sub}
                  params={idx < 2 ? { season } : { limit: 200 }}
                >
                  {(d) => (
                    <>
                      {idx === 1 && (
                        <AmountBars
                          items={[
                            { label: "Known payroll", value: d.known_payroll },
                            { label: "Salary cap", value: d.salary_cap },
                            { label: "Tax threshold", value: d.luxury_tax },
                            { label: "First apron", value: d.first_apron },
                            { label: "Second apron", value: d.second_apron },
                          ]}
                        />
                      )}
                      <Rows
                        type={idx === 0 ? "players" : sub}
                        data={idx === 1 ? [d] : d}
                      />
                    </>
                  )}
                </Data>
              </Panel>
            );
          if (page === "players")
            return (
              <>
                <Panel name={x.name}>
                  <Row
                    item={x}
                    name={[x.position, x.country, x.birth_date]
                      .filter(Boolean)
                      .join(" · ")}
                    sub={
                      "Player #" +
                      id +
                      " · Draft " +
                      (x.draft_year || "Unavailable")
                    }
                  />
                </Panel>
                <Panel name="Annual salaries">
                  <Rows type="contracts" data={x.contracts} />
                  <AmountBars
                    items={x.contracts.flatMap((c) =>
                      (c.salaries || []).map((s) => ({
                        label: s.season_id + " · #" + c.id,
                        value: s.salary,
                      })),
                    )}
                  />
                </Panel>
                <Panel name="Team history">
                  {x.memberships.map((m) => (
                    <Row
                      key={m.id || m.team_name}
                      name={m.team_name}
                      sub={m.season_id}
                      end={date(m.joined_on) + " – " + date(m.left_on)}
                    />
                  ))}
                </Panel>
                <Panel name="Simulated moves">
                  <Data route={base + "/history"}>
                    {(h) =>
                      h.simulated_moves.length ? (
                        h.simulated_moves.map((m) => (
                          <Row
                            key={m.trade_id}
                            href={path("trades", { id: m.trade_id })}
                            name={
                              team(m.from_team_id).name +
                              " → " +
                              team(m.to_team_id).name
                            }
                            sub={date(m.executed_at)}
                          />
                        ))
                      ) : (
                        <Empty />
                      )
                    }
                  </Data>
                </Panel>
                <Panel name="Season totals">
                  <Data route={base + "/statistics"}>
                    {(a) =>
                      a.length ? (
                        a.map((s) => (
                          <Row
                            key={s.season_id}
                            name={s.season_id}
                            sub={s.games + " games"}
                            end={
                              s.points +
                              " PTS · " +
                              s.rebounds +
                              " REB · " +
                              s.assists +
                              " AST"
                            }
                          />
                        ))
                      ) : (
                        <Empty />
                      )
                    }
                  </Data>
                </Panel>
              </>
            );
          if (page === "trades") return <Trade x={x} />;
          return (
            <Panel name={page === "contracts" ? "Contract #" + id : pick(x)}>
              <Rows type={page} data={[x]} />
              <p>
                Source · {x.source} / {date(x.retrieved_on)}
              </p>
              {page === "contracts" && (
                <>
                  <Row
                    href={path("players", { id: x.player_id })}
                    name={"Player #" + x.player_id}
                    sub={x.start_date + " – " + x.end_date}
                  />
                  <AmountBars
                    items={(x.salaries || []).map((s) => ({
                      label: s.season_id,
                      value: s.salary,
                    }))}
                  />
                </>
              )}
            </Panel>
          );
        }}
      </Data>
    </>
  );
}
function Failure({ error }) {
  return (
    error && (
      <div role="alert">
        {error.message}
        {error.status === 409 && (
          <>
            {" "}
            Ownership or related records may have changed.{" "}
            <button onClick={() => location.reload()}>Reload records</button>
          </>
        )}
      </div>
    )
  );
}
function Preview({ body, existing = false }) {
  const mutation = useMutation({
    mutationFn: (action) =>
      action === "save"
        ? request("/trades", {}, body)
        : request("/trades/" + id + "/" + action, {}, undefined, "POST"),
    onSuccess: (x) => (location.href = path("trades", { id: x.id })),
  });
  return (
    <Panel name="Trade review">
      <Data route="/trades/preview" body={body}>
        {(p) => (
          <>
            {p.teams.some((t) => t.projected_payroll != null) && (
              <AmountBars
                items={p.teams.flatMap((t) => [
                  {
                    label: t.team.abbreviation + " now",
                    value: t.current_payroll,
                  },
                  {
                    label: t.team.abbreviation + " projected",
                    value: t.projected_payroll,
                  },
                ])}
              />
            )}
            {p.teams.map((t) => (
              <Row
                key={t.team.id}
                item={t.team}
                name={t.team.name}
                sub={
                  <>
                    Roster {t.current_roster} →{" "}
                    {t.projected_roster ?? "Unavailable"}
                    <br />
                    Incoming {cash(t.incoming_known_salary)} · Outgoing{" "}
                    {cash(t.outgoing_known_salary)}
                    <br />
                    Payroll {cash(t.current_payroll)} →{" "}
                    {cash(t.projected_payroll)}
                    <br />
                    Cap space {cash(t.current_cap_space)} →{" "}
                    {cash(t.projected_cap_space)}
                  </>
                }
              />
            ))}
            {[...p.violations, ...p.warnings].map((v, i) => (
              <p className="warning" key={i}>
                {v}
              </p>
            ))}
            <p>{p.note}</p>
            <button
              disabled={demo || !p.valid || mutation.isPending}
              onClick={() => {
                if (
                  !existing ||
                  confirm(
                    "Execute this simulated trade? Completed trades are permanent.",
                  )
                )
                  mutation.mutate(existing ? "execute" : "save");
              }}
            >
              {existing ? "Execute trade" : "Save proposal"}
            </button>
          </>
        )}
      </Data>
      {existing && (
        <button
          disabled={demo || mutation.isPending}
          onClick={() =>
            confirm("Cancel this proposal?") && mutation.mutate("cancel")
          }
        >
          Cancel proposal
        </button>
      )}
      <Failure error={mutation.error} />
    </Panel>
  );
}
function Trade({ x }) {
  const { team } = useContext(Context);
  const moves = (a) =>
    a.map(({ asset_id, from_team_id, to_team_id }) => ({
      asset_id,
      from_team_id,
      to_team_id,
    }));
  return (
    <>
      <Panel name={"Trade #" + x.id + " · " + x.status}>
        <p>{x.executed_at || x.created_at}</p>
        {[...x.players, ...x.picks].map((m, i) => (
          <Row
            key={i}
            name={m.name || "Pick #" + m.asset_id}
            sub={team(m.from_team_id).name + " → " + team(m.to_team_id).name}
          />
        ))}
      </Panel>
      {x.status === "proposed" && (
        <Preview
          existing
          body={{
            season_id: x.season_id,
            players: moves(x.players),
            picks: moves(x.picks),
          }}
        />
      )}
    </>
  );
}
function Machine() {
  const { list, team, season } = useContext(Context);
  const [ids, set] = useState(list.slice(0, 2).map((t) => t.id));
  const [moves, change] = useState({});
  const body = { season_id: season, players: [], picks: [] };
  for (const [key, dest] of Object.entries(moves)) {
    const [kind, from, asset] = key.split(":");
    if (dest)
      body[kind].push({
        asset_id: +asset,
        from_team_id: +from,
        to_team_id: dest,
      });
  }
  function update(a) {
    set(a);
    change({});
  }
  if (list.length < 2)
    return <p>Import at least two teams to build a trade.</p>;
  return (
    <>
      <form>
        {ids.map((n, i) => (
          <label key={i}>
            Team {i + 1}
            <select
              value={n}
              onChange={(e) => update(ids.with(i, +e.target.value))}
            >
              {list.map((t) => (
                <option
                  key={t.id}
                  value={t.id}
                  disabled={n !== t.id && ids.includes(t.id)}
                >
                  {t.name}
                </option>
              ))}
            </select>
          </label>
        ))}
        {ids.length < list.length && (
          <button
            type="button"
            onClick={() =>
              update([...ids, list.find((t) => !ids.includes(t.id)).id])
            }
          >
            <Plus size={16} />
            Team
          </button>
        )}
        {ids.length > 2 && (
          <button type="button" onClick={() => update(ids.slice(0, -1))}>
            Remove last
          </button>
        )}
      </form>
      <p>
        Choose a destination for each outgoing asset. Changing teams clears
        selections.
      </p>
      <div className="columns">
        {ids.map((n) => (
          <Panel key={n} name={team(n).name}>
            {["players", "picks"].map((kind) => (
              <Data
                key={kind}
                route={
                  "/teams/" +
                  n +
                  (kind === "players" ? "/roster" : "/draft-picks")
                }
                params={kind === "players" ? { season } : { limit: 200 }}
              >
                {(a) =>
                  a.length ? (
                    a.map((x) => {
                      const key = [kind, n, x.player_id || x.id].join(":");
                      const name =
                        x.name ||
                        pick(x) + " · " + team(x.original_team_id).abbreviation;
                      return (
                        <Row
                          key={key}
                          name={name}
                          sub={x.name ? cash(x.salary) : "Draft asset"}
                          end={
                            <select
                              aria-label={"Send " + name}
                              value={moves[key] || 0}
                              onChange={(e) =>
                                change({ ...moves, [key]: +e.target.value })
                              }
                            >
                              <option value={0}>Keep</option>
                              {ids
                                .filter((j) => j !== n)
                                .map((j) => (
                                  <option key={j} value={j}>
                                    {team(j).abbreviation}
                                  </option>
                                ))}
                            </select>
                          }
                        />
                      );
                    })
                  ) : (
                    <p>No {kind} available.</p>
                  )
                }
              </Data>
            ))}
          </Panel>
        ))}
      </div>
      {!!(body.players.length + body.picks.length) && (
        <Preview key={JSON.stringify(body)} body={body} />
      )}
    </>
  );
}
function Admin() {
  const kind = q.tab === "Contracts" ? "contracts" : "players";
  const route = "/" + kind;
  return (
    <>
      {tabs(["Players", "Contracts"])}
      <p className="warning">
        Trusted classroom only. The API has no authentication.{" "}
        {demo && "Demo mode is read-only."}
      </p>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          location.href = path(page, {
            tab: q.tab || "Players",
            id: e.target.elements.record.value,
          });
        }}
      >
        <label>
          Record ID
          <input required type="number" min="1" name="record" />
        </label>
        <button>Load record</button>
        <a href={path(page, { tab: q.tab || "Players" })}>New record</a>
      </form>
      {id ? (
        <Data route={route + "/" + id}>
          {(x) => <Editor kind={kind} record={x} />}
        </Data>
      ) : (
        <Editor kind={kind} record={{}} />
      )}
    </>
  );
}
function Editor({ kind, record }) {
  const contract = kind === "contracts";
  const locked = (k) =>
    Boolean(
      contract &&
      id &&
      ["player_id", "signing_team_id", "start_date"].includes(k),
    );
  const [salary, set] = useState(record.salaries || []);
  const fields = contract
    ? [
        "player_id",
        "signing_team_id",
        "start_date",
        "end_date",
        "source",
        "retrieved_on",
        "free_agency_type",
      ]
    : [
        ...(id ? [] : ["id"]),
        "name",
        "position",
        "country",
        "birth_date",
        "draft_year",
        "height_inches",
        "weight_lbs",
        "draft_round",
        "draft_number",
      ];
  const mutation = useMutation({
    mutationFn: (body) =>
      request(
        "/" + kind + (id ? "/" + id : ""),
        {},
        body,
        !body ? "DELETE" : id ? "PATCH" : "POST",
      ),
    onSuccess: (x, body) =>
      (location.href = body ? path(kind, { id: x.id || id }) : path(kind)),
  });
  const number = (k) =>
    k.includes("id") ||
    k.startsWith("draft") ||
    ["height_inches", "weight_lbs"].includes(k);
  function submit(e) {
    e.preventDefault();
    const values = new FormData(e.target);
    const body = {};
    for (const k of fields) {
      if (locked(k)) continue;
      const v = values.get(k);
      body[k] = v ? (number(k) ? +v : v) : null;
    }
    if (contract)
      body.salaries = salary.map((s) => ({
        season_id: +s.season_id,
        salary: String(s.salary),
      }));
    mutation.mutate(body);
  }
  return (
    <Panel name={id ? "Edit #" + id : "Create record"}>
      <form onSubmit={submit}>
        {fields.map((k) => (
          <label key={k}>
            {k.replaceAll("_", " ")}
            <input
              required={
                contract ? k !== "free_agency_type" : ["name", "id"].includes(k)
              }
              type={
                number(k)
                  ? "number"
                  : k.includes("date") || k === "retrieved_on"
                    ? "date"
                    : "text"
              }
              min={number(k) ? 1 : undefined}
              name={k}
              readOnly={locked(k)}
              defaultValue={record[k] ?? ""}
              pattern={k === "free_agency_type" ? "UFA|RFA" : undefined}
            />
          </label>
        ))}
        {contract && (
          <div className="full">
            {salary.map((s, i) => (
              <div className="row" key={i}>
                {["season_id", "salary"].map((k) => (
                  <label key={k}>
                    {k}
                    <input
                      required
                      type={k === "salary" ? "text" : "number"}
                      min="1946"
                      pattern={
                        k === "salary" ? "[0-9]+([.][0-9]{1,2})?" : undefined
                      }
                      value={s[k]}
                      onChange={(e) =>
                        set(salary.with(i, { ...s, [k]: e.target.value }))
                      }
                    />
                  </label>
                ))}
                <button
                  type="button"
                  aria-label="Remove salary"
                  onClick={() => set(salary.filter((_, j) => j !== i))}
                >
                  <Trash2 size={16} />
                </button>
              </div>
            ))}
            <button
              type="button"
              onClick={() => set([...salary, { season_id: "", salary: "" }])}
            >
              Add salary
            </button>
          </div>
        )}
        <button disabled={demo || mutation.isPending}>Save record</button>
        {!!id && (
          <button
            type="button"
            className="danger"
            disabled={demo || mutation.isPending}
            onClick={() =>
              confirm("Delete record #" + id + " permanently?") &&
              mutation.mutate(undefined)
            }
          >
            Delete
          </button>
        )}
      </form>
      <Failure error={mutation.error} />
    </Panel>
  );
}
createRoot(document.getElementById("root")).render(
  <QueryClientProvider client={client}>
    <MotionConfig reducedMotion="user">
      <App />
    </MotionConfig>
  </QueryClientProvider>,
);
