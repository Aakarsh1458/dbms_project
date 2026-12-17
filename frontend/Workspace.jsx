import React, {
  useState,
  useEffect,
  useRef,
  useSyncExternalStore,
} from "react";
import { useQuery, useQueries } from "@tanstack/react-query";
import {
  Search,
  Star,
  Scale,
  Eye,
  Sun,
  Moon,
  X,
  PanelLeft,
  ArrowUpRight,
  Expand,
  Check,
  Settings2,
  LayoutGrid,
  List,
  Bookmark,
} from "lucide-react";
import { request, demo } from "./api";

const scope = "front-office:" + (demo ? "sample" : "live") + ":";
const key = (k) =>
  ["theme", "compact"].includes(k) ? "front-office:" + k : scope + k;
const listeners = new Set();
const subscribe = (fn) => {
  listeners.add(fn);
  return () => listeners.delete(fn);
};
const memory = new Map();
function read(k) {
  if (!memory.has(k)) {
    try {
      memory.set(k, JSON.parse(localStorage.getItem(key(k))));
    } catch {
      memory.set(k, null);
    }
  }
  return memory.get(k);
}
export function write(k, value) {
  memory.set(k, value);
  try {
    localStorage.setItem(key(k), JSON.stringify(value));
  } catch {
    toast("Browser storage unavailable. Changes last for this page only.");
  }
  listeners.forEach((fn) => fn());
}
export function usePref(k, fallback) {
  const value = useSyncExternalStore(subscribe, () => read(k));
  return [value ?? fallback, (next) => write(k, next)];
}
const emit = (type, detail) =>
  window.dispatchEvent(new CustomEvent(type, { detail }));
export const toast = (text) => emit("fo-message", text);
export function success(url, text) {
  try {
    sessionStorage.setItem("fo-success", text);
  } catch {}
  location.href = url;
}
export const ask = (message) =>
  new Promise((resolve) => emit("fo-confirm", { message, resolve }));
export function Modal({ title, children, close, wide = false }) {
  const ref = useRef(null);
  useEffect(() => {
    const node = ref.current;
    node.showModal();
    return () => node.close();
  }, []);
  return (
    <dialog
      ref={ref}
      aria-label={title}
      className={wide ? "wide" : ""}
      onCancel={(e) => {
        e.preventDefault();
        close();
      }}
      onClick={(e) => {
        if (e.target === ref.current) close();
      }}
    >
      <div className="sheet">
        <h2>
          {title}
          <button className="icon" aria-label="Close dialog" onClick={close}>
            <X size={19} />
          </button>
        </h2>
        {children}
      </div>
    </dialog>
  );
}
export function Messages() {
  const [msg, set] = useState("");
  const [confirm, prompt] = useState(null);
  useEffect(() => {
    let timer;
    function notify({ detail }) {
      set(detail);
      clearTimeout(timer);
      timer = setTimeout(() => set(""), 3000);
    }
    function show(e) {
      prompt(e.detail);
    }
    window.addEventListener("fo-message", notify);
    window.addEventListener("fo-confirm", show);
    try {
      const detail = sessionStorage.getItem("fo-success");
      if (detail) {
        notify({ detail });
        sessionStorage.removeItem("fo-success");
      }
    } catch {}
    return () => {
      clearTimeout(timer);
      window.removeEventListener("fo-message", notify);
      window.removeEventListener("fo-confirm", show);
    };
  }, []);
  function done(value) {
    confirm.resolve(value);
    prompt(null);
  }
  return (
    <>
      {msg && (
        <div className="toast" aria-live="polite">
          <Check size={17} />
          {msg}
        </div>
      )}
      {confirm && (
        <Modal title="Confirm action" close={() => done(false)}>
          <p>{confirm.message}</p>
          <div className="tools">
            <button className="soft" onClick={() => done(false)}>
              Go back
            </button>
            <button className="danger" onClick={() => done(true)}>
              Confirm
            </button>
          </div>
        </Modal>
      )}
    </>
  );
}

