import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  Undo2,
  Redo2,
  Save,
  FolderOpen,
  Download,
  Printer,
  BarChart3,
} from "lucide-react";
import { usePref, toast } from "./Workspace";
import { request } from "./api";
import { AmountBars } from "./Charts";

export function useTradeBuilder(list, season) {
  const [draft, save] = usePref("draft" + season, null);
  const [stack, setStack] = useState([
    { ids: list.slice(0, 2).map((t) => t.id), moves: {} },
  ]);
  const [i, go] = useState(0);
  const [drag, start] = useState("");
  const item = stack[i];
  function push(value) {
    const next = [...stack.slice(0, i + 1), value].slice(-50);
    setStack(next);
    go(next.length - 1);
  }
  function move(key, n) {
    const dest = Number(key.split(":")[1]) === n ? 0 : n;
    if ((item.moves[key] || 0) === dest) return;
    push({ ...item, moves: { ...item.moves, [key]: dest } });
    toast(
      dest
        ? "Asset routed to " + list.find((t) => t.id === dest).name
        : "Asset returned",
    );
  }
  const controls = (
    <div className="tools historyTools">
      <button className="soft" disabled={!i} onClick={() => go(i - 1)}>
        <Undo2 size={15} />
        Undo
      </button>
      <button
        className="soft"
        disabled={i === stack.length - 1}
        onClick={() => go(i + 1)}
      >
        <Redo2 size={15} />
        Redo
      </button>
      <button
        className="soft"
        onClick={() => {
          save(item);
          toast("Draft saved for " + season);
        }}
      >
        <Save size={15} />
        Save draft
      </button>
      {draft && (
        <button
          className="soft"
          onClick={() => {
            if (!draft.ids.every((n) => list.some((t) => t.id === n)))
              return toast("A saved team is unavailable");
            push(draft);
            toast("Draft restored. Check ownership before saving.");
          }}
        >
          <FolderOpen size={15} />
          Restore draft
        </button>
      )}
    </div>
  );
  function source(key) {
    return {
      draggable: true,
      "data-asset": key,
      onDragStart: (e) => {
        e.dataTransfer.effectAllowed = "move";
        e.dataTransfer.setData("text/plain", key);
        start(key);
      },
      onDragEnd: () => start(""),
    };
  }
  function target(n) {
    return {
      "data-team": n,
      "data-drop": !!drag,
      onDragOver: (e) => {
        if (drag) e.preventDefault();
      },
      onDrop: (e) => {
        e.preventDefault();
        if (drag) {
          move(drag, n);
          start("");
        }
      },
    };
  }
  return {
    ...item,
    move,
    controls,
    source,
    target,
    update: (ids) => push({ ids, moves: {} }),
  };
}
function csvCell(value) {
  let s = String(value ?? "");
  if (
    typeof value === "string" &&
    /^[\s]*[=+@-]/.test(s) &&
    !/^[-+]?[0-9]+(\.[0-9]+)?$/.test(s)
  )
    s = "'" + s;
  return '"' + s.replaceAll('"', '""') + '"';
}
export function Export({ rows, name }) {
  if (!rows.length) return null;
  function download() {
    const keys = Object.keys(rows[0]).filter(
      (k) =>
        !k.endsWith("_url") &&
        rows.every((r) => r[k] == null || typeof r[k] !== "object"),
    );
    const text = [keys, ...rows.map((r) => keys.map((k) => r[k]))]
      .map((row) => row.map(csvCell).join(","))
      .join("\r\n");
    const a = document.createElement("a");
    a.href = URL.createObjectURL(
      new Blob([text], { type: "text/csv;charset=utf-8" }),
    );
    a.download = name + ".csv";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  }
  return (
    <div className="tools reportActions">
      <button className="soft" onClick={download}>
        <Download size={15} />
        CSV · {rows.length} rows
      </button>
      <button className="soft" onClick={() => window.print()}>
        <Printer size={15} />
        Print
      </button>
    </div>
  );
}
export function Distribution({ season, teams }) {
  const [enabled, load] = useState(false);
  const q = useQuery({
    queryKey: ["salary-distribution", season, teams.map((t) => t.id)],
    enabled,
    queryFn: async () => {
      const records = [];
      for (let i = 0; i < teams.length; i += 4) {
        const batch = await Promise.all(
          teams
            .slice(i, i + 4)
            .map((t) => request("/teams/" + t.id + "/roster", { season })),
        );
        records.push(...batch.flat());
      }
      return records;
    },
  });
  if (!enabled)
    return (
      <button
        className="soft"
        disabled={!teams.length}
        onClick={() => load(true)}
      >
        <BarChart3 size={16} />
        Load salary distribution
      </button>
    );
  if (q.error)
    return <button onClick={() => q.refetch()}>Retry roster data</button>;
  if (!q.data) return <p role="status">Reading rosters…</p>;
  const known = q.data.filter((x) => x.salary != null);
  const buckets = [0, 5, 10, 20, 30, 40, 50].map((start, i, arr) => ({
    label: arr[i + 1] ? "$" + start + "M – < $" + arr[i + 1] + "M" : "$50M+",
    count: known.filter(
      (x) =>
        +x.salary >= start * 1e6 && +x.salary < (arr[i + 1] ?? Infinity) * 1e6,
    ).length,
  }));
  return (
    <div>
      <h3>Salary distribution</h3>
      <p>
        {known.length} of {q.data.length} roster entries have reported salaries.
      </p>
      {buckets.map((b) => (
        <div className="bucket" key={b.label}>
          <span>{b.label}</span>
          <meter
            aria-label={b.label}
            value={b.count}
            max={Math.max(1, ...buckets.map((t) => t.count))}
          />
          <b>{b.count}</b>
        </div>
      ))}
      <Export rows={buckets} name={"salary-distribution-" + season} />
    </div>
  );
}
export function Insights({ rows, team, cash, season, list }) {
  const [left, pickLeft] = useState(rows[0]?.team_id);
  const [right, pickRight] = useState(rows[1]?.team_id);
  if (!rows.length) return null;
  const conferences = Object.entries(
    Object.groupBy(rows, (r) => team(r.team_id).conference || "Unassigned"),
  );
  const complete = rows.filter(
    (t) =>
      t.known_payroll != null &&
      t.salary_cap != null &&
      t.roster_size === t.known_salaries,
  );
  const choose = (n, set, other, title) => (
    <label>
      {title}
      <select value={n} onChange={(e) => set(+e.target.value)}>
        {rows.map((t) => (
          <option
            key={t.team_id}
            disabled={other === t.team_id}
            value={t.team_id}
          >
            {t.name}
          </option>
        ))}
      </select>
    </label>
  );
  return (
    <div className="insights">
      <p>
        {complete.filter((r) => +r.known_payroll > +r.salary_cap).length} of{" "}
        {complete.length} teams with full salary and cap data are over the cap.
      </p>
      {rows.length > 1 && (
        <>
          <h3>Compare franchises</h3>
          <div className="tools">
            {choose(left, pickLeft, right, "Team A")}
            {choose(right, pickRight, left, "Team B")}
          </div>
          <div className="gauges">
            {[left, right].map((n) => {
              const r = rows.find((t) => t.team_id === n);
              if (!r) return null;
              const pct =
                +r.salary_cap > 0 && r.known_payroll != null
                  ? Math.round((100 * r.known_payroll) / r.salary_cap)
                  : null;
              return (
                <div key={n}>
                  <div
                    className="dial"
                    style={{
                      "--fill": Math.min(pct || 0, 100) + "%",
                      "--tone": pct > 100 ? "#f57858" : "#2698f3",
                    }}
                  >
                    <strong>{pct == null ? "—" : pct + "%"}</strong>
                  </div>
                  <span>
                    <b>
                      {team(n).abbreviation} · {cash(r.known_payroll)}
                    </b>
                    <small>
                      {r.known_salaries}/{r.roster_size} salaries known · cap{" "}
                      {cash(r.salary_cap)}
                    </small>
                  </span>
                </div>
              );
            })}
          </div>
        </>
      )}
      <details>
        <summary>How to read the cap gauges</summary>
        <p>
          The gauge compares known salaries with the salary cap. Orange
          indicates spending over the cap. The number beside it shows how many
          roster salaries were reported. When coverage is partial, the
          percentage is a lower bound.
        </p>
      </details>
      <details>
        <summary>Known payroll by conference</summary>
        {conferences.map(([name, group]) => (
          <div key={name}>
            <h3>
              {name} · {group.length} teams
            </h3>
            <AmountBars
              items={group.map((r) => ({
                label:
                  team(r.team_id).abbreviation +
                  " (" +
                  r.known_salaries +
                  "/" +
                  r.roster_size +
                  ")",
                value: r.known_payroll,
              }))}
            />
          </div>
        ))}
      </details>
      <Distribution season={season} teams={list} />
    </div>
  );
}
