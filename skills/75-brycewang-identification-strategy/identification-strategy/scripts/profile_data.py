#!/usr/bin/env python3
"""Read the treatment structure off the data and compare it with what was claimed.

Researchers often describe their design from memory ("it is a clean 2x2",
"the score decides"). This reads a CSV and reports what the data say: adoption
cohorts, never-treated and always-treated units, pre-periods, switching off,
entry and exit, or the treatment jump and heaping at a cutoff. With ``--facts``
it fills in unknown facts for ``screen_designs.py`` and lists every conflict
between the facts file and the data.

The design is chosen before anyone looks at effects (Rubin 2008). ``--outcome``
therefore only checks where the outcome is *missing*; its values are never
parsed, summarised or printed.

    python3 profile_data.py panel.csv --unit city --time year --treat pilot
    python3 profile_data.py panel.csv --unit firm --time year --treat pilot --assigned-at city \\
        --outcome patents --claimed-start 2014
    python3 profile_data.py apps.csv --running score --cutoff 60 --treat funded
    python3 profile_data.py panel.csv --unit city --time year --treat pilot \\
        --facts facts.json --write facts.json

Stdlib only, Python 3.9+. Exit codes: 0 ok, 2 bad input, 3 claims conflict with data.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
from typing import Any

MISSING = {"", "na", "nan", "n/a", "null", "none", "."}
TRUE, FALSE = {"true", "yes", "t"}, {"false", "no", "f"}


class DataError(ValueError):
    pass


def number(text: str) -> float | None:
    """A finite float, or None when the cell is missing. Anything else raises."""
    t = text.strip().lower()
    if t in MISSING:
        return None
    if t in TRUE or t in FALSE:
        return float(t in TRUE)
    try:
        val = float(t)
    except ValueError:
        raise DataError(f"expected a number, got {text!r}") from None
    if not math.isfinite(val):
        raise DataError(f"expected a finite number, got {text!r}")
    return val


def read_rows(path: str, columns: list[str]) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        absent = [c for c in columns if c not in (reader.fieldnames or [])]
        if absent:
            raise DataError(f"column(s) not in the file: {', '.join(absent)}; "
                            f"available: {', '.join(reader.fieldnames or [])}")
        rows = [{c: (r.get(c) or "") for c in columns} for r in reader]
    if not rows:
        raise DataError("the file has no data rows")
    return rows


MONTHS = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}


def period_key(value: str) -> tuple[float, ...]:
    """Sortable key for the ways people write periods: 2011, 2011-03, 2011Q3, Q32011, 2011m3, Mar 2011, 3/2011, 2011年3月."""
    v = value.strip().lower()
    try:
        return (float(v),)
    except ValueError:
        pass
    if m := re.fullmatch(r"(\d{4})\D{0,3}(\d{1,2})(?:\D{1,2}(\d{1,2}))?(?:\D.*)?", v):  # year first
        return tuple(float(g) for g in m.groups() if g)
    if m := re.fullmatch(r"(?:q|m)?(\d)\D{0,3}(\d{4})|(\d{1,2})\D{1,3}(\d{4})", v):  # quarter or month first
        a, y = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
        return float(y), float(a)
    if (m := re.search(r"[a-z]{3}", v)) and m.group() in MONTHS and (y := re.search(r"\d{4}", v)):
        d = re.search(r"(?<!\d)\d{1,2}(?!\d)", v)
        return (float(y.group()), float(MONTHS[m.group()]), *([float(d.group())] if d else []))
    raise ValueError(value)


def time_order(values: set[str]) -> dict[str, int]:
    """Rank periods by date; text that is not a recognised period sorts alphabetically."""
    try:
        keyed = sorted(values, key=period_key)
    except ValueError:
        keyed = sorted(values)
    return {v: i for i, v in enumerate(keyed)}


def profile_panel(rows: list[dict[str, str]], unit: str, time: str, treat: str,
                  assigned_at: str | None = None, outcome: str | None = None,
                  claimed_start: str | None = None) -> dict[str, Any]:
    warnings: list[str] = []
    conflicts: list[str] = []
    kept, dropped = [], 0
    for r in rows:
        d = number(r[treat])
        if d is None or r[unit].strip().lower() in MISSING or r[time].strip().lower() in MISSING:
            dropped += 1
            continue
        has_y = outcome is None or r[outcome].strip().lower() not in MISSING
        kept.append((r[unit].strip(), r[time].strip(), d,
                     (r[assigned_at].strip() if assigned_at else r[unit].strip()), has_y))
    if not kept:
        raise DataError("no rows with unit, time and treatment all present")
    if dropped:
        warnings.append(f"{dropped} row(s) dropped for missing unit, time or treatment")
    order = time_order({k[1] for k in kept})
    label = {i: v for v, i in order.items()}
    dup = sum(c - 1 for c in Counter((k[0], k[1]) for k in kept).values() if c > 1)
    if dup:
        warnings.append(f"{dup} duplicate unit-time row(s): the unit-time key is not unique, so check it before trusting the cohorts below")

    values = {k[2] for k in kept}
    binary = values <= {0.0, 1.0}
    path: dict[str, dict[int, float]] = defaultdict(dict)
    group: dict[str, set[str]] = defaultdict(set)
    y_periods: dict[str, set[int]] = defaultdict(set)
    for u, t, d, g, has_y in kept:
        if has_y:
            y_periods[u].add(order[t])
        path[u][order[t]] = max(d, path[u].get(order[t], d))
        group[u].add(g)
    if assigned_at:
        movers = sum(1 for gs in group.values() if len(gs) > 1)
        if movers:
            warnings.append(f"{movers} unit(s) change '{assigned_at}' over time; assign each to its pre-policy value")

    n_periods = len(order)
    never, always, cohorts = [], [], defaultdict(list)
    reversals = entered_after = left_early = 0
    pre: list[int] = []
    pre_by_cohort: dict[int, list[int]] = defaultdict(list)
    for u, s in path.items():
        ts = sorted(s)
        on = [t for t in ts if s[t] > 0]
        if not on:
            never.append(u)
            continue
        first = on[0]
        if any(s[t] == 0 for t in ts if t > first):
            reversals += 1
        if first == ts[0]:
            if ts[0] > 0:
                entered_after += 1  # joins the panel already treated
            always.append(u)
            continue
        cohorts[first].append(u)
        pre.append(sum(1 for t in ts if t < first))
        pre_by_cohort[first].append(pre[-1])
        if ts[-1] < n_periods - 1:
            left_early += 1

    usable_groups = {g for us in cohorts.values() for u in us for g in group[u]}
    treated_groups = usable_groups | {g for u in always for g in group[u]}
    never_groups = {g for u in never for g in group[u]} - treated_groups
    partial = {g for u in never for g in group[u]} & treated_groups
    if assigned_at and partial:
        warnings.append(f"{len(partial)} '{assigned_at}' group(s) contain both treated and never-treated units: "
                        "either treatment is not assigned at that level or the coding is wrong")
    dates = sorted(cohorts)
    clean = bool(cohorts) and (bool(never) or len(dates) > 1)
    def names(units: list[str]) -> str:
        gs = sorted({g for u in units for g in group[u]})
        return ", ".join(gs[:12]) + (f" and {len(gs) - 12} more" if len(gs) > 12 else "")

    if claimed_start is not None:
        if claimed_start not in order:
            raise DataError(f"--claimed-start {claimed_start!r} is not a period in the data")
        c0 = order[claimed_start]
        early = [u for t in dates if t < c0 for u in cohorts[t]] + [u for u in always if min(path[u]) < c0]
        late = [u for t in dates if t > c0 for u in cohorts[t]]
        if early:
            conflicts.append(f"treated before the claimed start {claimed_start}: {names(early)}")
        if late:
            conflicts.append(f"first treated after the claimed start {claimed_start}: {names(late)}")
    y_before = None
    if outcome is not None and cohorts:
        pre_seen = {t for f, us in cohorts.items() for u in us for t in y_periods[u] if t < f}
        others = never or cohorts[dates[-1]]
        y_before = bool(pre_seen) and any(y_periods[u] & pre_seen for u in others)
        share = 1 - sum(k[4] for k in kept) / len(kept)
        if share:
            warnings.append(f"the outcome is missing in {share:.1%} of rows: check whether that differs by treatment")
    if always:
        warnings.append(f"{len(always)} unit(s) are treated in their first observed period ({names(always)}): they have no pre-period, "
                        "cannot contribute to an ATT, and must not serve as comparisons")
    if cohorts and not never and len(dates) > 1:
        warnings.append(f"no never-treated units: effects are only identified before {label[dates[-1]]}, when the last cohort starts")
    if entered_after:
        warnings.append(f"{entered_after} unit(s) enter the panel late and already treated")
    if left_early:
        warnings.append(f"{left_early} treated unit(s) leave before the panel ends: check whether exit is caused by treatment")

    facts: dict[str, Any] = {
        "known_start_date": True if cohorts else None,
        "dated_policy": clean,
        "outcome_observed_before": y_before,
        "clean_comparison_exists": clean,
        "treatment_binary": binary,
        "absorbing": reversals == 0 if (cohorts or always) else None,
        "staggered": len(dates) > 1 if cohorts else None,
        "n_treated_units": len(usable_groups),  # always-treated units identify nothing
        "n_comparison_units": len(never_groups),
        # The cohort with the shortest history decides; its median ignores stray late entrants.
        "n_pre_periods": min(int(median(v)) for v in pre_by_cohort.values()) if pre else 0,
    }
    return {
        "kind": "panel",
        "rows_used": len(kept), "units": len(path), "periods": n_periods,
        "assignment_level": assigned_at or unit,
        "balanced_unit_share": round(sum(len(s) == n_periods for s in path.values()) / len(path), 3),
        "treatment_values": sorted(values)[:10], "never_treated_units": len(never), "always_treated_units": len(always),
        "cohorts": [{"first_treated": label[t], "units": len(cohorts[t]),
                     "groups": len({g for u in cohorts[t] for g in group[u]}), "names": names(cohorts[t])} for t in dates],
        "pre_periods": {"min": min(pre), "max": max(pre)} if pre else None,
        "units_switching_off": reversals,
        "facts": facts, "warnings": warnings, "conflicts": conflicts,
    }


def binom_two_sided(k: int, n: int) -> float:
    """Exact two-sided p-value for k successes in n fair coin flips."""
    if n == 0:
        return 1.0
    lo = min(k, n - k)
    log_half = n * math.log(0.5)
    tail = sum(math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + log_half)
               for i in range(lo + 1))
    return min(1.0, 2 * tail)


def profile_cutoff(rows: list[dict[str, str]], running: str, cutoff: float, treat: str,
                   nearest: int = 50) -> dict[str, Any]:
    warnings: list[str] = []
    pts = []
    for r in rows:
        x, d = number(r[running]), number(r[treat])
        if x is not None and d is not None:
            pts.append((x - cutoff, d))
    if not pts:
        raise DataError("no rows with the running variable and treatment both present")
    if len(pts) < len(rows):
        warnings.append(f"{len(rows) - len(pts)} row(s) dropped for missing running variable or treatment")
    left = sorted((p for p in pts if p[0] < 0), key=lambda p: -p[0])
    right = sorted((p for p in pts if p[0] >= 0), key=lambda p: p[0])
    if not left or not right:
        raise DataError(f"all observations are on one side of the cutoff {cutoff}")
    near_l, near_r = left[:nearest], right[:nearest]
    rate_l = sum(d for _, d in near_l) / len(near_l)
    rate_r = sum(d for _, d in near_r) / len(near_r)
    jump = rate_r - rate_l

    # Take the points closest to the cutoff from both sides pooled. With a locally flat
    # density each is a fair coin flip, so the count test has its stated size.
    pool = sorted(pts, key=lambda p: abs(p[0]))[:2 * nearest]
    half = abs(pool[-1][0])
    n_l = sum(1 for x, _ in pool if x < 0)
    n_r = len(pool) - n_l
    distinct = len({x for x, _ in pts})
    at_cutoff = sum(1 for x, _ in pts if x == 0)
    coarse = distinct < 50 or distinct < 0.05 * len(pts)
    p = None if coarse else binom_two_sided(n_l, n_l + n_r)
    if coarse:
        warnings.append(f"the running variable takes only {distinct} distinct values: use methods for a discrete running "
                        "variable (Kolesár and Rothe 2018); the count comparison is skipped")
    elif p is not None and p < 0.05:
        warnings.append(f"counts are uneven next to the cutoff ({n_l} left vs {n_r} right, p = {p:.3g}): possible sorting. "
                        "Run a proper density test (rddensity) and find out who controls the score")
    if len(near_l) < nearest or len(near_r) < nearest:
        warnings.append(f"fewer than {nearest} observations on one side of the cutoff")
    if abs(jump) < 0.1:
        warnings.append(f"the treatment rate moves only {jump:+.2f} at the cutoff: little or no first stage")
    facts: dict[str, Any] = {
        "running_variable_observed": True,
        "treatment_jumps_at_cutoff": abs(jump) >= 0.1,
        "enough_obs_near_cutoff": len(near_l) >= nearest and len(near_r) >= nearest,
        "treatment_binary": {d for _, d in pts} <= {0.0, 1.0},
    }
    return {
        "kind": "cutoff", "rows_used": len(pts), "cutoff": cutoff,
        "left": len(left), "right": len(right), "distinct_values": distinct, "exactly_at_cutoff": at_cutoff,
        "treatment_rate_nearest": {"n_each_side": [len(near_l), len(near_r)], "left": round(rate_l, 3),
                                   "right": round(rate_r, 3), "jump": round(jump, 3)},
        "type": "sharp" if {d for _, d in left} == {0.0} and {d for _, d in right} == {1.0}
                or {d for _, d in left} == {1.0} and {d for _, d in right} == {0.0} else "fuzzy",
        "count_check": {"half_width": half, "left": n_l, "right": n_r, "p_value": p},
        "facts": facts, "warnings": warnings, "conflicts": [],
    }


def merge(doc: dict[str, Any], found: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    """Fill unknown facts from the data; report, but never silently overwrite, contradictions."""
    target = doc.setdefault("facts", {})
    conflicts = []
    for k, v in found.items():
        if v is None:
            continue
        if target.get(k) is None:
            target[k] = v
        elif target[k] != v:
            conflicts.append(f"{k}: the facts file says {json.dumps(target[k])}, the data say {json.dumps(v)}")
    return doc, conflicts


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Profile the treatment structure of a CSV (never reads outcome values).")
    ap.add_argument("csv")
    ap.add_argument("--treat", required=True, help="treatment column (0/1 or a dose)")
    ap.add_argument("--unit")
    ap.add_argument("--time")
    ap.add_argument("--assigned-at", help="column for the level where treatment is assigned, e.g. city for firm data")
    ap.add_argument("--outcome", help="outcome column; only its missingness is checked")
    ap.add_argument("--claimed-start", help="the start period the user stated, to be checked against the data")
    ap.add_argument("--running", help="running variable, for a cutoff design")
    ap.add_argument("--cutoff", type=float)
    ap.add_argument("--facts", help="facts JSON to compare with the data and fill in")
    ap.add_argument("--write", help="write the merged facts here (needs --facts)")
    args = ap.parse_args(argv)
    panel, cut = bool(args.unit and args.time), args.running is not None and args.cutoff is not None
    if panel == cut:
        ap.error("give either --unit and --time, or --running and --cutoff")
    if cut and (args.outcome or args.claimed_start or args.assigned_at):
        ap.error("--outcome, --claimed-start and --assigned-at apply to panel data")
    if args.write and not args.facts:
        ap.error("--write needs --facts")
    try:
        if panel:
            cols = [args.unit, args.time, args.treat] + [c for c in (args.assigned_at, args.outcome) if c]
            out = profile_panel(read_rows(args.csv, cols), args.unit, args.time, args.treat, args.assigned_at,
                                args.outcome, args.claimed_start)
        else:
            out = profile_cutoff(read_rows(args.csv, [args.running, args.treat]), args.running, args.cutoff, args.treat)
        if args.facts:
            doc = json.loads(Path(args.facts).read_text(encoding="utf-8"))
            if not isinstance(doc, dict) or not isinstance(doc.get("facts", {}), dict):
                raise DataError(f"{args.facts}: expected an object with a 'facts' object")
            doc, conflicts = merge(doc, out["facts"])
            out["conflicts"] += conflicts
            if args.write:
                Path(args.write).write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except (OSError, ValueError, csv.Error) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 3 if out["conflicts"] else 0


if __name__ == "__main__":
    sys.exit(main())