export function TopTools({ pages, list, path }) {
  const [theme, setTheme] = usePref("theme", "dark");
  const [compact, collapse] = usePref("compact", false);
  const [search, open] = useState(false);
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    document.documentElement.classList.toggle("compact", compact);
  }, [theme, compact]);
  useEffect(() => {
    function shortcut(e) {
      if (
        (e.ctrlKey || e.metaKey) &&
        e.key.toLowerCase() === "k" &&
        !document.querySelector("dialog[open]") &&
        !document.querySelector("aside.open")
      ) {
        e.preventDefault();
        open(true);
      }
    }
    window.addEventListener("keydown", shortcut);
    return () => window.removeEventListener("keydown", shortcut);
  }, []);
  return (
    <>
      <button
        className="icon railbtn"
        title="Toggle sidebar"
        aria-label="Toggle sidebar"
        onClick={() => collapse(!compact)}
      >
        <PanelLeft size={18} />
      </button>
      <button
        className="icon finder"
        aria-label="Search workspace"
        onClick={() => open(true)}
      >
        <Search size={17} />
        <span>
          Search <kbd>Ctrl K</kbd>
        </span>
      </button>
      <button
        className="icon"
        title="Switch theme"
        aria-label="Switch theme"
        onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
      >
        {theme === "dark" ? <Sun size={18} /> : <Moon size={18} />}
      </button>
      {search && (
        <Palette
          pages={pages}
          list={list}
          path={path}
          close={() => open(false)}
        />
      )}
    </>
  );
}
function Palette({ pages, list, path, close }) {
  const [text, set] = useState(""),
    [term, search] = useState(""),
    [index, highlight] = useState(0);
  const input = useRef(null);
  useEffect(() => {
    requestAnimationFrame(() => input.current?.focus());
  }, []);
  const [recent] = usePref("recent", []);
  useEffect(() => {
    const t = setTimeout(() => search(text.trim()), 180);
    return () => clearTimeout(t);
  }, [text]);
  const players = useQuery({
    queryKey: ["/players", { search: term, limit: 8 }],
    queryFn: () => request("/players", { search: term, limit: 8 }),
    enabled: term.length > 0,
  });
  const results = [
    ...(!text ? recent : []),
    ...Object.entries(pages).map(([kind, [name]]) => ({ name, kind })),
    ...list.map((t) => ({ ...t, kind: "teams" })),
    ...((term && players.data) || []).map((p) => ({ ...p, kind: "players" })),
  ]
    .filter((x) =>
      (x.name + " " + (x.abbreviation || ""))
        .toLowerCase()
        .includes(text.toLowerCase().trim()),
    )
    .slice(0, 35);
  const href = (x) => path(x.kind, x.id ? { id: x.id } : {});
  function keys(e) {
    if (e.key === "Enter" && results[index])
      location.href = href(results[index]);
    if (["ArrowUp", "ArrowDown"].includes(e.key) && results.length) {
      e.preventDefault();
      const next =
        (index + (e.key === "ArrowUp" ? -1 : 1) + results.length) %
        results.length;
      highlight(next);
      document
        .getElementById("result-" + next)
        ?.scrollIntoView({ block: "nearest" });
    }
  }
  return (
    <Modal title="Find a page, player or team" close={close}>
      <input
        autoFocus
        ref={input}
        aria-label="Search terms"
        placeholder="Type a name…"
        value={text}
        onChange={(e) => {
          set(e.target.value);
          highlight(0);
        }}
        onKeyDown={keys}
      />
      <div className="results">
        {results.map((x, i) => (
          <a
            key={i}
            id={"result-" + i}
            className={i === index ? "focused" : ""}
            href={href(x)}
          >
            {x.name}
            <small>
              {!text && i < recent.length ? "Recent" : x.id ? x.kind : "Page"}
            </small>
          </a>
        ))}
        {players.error && <p>Player search unavailable.</p>}
        {!results.length && (
          <p>
            {text !== term || players.isFetching
              ? "Searching…"
              : "No matching results"}
          </p>
        )}
      </div>
    </Modal>
  );
}
export function Remember({ x, kind }) {
  useEffect(() => {
    const { id, name } = x;
    write(
      "recent",
      [
        { kind, id, name },
        ...(read("recent") || []).filter((t) => t.id !== id || t.kind !== kind),
      ].slice(0, 4),
    );
  }, [x.id, x.name, kind]);
  return null;
}
function Toggle({ x, kind, compare = false }) {
  const [items, set] = usePref((compare ? "compare" : "favorites") + kind, []);
  const on = items.some((a) => a.id === x.id);
  const label = compare ? "Compare" : "Favorite";
  const Icon = compare ? Scale : Star;
  function toggle() {
    if (!on && compare && items.length >= 4)
      return toast("Remove a player before adding another.");
    set(
      on
        ? items.filter((a) => a.id !== x.id)
        : [...items, { id: x.id, name: x.name }],
    );
    toast(
      x.name + (on ? " removed" : compare ? " added to comparison" : " saved"),
    );
  }
  return (
    <button
      className="icon"
      title={label + " " + x.name}
      aria-label={label + " " + x.name}
      aria-pressed={on}
      onClick={toggle}
    >
      <Icon size={16} fill={on && !compare ? "currentColor" : "none"} />
    </button>
  );
}
export function CompareLink({ path }) {
  const [items] = usePref("compareplayers", []);
  return (
    <a className="soft" href={path("compare")}>
      <Scale size={16} />
      Compare ({items.length}/4)
    </a>
  );
}
export function DirectoryCards({
  rows,
  players,
  Portrait,
  path,
  Cards,
  season,
}) {
  const kind = players ? "players" : "teams";
  const [items] = usePref("favorites" + kind, []);
  const [only, setOnly] = useState(false),
    [peek, view] = useState(null);
  const [layout, setLayout] = usePref(kind + "Layout", "grid");
  const [sort, order] = useState("name");
  const filtered = only
    ? rows.filter((x) => items.some((a) => a.id === x.id))
    : rows;
  const shown =
    layout === "list"
      ? [...filtered].sort((a, b) =>
          String(a[sort] || "").localeCompare(
            String(b[sort] || ""),
            undefined,
            { numeric: true },
          ),
        )
      : filtered;
  return (
    <>
      <div className="tools">
        <button
          className="soft"
          aria-pressed={only}
          onClick={() => setOnly(!only)}
        >
          <Star size={15} />
          Saved on page (
          {rows.filter((r) => items.some((x) => r.id === x.id)).length})
        </button>
        {players && <CompareLink path={path} />}
        <span className="grow" />
        {layout === "list" && (
          <select
            aria-label="Sort this page"
            value={sort}
            onChange={(e) => order(e.target.value)}
          >
            {["name", "id", players ? "position" : "division"].map((f) => (
              <option key={f} value={f}>
                Sort by {f}
              </option>
            ))}
          </select>
        )}
        <button
          className="icon"
          aria-label="Grid view"
          aria-pressed={layout === "grid"}
          onClick={() => setLayout("grid")}
        >
          <LayoutGrid size={16} />
        </button>
        <button
          className="icon"
          aria-label="List view"
          aria-pressed={layout === "list"}
          onClick={() => setLayout("list")}
        >
          <List size={16} />
        </button>
      </div>
      {!shown.length && <p>No saved entries on this page.</p>}
      <div className={"directory " + layout}>
        <Cards
          rows={shown}
          players={players}
          path={path}
          Portrait={Portrait}
          actions={(x) => (
            <>
              <Toggle x={x} kind={kind} />
              {players && <Toggle x={x} kind={kind} compare />}
              <button
                className="icon"
                onClick={() => view(x)}
                aria-label={"Preview " + x.name}
                title="Quick view"
              >
                <Eye size={16} />
              </button>
            </>
          )}
        />
      </div>
      {peek && (
        <Modal title={peek.name} close={() => view(null)}>
          <Quick
            x={peek}
            players={players}
            season={season}
            path={path}
            Portrait={Portrait}
          />
        </Modal>
      )}
    </>
  );
}
function Quick({ x, players, season, path, Portrait }) {
  const route = players ? "/players/" + x.id : "/teams/" + x.id + "/payroll";
  const result = useQuery({
    queryKey: [route, season],
    queryFn: () => request(route, players ? {} : { season }),
  });
  const d = result.data;
  return (
    <>
      <div className="identity">
        <Portrait item={x} />
        {players
          ? [x.position, x.country].filter(Boolean).join(" · ")
          : x.division}
      </div>
      {result.error ? (
        <p>{result.error.message}</p>
      ) : !d ? (
        <p>Loading…</p>
      ) : players ? (
        <p>
          Draft year {d.draft_year ?? "unavailable"} · {d.contracts.length}{" "}
          contracts · {d.memberships.length} memberships
        </p>
      ) : (
        <p>
          {d.roster_size} on roster · {d.known_salaries} salaries known
        </p>
      )}
      <a
        className="soft"
        href={path(players ? "players" : "teams", { id: x.id })}
      >
        Open profile <ArrowUpRight size={16} />
      </a>
    </>
  );
}

