import React, { useState } from "react";
import { motion } from "motion/react";
import { ArrowUpRight, ArrowLeft, ArrowRight } from "lucide-react";

const compact = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  notation: "compact",
  maximumFractionDigits: 1,
});
const usd = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  minimumFractionDigits: 0,
});
const format = (n) => (n == null ? "Unavailable" : usd.format(n));
export const color = (p) =>
  ({
    G: "#245ceb",
    F: "#11a78b",
    C: "#fa8343",
    "G-F": "#805de3",
    "F-G": "#a35ac0",
    "C-F": "#cb4873",
    "F-C": "#0793c2",
  })[p] || "#788ba7";

export function Payroll({ rows, team, link, summary = false }) {
  const [offset, setOffset] = useState(0);
  const [selected, select] = useState(null);
  const ranked = [...rows].sort(
    (a, b) => (b.known_payroll ?? -1) - (a.known_payroll ?? -1),
  );
  const subset = ranked.slice(offset, offset + 6);
  if (rows.length && rows.every((t) => t.known_payroll == null))
    return <p>Payroll unavailable. No salaries reported for this season.</p>;
  if (!subset.length) return <p>No payroll records for this season.</p>;
  const current = subset.find((x) => x.team_id === selected) || subset[0];
  const cap = ranked[0].salary_cap;
  const sameCap = cap != null && ranked.every((t) => t.salary_cap === cap);
  const max = Math.max(
    1,
    ...ranked.map((t) =>
      Math.max(Number(t.salary_cap), Number(t.known_payroll)),
    ),
  );
  const step = Math.pow(10, Math.floor(Math.log10(max)) - 1);
  const ceiling = Math.ceil(max / (4 * step)) * 4 * step;
  const percent = (n) => (Number(n) * 100) / ceiling + "%";
  return (
    <div className="pay">
      <div className="key">
        <span>
          <i />
          Known payroll
        </span>
        {sameCap && (
          <span>
            <i className="dash" />
            Cap {compact.format(cap)}
          </span>
        )}
        <span>
          <i className="stripe" />
          Partial
        </span>
      </div>
      <div className="plot" role="group" aria-label="Select team payroll">
        {[0, 1, 2, 3, 4].map((j) => (
          <div key={j} className="axis" style={{ bottom: j * 25 + "%" }}>
            <span>{compact.format((j * ceiling) / 4)}</span>
          </div>
        ))}
        {sameCap && <div className="limit" style={{ bottom: percent(cap) }} />}
        {subset.map((t) => {
          const info = team(t.team_id);
          const partial = t.known_salaries < t.roster_size;
          return (
            <button
              key={t.team_id}
              aria-pressed={current === t}
              aria-label={
                t.name +
                " " +
                format(t.known_payroll) +
                ", " +
                t.known_salaries +
                " of " +
                t.roster_size +
                " salaries known"
              }
              title={t.name + " · " + format(t.known_payroll)}
              onClick={() => select(t.team_id)}
            >
              {t.known_payroll == null ? (
                <span className="na">N/A</span>
              ) : (
                <motion.span
                  className={"bar " + (partial ? "stripe" : "")}
                  initial={{ scaleY: 0 }}
                  animate={{ scaleY: 1 }}
                  transition={{ duration: 0.45 }}
                  style={{ height: percent(t.known_payroll) }}
                />
              )}
              <b>{info.abbreviation || t.team_id}</b>
            </button>
          );
        })}
      </div>
      <a className="readout" href={link(current.team_id)}>
        <span>
          {current.name}
          <small>
            {current.known_salaries} / {current.roster_size} salaries known
          </small>
        </span>
        <span>
          {format(current.known_payroll)}
          <small>
            {current.known_salaries < current.roster_size
              ? "Incomplete data"
              : "Cap space " + format(current.simplified_cap_space)}
          </small>
        </span>
        <ArrowUpRight size={16} />
      </a>
      {!summary && ranked.length > 6 && (
        <div className="pager">
          <button
            disabled={!offset}
            aria-label="Previous teams"
            onClick={() => setOffset(offset - 6)}
          >
            <ArrowLeft size={15} />
          </button>
          {offset + 1}–{offset + subset.length} of {ranked.length}
          <button
            disabled={offset + 6 >= ranked.length}
            aria-label="Next teams"
            onClick={() => setOffset(offset + 6)}
          >
            <ArrowRight size={15} />
          </button>
        </div>
      )}
    </div>
  );
}

export function Positions({ data }) {
  const groups = new Map();
  for (const x of data) {
    const pos = x.position || "Unknown";
    groups.set(pos, (groups.get(pos) || 0) + x.player_count);
  }
  const total = [...groups.values()].reduce((a, b) => a + b, 0);
  if (!total) return <p>No positions imported.</p>;
  let offset = 0;
  const slices = [...groups]
    .sort((a, b) => b[1] - a[1])
    .map(([pos, n]) => {
      const start = offset;
      offset += (n * 100) / total;
      return { pos, n, start, size: offset - start };
    });
  return (
    <div className="positions">
      <div className="ring">
        <svg viewBox="0 0 120 120" aria-hidden="true">
          {slices.map(({ pos, start, size }) => (
            <circle
              key={pos}
              cx="60"
              cy="60"
              r="50"
              stroke={color(pos)}
              fill="none"
              strokeWidth="15"
              pathLength="100"
              strokeDasharray={Math.max(size - 0.5, size * 0.88) + " 100"}
              strokeDashoffset={-start}
            />
          ))}
        </svg>
        <span>
          <strong>{total}</strong>Players
        </span>
      </div>
      <div>
        {slices.map(({ pos, n }) => (
          <div className="legend" key={pos}>
            <i style={{ background: color(pos) }} />
            {{ G: "Guards", C: "Centers", F: "Forwards" }[pos] || pos}
            <b>{n}</b>
            <span>{Math.round((n * 100) / total)}%</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export function AmountBars({ items }) {
  const max = Math.max(1, ...items.map((x) => Number(x.value)));
  if (!items.length) return <p>No amounts imported.</p>;
  return (
    <div className="amounts">
      {items.map(({ label, value }, i) => (
        <div key={i}>
          <span>{label}</span>
          <span className="track">
            {value != null && (
              <motion.i
                initial={{ scaleX: 0 }}
                animate={{ scaleX: 1 }}
                style={{ width: (100 * value) / max + "%" }}
              />
            )}
          </span>
          <b>{format(value)}</b>
        </div>
      ))}
    </div>
  );
}
