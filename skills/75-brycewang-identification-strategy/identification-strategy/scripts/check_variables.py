#!/usr/bin/env python3
"""Check the variable-level half of a research design.

A design can be right and still fail on its columns: a control that treatment
changed, a confounder left out, the instrument also used as a control. The input
is a variables file, or a design card with a ``variables`` object:

    {"design": "selection-on-observables", "treatment": "training", "outcome": "wage",
     "unit": null, "time": null, "instrument": null, "running_variable": null, "cutoff": null,
     "controls": {"age": "before", "tenure": "unknown"},      # fixed before treatment? before | after | unknown
     "excluded": {"occupation": "chosen after training"},     # considered and left out, with the reason
     "graph": ["ability -> training", "ability -> wage"],     # optional: what causes what
     "unmeasured": ["ability"],                               # graph nodes nobody measured
     "absorbed": []}                                          # graph nodes the design removes (fixed effects)

- structure: the roles the design needs are filled, and no column plays two roles;
- graph:     do the controls close every back door, and is any of them caused by treatment?
             For instrument designs: is the instrument cut off from the outcome except through treatment?
- data:      with --data, columns exist, vary, and are all accounted for. Outcome values are never read.

    python3 check_variables.py variables.json [--data panel.csv] [--json]

A graph result is only as good as the graph: it says what follows from the arrows
drawn, not whether they are right. Stdlib only, Python 3.9+.
Exit codes: 0 no problems, 1 problems, 2 bad input.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import re
import sys
from pathlib import Path
from typing import Any, Iterable

PANEL = ("did", "triple-diff", "dose-did", "synthetic-control")
CUTOFF = ("rd", "diff-in-disc", "geographic-rd", "kink")
INSTRUMENT = ("iv", "encouragement-iv", "shift-share")
SERIES = ("rd-in-time", "interrupted-time-series")
# Roles each design cannot do without, beyond treatment and outcome.
NEEDS: dict[str, tuple[str, ...]] = {
    "experiment": (), "selection-on-observables": (),
    **{d: ("unit", "time") for d in PANEL}, **{d: ("running_variable", "cutoff") for d in CUTOFF},
    **{d: ("instrument",) for d in INSTRUMENT}, **{d: ("time",) for d in SERIES},
}
NEEDS["diff-in-disc"] += ("time",)
ROLES = ("treatment", "outcome", "unit", "time", "instrument", "running_variable")
KEYS = {*ROLES, "design", "cutoff", "controls", "excluded", "graph", "unmeasured", "absorbed"}
TIMING = ("before", "after", "unknown")
EDGE = re.compile(r"^\s*(.+?)\s*(<->|->|<-)\s*(.+?)\s*$")


class SpecError(ValueError):
    pass


def names(value: Any) -> list[str]:
    """A role may name one column or several."""
    return [] if value is None else [str(v) for v in value] if isinstance(value, list) else [str(value)]


def load_spec(raw: dict[str, Any]) -> dict[str, Any]:
    spec = raw.get("variables", raw)
    if not isinstance(spec, dict):
        raise SpecError("'variables' must be an object")
    spec = {k: v for k, v in spec.items() if not k.startswith("_")}
    if "variables" in raw:
        spec.setdefault("design", raw.get("design"))
    unknown = sorted(set(spec) - KEYS)
    if unknown:
        raise SpecError(f"unknown key(s): {', '.join(unknown)}")
    if spec.get("design") not in NEEDS:
        raise SpecError(f"design '{spec.get('design')}' is not one of {', '.join(NEEDS)}")
    for key in ("controls", "excluded"):
        if not isinstance(spec.setdefault(key, {}), dict):
            raise SpecError(f"'{key}' must map each variable to a {'timing' if key == 'controls' else 'reason'}")
    for key in ("graph", "unmeasured", "absorbed"):
        if not isinstance(spec.setdefault(key, []), list):
            raise SpecError(f"'{key}' must be a list")
    bad = [f"{c}: {t!r}" for c, t in spec["controls"].items() if t not in TIMING]
    if bad:
        raise SpecError(f"control timing must be one of {', '.join(TIMING)} ({'; '.join(bad)})")
    return spec


# --------------------------------------------------------------- graph

class Graph:
    def __init__(self, edges: Iterable[str]):
        self.parents: dict[str, set[str]] = {}
        self.latent: set[str] = set()
        for text in edges:
            m = EDGE.match(str(text))
            if not m:
                raise SpecError(f"cannot read graph edge {text!r}; write 'cause -> effect'")
            a, arrow, b = m.groups()
            if arrow == "<->":  # an unmeasured common cause
                u = f"U({a},{b})"
                self.latent.add(u)
                self._add(u, a)
                self._add(u, b)
            else:
                self._add(*((a, b) if arrow == "->" else (b, a)))
        self.nodes = sorted(self.parents)
        self._refuse_cycles()

    def _add(self, cause: str, effect: str) -> None:
        self.parents.setdefault(cause, set())
        self.parents.setdefault(effect, set()).add(cause)

    def _refuse_cycles(self) -> None:
        left = {n: set(p) for n, p in self.parents.items()}
        while left:
            roots = [n for n, p in left.items() if not p]
            if not roots:
                raise SpecError(f"the graph has a cycle through {', '.join(sorted(left))}; "
                                "split a variable that feeds back on itself by period (x_2010 -> y_2011)")
            for r in roots:
                del left[r]
            for p in left.values():
                p.difference_update(roots)

    def children(self, n: str) -> list[str]:
        return [c for c in self.nodes if n in self.parents[c]]

    def ancestors(self, of: Iterable[str]) -> set[str]:
        seen, stack = set(), list(of)
        while stack:
            for p in self.parents[stack.pop()]:
                if p not in seen:
                    seen.add(p)
                    stack.append(p)
        return seen

    def descendants(self, of: str) -> set[str]:
        return {n for n in self.nodes if of in self.ancestors([n])}

    def without_effects_of(self, nodes: Iterable[str]) -> "Graph":
        """Copy with every arrow out of ``nodes`` removed: what is left is non-causal association."""
        g, gone = object.__new__(Graph), set(nodes)
        g.nodes, g.latent = self.nodes, self.latent
        g.parents = {n: p - gone for n, p in self.parents.items()}
        return g

    def open_path(self, a: str, b: str, given: Iterable[str]) -> list[str] | None:
        """Shortest walk that carries association from a to b given a set, or None if d-separated."""
        given = set(given)
        opened = given | self.ancestors(given)  # a collider is open if it or a descendant is conditioned on
        start = (a, "up")
        came: dict[tuple[str, str], tuple[str, str] | None] = {start: None}
        queue = [start]
        for state in queue:
            node, way = state
            if node == b:
                walk, s = [], state
                while s is not None:
                    walk.append(s)
                    s = came[s]
                return self._draw([n for n, _ in reversed(walk)])
            nxt = []
            if way == "up" and node not in given:
                nxt = [(p, "up") for p in sorted(self.parents[node])] + [(c, "down") for c in self.children(node)]
            elif way == "down":
                if node not in given:
                    nxt += [(c, "down") for c in self.children(node)]
                if node in opened:
                    nxt += [(p, "up") for p in sorted(self.parents[node])]
            for s in nxt:
                if s not in came:
                    came[s] = state
                    queue.append(s)
        return None

    def _draw(self, path: list[str]) -> list[str]:
        out = path[:1]
        for x, y in zip(path, path[1:]):
            out += ["->" if x in self.parents[y] else "<-", y]
        return out


def adjustment_sets(g: Graph, t: str, y: str, usable: set[str], fixed: set[str], limit: int = 3) -> list[list[str]]:
    """Smallest sets of usable variables that close every back door from t to y; [] if none exists."""
    back = g.without_effects_of([t])
    pool = sorted((usable & g.ancestors([t, y])) - g.descendants(t) - {t, y} - fixed)
    # If the ancestors do not work together, no other set does either.
    if back.open_path(t, y, fixed | set(pool)):
        return []
    if len(pool) <= 14:
        for size in range(len(pool) + 1):
            found = [list(c) for c in itertools.combinations(pool, size) if not back.open_path(t, y, fixed | set(c))]
            if found:
                return found[:limit]
    for v in list(pool):  # large graph: drop what is not needed, one at a time
        if not back.open_path(t, y, fixed | (set(pool) - {v})):
            pool.remove(v)
    return [pool]


def check_graph(spec: dict[str, Any]) -> tuple[list[str], list[str]]:
    problems: list[str] = []
    notes: list[str] = []
    g = Graph(spec["graph"])
    treats, outs, zs = names(spec.get("treatment")), names(spec.get("outcome")), names(spec.get("instrument"))
    missing = [n for n in (*treats, *outs) if n not in g.parents]
    if missing:
        return [f"the graph never mentions {', '.join(missing)}"], notes
    hidden = set(spec["unmeasured"]) | g.latent
    controls = set(spec["controls"])
    if controls & hidden:
        problems.append(f"controls listed as unmeasured: {', '.join(sorted(controls & hidden))}")
    outside = sorted(controls - set(g.nodes))
    if outside:
        notes.append(f"controls not in the graph, so not checked: {', '.join(outside)}")
    design = spec["design"]
    # What the design itself holds fixed: declared, plus unit and period for panels and the score at a cutoff.
    fixed = set(spec["absorbed"])
    fixed |= set(names(spec.get("unit")) + names(spec.get("time"))) if design in PANEL else set()
    fixed |= set(names(spec.get("running_variable"))) if design in CUTOFF else set()
    fixed &= set(g.nodes)
    given = (controls & set(g.nodes)) | fixed
    usable = set(g.nodes) - hidden - set(zs)
    for t in treats:
        after = g.descendants(t)
        for c in sorted(given & after):
            problems.append(f"'{c}' is caused by {t} in your graph: conditioning on it removes part of the effect or opens a biasing path")
        for y in outs:
            if y not in after:
                notes.append(f"the graph has no causal path from {t} to {y}")
            if design in SERIES:
                continue
            if zs:
                problems += _instrument(g, zs, t, y, given)
                continue
            path = g.without_effects_of([t]).open_path(t, y, given - after)
            sets = adjustment_sets(g, t, y, usable, fixed)
            shown = " or ".join("{" + ", ".join(s) + "}" if s else "{} (nothing needed)" for s in sets)
            if path:
                problems.append(f"a back door is open: {' '.join(path)}")
                problems.append(f"smallest measured sets that would close every back door: {shown}" if sets else
                                "no set of measured variables closes every back door: more controls will not help, find variation in assignment")
            elif sets:
                notes.append(f"controls close every back door in this graph; smallest sufficient sets: {shown}")
    notes += implications(g, hidden)
    return problems, notes


def _instrument(g: Graph, zs: list[str], t: str, y: str, given: set[str]) -> list[str]:
    out = []
    cut = g.without_effects_of([t])
    for z in zs:
        if z not in g.parents:
            out.append(f"the graph never mentions the instrument {z}")
            continue
        if not g.open_path(z, t, given):
            out.append(f"instrument {z} is not connected to {t} given the controls")
        path = cut.open_path(z, y, given)
        if path:
            out.append(f"instrument {z} reaches {y} without going through {t}: {' '.join(path)}")
    return out


def implications(g: Graph, hidden: set[str], limit: int = 4) -> list[str]:
    """Independences the graph predicts between measured variables. A failed one refutes the graph."""
    out = []
    for a, b in itertools.combinations([n for n in g.nodes if n not in hidden], 2):
        if a in g.parents[b] or b in g.parents[a]:
            continue
        given = (g.parents[a] | g.parents[b]) - {a, b}
        if not given & hidden and not g.open_path(a, b, given):
            out.append(f"testable: {a} and {b} should be unrelated" + (f" given {', '.join(sorted(given))}" if given else ""))
    return out[:limit]


# --------------------------------------------------------------- structure and data

def check_structure(spec: dict[str, Any]) -> tuple[list[str], list[str]]:
    problems, notes = [], []
    design = spec["design"]
    for role in ("treatment", "outcome", *NEEDS[design]):
        if spec.get(role) in (None, "", []):
            problems.append(f"design '{design}' needs '{role}'")
    roles: dict[str, list[str]] = {}
    for role in ROLES:
        for col in names(spec.get(role)):
            roles.setdefault(col, []).append(role)
    for col, rs in roles.items():
        if len(rs) > 1 and set(rs) != {"time", "running_variable"}:
            problems.append(f"'{col}' is used as {' and '.join(rs)}")
        if col in spec["controls"]:
            problems.append(f"'{col}' is the {rs[0]} and also a control")
    for col, timing in spec["controls"].items():
        if col in spec["excluded"]:
            problems.append(f"'{col}' is both a control and excluded")
        if timing == "after":
            problems.append(f"'{col}' is measured after treatment: drop it, or use its value from before")
        elif timing == "unknown":
            problems.append(f"'{col}': settle whether it was fixed before treatment, or drop it")
    if design == "selection-on-observables" and not spec["controls"]:
        problems.append("this design rests entirely on its controls, and none is listed")
    if design in CUTOFF + ("experiment",) and spec["controls"]:
        notes.append("controls here only add precision; the estimate should barely move without them")
    return problems, notes


def _tokens(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", name.lower())


def check_data(spec: dict[str, Any], path: str) -> tuple[list[str], list[str]]:
    problems, notes = [], []
    outs = names(spec.get("outcome"))
    treats = names(spec.get("treatment"))
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        columns = [c for c in (reader.fieldnames or []) if c]
        have = set(columns)
        used = [c for role in ROLES for c in names(spec.get(role))] + list(spec["controls"])
        for col in dict.fromkeys(used):
            if col not in have:
                problems.append(f"no column '{col}' in the data")
        watch = [c for c in dict.fromkeys(used) if c in have and c not in outs]
        unit, time = names(spec.get("unit")), names(spec.get("time"))
        panel = spec["design"] in PANEL and unit and time and set(unit + time) <= have
        controls = [c for c in spec["controls"] if c in have]
        values: dict[str, set[str]] = {c: set() for c in watch}
        by_treat: dict[str, dict[str, set[str]]] = {c: {} for c in controls}
        first: dict[tuple[str, ...], dict[str, str]] = {}
        moves: set[str] = set()
        t = treats[0] if len(treats) == 1 and treats[0] in have else None
        low = high = None
        score = names(spec.get("running_variable"))
        for row in reader:
            for c in watch:
                if row[c] not in (None, "") and len(values[c]) < 50:
                    values[c].add(row[c])
            if t:
                for c in controls:
                    seen = by_treat[c].setdefault(row[t] or "", set())
                    if len(seen) < 3:
                        seen.add(row[c] or "")
            if panel:
                base = first.setdefault(tuple(row[u] or "" for u in unit), {c: row[c] or "" for c in controls})
                moves.update(c for c in controls if (row[c] or "") != base[c])
            if len(score) == 1 and score[0] in have:
                try:
                    v = float(row[score[0]] or "nan")
                except ValueError:
                    continue
                if v == v:
                    low, high = v if low is None else min(low, v), v if high is None else max(high, v)
    for c in watch:
        if len(values[c]) < 2:
            problems.append(f"'{c}' does not vary in the data")
    cutoff = spec.get("cutoff")
    if isinstance(cutoff, (int, float)) and low is not None and not low < cutoff < high:
        problems.append(f"cutoff {cutoff} is not inside the range of '{score[0]}' ({low:g} to {high:g})")
    for c in controls:
        groups = by_treat[c]
        if 2 <= len(groups) <= 10 and all(len(v) == 1 for v in groups.values()) and len({next(iter(v)) for v in groups.values()}) > 1:
            problems.append(f"'{c}' takes one value per treatment group: it is the treatment again, not a control")
        elif panel and c not in moves:
            notes.append(f"'{c}' never changes within a unit: unit fixed effects absorb it; interact it with time or leave it out")
        elif panel:
            notes.append(f"'{c}' changes over time: use its pre-treatment value unless treatment clearly cannot move it")
        for core in (*treats, *outs):
            if len(_tokens(core)) > 2 and _tokens(core) in _tokens(c):
                notes.append(f"'{c}' looks derived from '{core}': check it is not a lead, an interaction, or a component of it")
    loose = [c for c in columns if c not in used and c not in spec["excluded"]]
    if loose:
        shown = ", ".join(loose[:25]) + (f" and {len(loose) - 25} more" if len(loose) > 25 else "")
        notes.append(f"{len(loose)} column(s) neither used nor excluded; decide on each: {shown}")
    return problems, notes


def check(raw: dict[str, Any], data: str | None = None) -> dict[str, Any]:
    spec = load_spec(raw)
    parts = [check_structure(spec)]
    if spec["graph"]:
        parts.append(check_graph(spec))
    elif spec["design"] == "selection-on-observables":
        parts.append((["this design needs a graph: list what causes treatment and outcome, unmeasured causes included"], []))
    if data:
        parts.append(check_data(spec, data))
    return {"problems": [p for ps, _ in parts for p in ps], "notes": [n for _, ns in parts for n in ns]}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Check treatment, outcome, controls and instruments of a design.")
    ap.add_argument("spec", help="variables JSON, or a design card with a 'variables' object")
    ap.add_argument("--data", help="CSV to check the columns against (outcome values are not read)")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args(argv)
    try:
        raw = json.loads(Path(args.spec).read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise SpecError("expected a JSON object")
        out = check(raw, args.data)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print("PROBLEMS:" if out["problems"] else "No problems found.")
        for p in out["problems"]:
            print(f"  - {p}")
        if out["notes"]:
            print("Notes:")
            for n in out["notes"]:
                print(f"  - {n}")
    return 1 if out["problems"] else 0


if __name__ == "__main__":
    sys.exit(main())