const palette = ["#438cf7", "#ff914a", "#16bda7", "#b990ff"];
export function Compare({ season, path }) {
  const [items, set] = usePref("compareplayers", []);
  const stats = useQueries({
    queries: items.map((x) => ({
      queryKey: ["/players/" + x.id + "/statistics", {}],
      queryFn: () => request("/players/" + x.id + "/statistics"),
    })),
  });
  const fields = ["games", "points", "rebounds", "assists"];
  const series = stats.map((q) => q.data?.find((s) => s.season_id === season));
  const max = fields.map((k) => Math.max(1, ...series.map((s) => s?.[k] || 0)));
  function points(vals) {
    return vals
      .map((v, i) =>
        [
          100 + 76 * v * Math.sin((i * Math.PI) / 2),
          100 - 76 * v * Math.cos((i * Math.PI) / 2),
        ].join(","),
      )
      .join(" ");
  }
  return (
    <section>
      <h2>
        Season comparison{" "}
        <a href={path("players")}>
          Choose players <ArrowUpRight size={16} />
        </a>
      </h2>
      {!items.length ? (
        <p>Use the scale icon on player cards to compare up to four players.</p>
      ) : (
        <>
          <div className="tools">
            {items.map((p, i) => (
              <button
                className="soft"
                key={p.id}
                onClick={() => set(items.filter((x) => x.id !== p.id))}
                aria-label={"Remove " + p.name}
              >
                <i style={{ background: palette[i] }} />
                {p.name}
                <X size={15} />
              </button>
            ))}
          </div>
          <div className="versus">
            {series.some(Boolean) && (
              <svg
                viewBox="-15 0 230 200"
                role="img"
                aria-label="Statistics normalized to the selected leaders"
              >
                {[0.25, 0.5, 0.75, 1].map((k) => (
                  <polygon
                    key={k}
                    points={points(fields.map(() => k))}
                    fill="none"
                    stroke="currentColor"
                    opacity=".2"
                  />
                ))}
                {fields.map((k, i) => (
                  <text
                    key={k}
                    x={[100, 198, 100, 2][i]}
                    y={[15, 103, 192, 103][i]}
                    textAnchor="middle"
                    fill="currentColor"
                    fontSize="8"
                  >
                    {k.toUpperCase()}
                  </text>
                ))}
                {series.map(
                  (s, i) =>
                    s && (
                      <polygon
                        key={i}
                        points={points(fields.map((k, j) => s[k] / max[j]))}
                        fill={palette[i]}
                        fillOpacity=".18"
                        stroke={palette[i]}
                        strokeWidth="2"
                      />
                    ),
                )}
              </svg>
            )}
            <div className="scroll">
              <table>
                <thead>
                  <tr>
                    <th>Player</th>
                    {fields.map((k) => (
                      <th key={k}>{k}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {items.map((p, i) => (
                    <tr key={p.id}>
                      <th>
                        <a href={path("players", { id: p.id })}>{p.name}</a>
                      </th>
                      {fields.map((k) => (
                        <td key={k}>
                          {series[i]?.[k] ?? (stats[i].isPending ? "…" : "—")}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
              <p>
                Each axis uses the highest total in this selection. A dash means
                no imported total for {season}.
              </p>
              {stats.some((s) => s.error) && (
                <button
                  onClick={() => stats.forEach((s) => s.error && s.refetch())}
                >
                  Retry missing results
                </button>
              )}
            </div>
          </div>
        </>
      )}
    </section>
  );
}

export function FilterSave({ page, tab, path }) {
  const key = "filters" + page + (tab || "");
  const [saved, save] = usePref(key, null);
  return (
    <>
      <button
        type="button"
        className="icon"
        title="Save filters"
        aria-label="Save filters"
        onClick={(e) => {
          save(Object.fromEntries(new FormData(e.currentTarget.form)));
          toast("Filters saved");
        }}
      >
        <Bookmark size={16} />
      </button>
      {saved && (
        <a href={path(page, { ...saved, ...(tab ? { tab } : {}) })}>
          Restore filters
        </a>
      )}
    </>
  );
}
export function Watchlist({ path }) {
  const [players] = usePref("favoritesplayers", []),
    [teams] = usePref("favoritesteams", []);
  if (!players.length && !teams.length) return null;
  return (
    <section>
      <h2>Watchlist</h2>
      <div className="tools">
        {[
          ...players.map((x) => ({ ...x, kind: "players" })),
          ...teams.map((x) => ({ ...x, kind: "teams" })),
        ].map((x) => (
          <a
            className="soft"
            key={x.kind + x.id}
            href={path(x.kind, { id: x.id })}
          >
            <Star size={15} />
            {x.name}
          </a>
        ))}
      </div>
    </section>
  );
}
export function ProfileTools({ x, kind, path }) {
  return (
    <div className="tools profileTools">
      <Remember x={x} kind={kind} />
      <Toggle x={x} kind={kind} />
      {kind === "players" && (
        <>
          <Toggle x={x} kind={kind} compare />
          <CompareLink path={path} />
        </>
      )}
    </div>
  );
}
export function ExpandButton({ label }) {
  return (
    <button
      className="icon"
      title="Expand panel"
      aria-label={"Expand " + label}
      onClick={async (e) => {
        const node = e.currentTarget.closest("section");
        try {
          if (document.fullscreenElement) await document.exitFullscreen();
          else await node.requestFullscreen();
        } catch {
          toast("Full screen is unavailable in this browser.");
        }
      }}
    >
      <Expand size={15} />
    </button>
  );
}
export function WidgetSettings() {
  const [hidden, hide] = usePref("hidden", []);
  const [open, show] = useState(false);
  return (
    <div className="tools prefs">
      <button className="soft" onClick={() => show(true)}>
        <Settings2 size={15} />
        Customize overview
      </button>
      {open && (
        <Modal title="Dashboard widgets" close={() => show(false)}>
          {[
            "Payroll vs. cap",
            "Roster mix",
            "Highest paid",
            "Recent simulations",
            "Salary coverage",
          ].map((n) => (
            <label key={n} className="option">
              <input
                type="checkbox"
                checked={!hidden.includes(n)}
                onChange={() =>
                  hide(
                    hidden.includes(n)
                      ? hidden.filter((t) => t !== n)
                      : [...hidden, n],
                  )
                }
              />
              {n}
            </label>
          ))}
          <button onClick={() => show(false)}>Done</button>
        </Modal>
      )}
    </div>
  );
}
