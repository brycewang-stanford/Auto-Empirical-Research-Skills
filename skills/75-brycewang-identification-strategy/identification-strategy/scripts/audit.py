#!/usr/bin/env python3
"""One command: does the data file support the design the user describes?

    python3 audit.py data.csv                       # list the columns, then rerun with roles
    python3 audit.py d.csv --design did --outcome y --unit city --time year --treat pilot --controls gdp,pop
    python3 audit.py d.csv --design did --outcome y --unit city --time year --treat ever_treated --start 2015
    python3 audit.py d.csv --design ddd --outcome y --unit state --time year --treat law --group eligible
    python3 audit.py d.csv --design rd  --outcome y --running score --cutoff 60 --treat funded
    python3 audit.py d.csv --design iv  --outcome y --treat college --instrument near --controls age,south
    python3 audit.py d.csv --design observables --outcome y --treat trained --controls age,educ
    python3 audit.py d.csv --design sc  --outcome y --unit region --time year --treat law
    python3 audit.py d.csv --design its --outcome y --time month --start 2015-03
    python3 audit.py claims.csv --design its --time service_date --start 2023-08-01     # one row per event
    python3 audit.py d.csv --design iv --outcome y --treat jail --instrument judge_id --fe court,year

Every column without a role is tested too: a shock, a bad control or a sign of
sorting usually sits in a column the user never mentioned.

Outcomes of treated observations are never used, so no check can show the effect
(Rubin 2008). Outcomes of untreated observations serve pre-trends, pre-fit, placebos
and the search for confounders. For iv the outcome is used only in groups where the
instrument does not move treatment; for experiments only whether it is missing.

Findings: FATAL (the data contradict the design as described), DECIDE (a fact the
file does not hold settles it), LIMIT (goes into the paper), ok. Stdlib, Python 3.9+.
Exit codes: 0 nothing against the design, 1 FATAL or DECIDE findings, 2 bad input.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean, median, pstdev, stdev
from typing import Any, Callable, Iterable, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from profile_data import MISSING, DataError, binom_two_sided, number, period_key, time_order  # noqa: E402

Vec = list  # of float or None
DESIGNS = ("did", "ddd", "sc", "rd", "iv", "observables", "experiment", "its")
SENTINELS = {-9.0, -99.0, -999.0, -9999.0, 999.0, 9999.0, 99999.0}
CLOSENESS = re.compile(r"dist(?!ri)|neighb|border|adjacen|(^|_)near|spill|(^|_)km(_|$)|邻|距离|边界", re.I)
YEAR = re.compile(r"(?<!\d)((?:19|20)\d\d)(?!\d)")
MADE = re.compile(r"^(rownames|unnamed.*|_i.+|[lf]\d+_?.*|(lead|lag|pre|post|trend)_?\d+)$", re.I)  # event-time dummies and row counters
LATER = re.compile(r"(^|_)(post|after|followup|follow_up|endline|later)(_|$)|之后|事后", re.I)
FIXED = re.compile(r"found|birth|born|established|^sex$|gender|^female$|^male$|race|ethnic|成立|出生|性别|民族", re.I)
MEASURER = re.compile(r"interviewer|enumerator|surveyor|grader|rater$|assessor|(^|_)lab(_|$)|访员|调查员|评分员|阅卷", re.I)
IDLIKE = re.compile(r"(^|_)(id|code|no|idx|index|name)$|^id_|编号|代码", re.I)
MAX_LEVELS = 8
ALPHA = 0.02  # family-wise, across all columns tested for one question: many columns are scanned, so false alarms matter


# ------------------------------------------------------------------ statistics

def t_p(t: float, df: float) -> float:
    """Two-sided p-value of a t statistic (regularised incomplete beta, continued fraction)."""
    if math.isinf(t):
        return 0.0
    df = max(df, 1.0)
    x, a, b = df / (df + t * t), df / 2, 0.5
    if x >= 1:
        return 1.0
    if x <= 0:
        return 0.0

    def frac(a: float, b: float, x: float) -> float:
        tiny, c, d = 1e-300, 1.0, 1 - (a + b) * x / (a + 1)
        d = 1 / (d if abs(d) > tiny else tiny)
        h = d
        for m in range(1, 300):
            for num in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)),
                        -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
                d = 1 + num * d
                d = 1 / (d if abs(d) > tiny else tiny)
                c = 1 + num / c
                c = c if abs(c) > tiny else tiny
                h *= d * c
            if abs(d * c - 1) < 1e-12:
                break
        return h
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x))
    return front * frac(a, b, x) / a if x < (a + 1) / (a + b + 2) else 1 - front * frac(b, a, 1 - x) / b


def solve(a: list[list[float]], b: list[float]) -> list[float]:
    """Gaussian elimination with pivoting; collinear directions get coefficient 0."""
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    scale = [abs(a[i][i]) or 1.0 for i in range(n)]
    dead = set()
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(m[r][i]))
        if abs(m[p][i]) < 1e-10 * scale[i]:
            dead.add(i)
            continue
        m[i], m[p] = m[p], m[i]
        for r in range(n):
            if r != i and m[r][i]:
                f = m[r][i] / m[i][i]
                m[r] = [x - f * y for x, y in zip(m[r], m[i])]
    return [0.0 if i in dead else m[i][n] / m[i][i] for i in range(n)]


def wls(x: list[list[float]], y: list[float], w: Optional[list[float]] = None) -> tuple[list[float], list[float]]:
    """Weighted least squares; coefficients and heteroskedasticity-robust standard errors."""
    w = w or [1.0] * len(y)
    k = len(x[0])
    xx = [[sum(wi * r[i] * r[j] for wi, r in zip(w, x)) for j in range(k)] for i in range(k)]
    b = solve(xx, [sum(wi * r[i] * yi for wi, r, yi in zip(w, x, y)) for i in range(k)])
    e2 = [(wi * (yi - sum(p * q for p, q in zip(b, r)))) ** 2 for wi, r, yi in zip(w, x, y)]
    adj = len(y) / max(1, len(y) - k)
    se = []
    for j in range(k):
        a = solve(xx, [float(i == j) for i in range(k)])  # row j of the inverse
        se.append(math.sqrt(adj * sum(e * sum(p * q for p, q in zip(a, r)) ** 2 for e, r in zip(e2, x))))
    return b, se


class Partial:
    """Partial out controls and fixed effects, then regress one column on another with clustered errors."""

    def __init__(self, n: int, controls: list[Vec], absorb: list[list[str]], cluster: Optional[list[str]]):
        self.fe = [list(ids) for ids in absorb]
        self.cluster = cluster or [str(i) for i in range(n)]
        self.groups = len(set(self.cluster))
        self.q: list[Vec] = []
        for c in controls:
            v = self.clean(c)
            size = math.sqrt(sum(a * a for a in v))
            raw = math.sqrt(sum((a - 0) ** 2 for a in center(c)))
            if raw and size > 1e-6 * raw:
                self.q.append([a / size for a in v])

    def clean(self, v: Vec) -> Vec:
        v = center(v)
        for _ in range(60 if len(self.fe) > 1 else 1):
            shift = 0.0
            for ids in self.fe:
                tot: dict[str, list[float]] = {}
                for g, a in zip(ids, v):
                    s = tot.setdefault(g, [0.0, 0.0])
                    s[0] += a
                    s[1] += 1
                mean = {g: s / k for g, (s, k) in tot.items()}
                shift = max(shift, max(abs(m) for m in mean.values()))
                v = [a - mean[g] for g, a in zip(ids, v)]
            if shift < 1e-9:
                break
        for q in self.q:
            d = sum(a * b for a, b in zip(q, v))
            v = [b - d * a for a, b in zip(q, v)]
        return v

    def fit(self, y: Vec, x: Vec, rows: Optional[list[int]] = None) -> tuple[float, float, float]:
        """Slope of y on x (both already cleaned), its t statistic, and the correlation."""
        if rows is not None:
            y, x = [y[i] for i in rows], [x[i] for i in rows]
            y, x = center(y), center(x)
        cl = self.cluster if rows is None else [self.cluster[i] for i in rows]
        xx, yy = sum(a * a for a in x), sum(a * a for a in y)
        if xx < 1e-12 or yy < 1e-12:
            return 0.0, 0.0, 0.0
        b = sum(p * q for p, q in zip(x, y)) / xx
        score: dict[str, float] = defaultdict(float)
        for g, p, q in zip(cl, x, y):
            score[g] += p * (q - b * p)
        k = len(score)
        se = math.sqrt(sum(s * s for s in score.values()) * k / max(1, k - 1)) / xx
        return b, (b / se if se > 1e-12 * abs(b) else math.copysign(math.inf, b)), b * math.sqrt(xx / yy)


def center(v: Vec) -> Vec:
    """Mean-impute and demean, so every column keeps the same rows."""
    known = [a for a in v if a is not None]
    m = fmean(known) if known else 0.0
    return [0.0 if a is None else a - m for a in v]


def spread(v: Iterable[Optional[float]]) -> float:
    known = [a for a in v if a is not None]
    return pstdev(known) if len(known) > 1 else 0.0


def fmt(x: float) -> str:
    return "inf" if math.isinf(x) else f"{x:.3g}"


def pval(p: float) -> str:
    return "p<.001" if p < 0.001 else f"p={p:.3f}"


# ------------------------------------------------------------------ data

class Table:
    def __init__(self, path: str):
        with open(path, newline="", encoding="utf-8-sig") as fh:
            reader = csv.DictReader(fh)
            self.names = [c for c in (reader.fieldnames or []) if c]
            rows = list(reader)
        if not rows:
            raise DataError("the file has no data rows")
        self.raw = {c: [(r.get(c) or "").strip() for r in rows] for c in self.names}
        self.n = len(rows)
        self._num: dict[str, Optional[Vec]] = {}

    def add_column(self, name: str, values: Vec) -> None:
        self._num[name] = values
        self.raw[name] = ["" if v is None else repr(v) for v in values]

    def need(self, cols: Iterable[Optional[str]]) -> None:
        absent = [c for c in cols if c and c not in self.raw]
        if absent:
            raise DataError(f"column(s) not in the file: {', '.join(absent)}; available: {', '.join(self.names)}")

    def missing(self, col: str) -> list[bool]:
        return [v.lower() in MISSING for v in self.raw[col]]

    def num(self, col: str) -> Optional[Vec]:
        """The column as numbers, or None when it is text."""
        if col not in self._num:
            try:
                self._num[col] = [number(v) for v in self.raw[col]]
            except DataError:
                self._num[col] = None
        return self._num[col]

    def must_num(self, col: str) -> Vec:
        v = self.num(col)
        if v is None:
            raise DataError(f"column '{col}' must be numeric (0/1 for a treatment)")
        return v

    def dates(self, col: str) -> Optional[list[Optional[tuple[float, ...]]]]:
        """Calendar dates (at least year and month) as sortable keys, or None if the column holds something else."""
        if self.num(col) is not None:
            return None
        try:
            keys = [None if m else period_key(v) for v, m in zip(self.raw[col], self.missing(col))]
        except ValueError:
            return None
        return keys if all(k is None or len(k) > 1 and 1900 < k[0] < 2100 for k in keys) else None

    def groups(self, col: str) -> bool:
        """Could this column name groups that treatment was assigned to? Not dates, not measurements."""
        v = self.num(col)
        return not any(self.missing(col)) and self.dates(col) is None and (v is None or all(x == int(x) for x in v))

    def binary(self, col: str) -> Vec:
        """A 0/1 column; two text or number labels are mapped in sorted order."""
        v = self.num(col)
        if v is not None:
            return v
        levels = sorted({x for x, m in zip(self.raw[col], self.missing(col)) if not m})
        if len(levels) != 2:
            raise DataError(f"column '{col}' must be numeric or have two values, found {len(levels)}")
        return [None if m else float(x == levels[1]) for x, m in zip(self.raw[col], self.missing(col))]

    def features(self, cols: Iterable[str]) -> list[tuple[str, str, Vec]]:
        """(column, label, values): numbers as they are, short category lists as one 0/1 column per level."""
        out: list[tuple[str, str, Vec]] = []
        for c in cols:
            v, gone = self.num(c), self.missing(c)
            levels = Counter(x for x, m in zip(self.raw[c], gone) if not m)
            if len(levels) < 2:
                continue
            if v is not None:
                whole = all(a is None or a == int(a) for a in v)
                if whole and len(levels) > 0.95 * self.n and self.n > 20 and IDLIKE.search(c):
                    continue
                if not (IDLIKE.search(c) and whole and len(levels) > 2):
                    out.append((c, c, v))
                    continue
            if len(levels) <= MAX_LEVELS:
                for lev in sorted(levels)[1 if len(levels) == 2 else 0:]:
                    out.append((c, f"{c}={lev}", [None if m else float(x == lev) for x, m in zip(self.raw[c], gone)]))
        return out


class Report:
    ORDER = ("FATAL", "DECIDE", "LIMIT", "ok")

    def __init__(self) -> None:
        self.items: list[tuple[str, str, str]] = []
        self.unseen: list[str] = []

    def add(self, level: str, what: str, then: str = "") -> None:
        self.items.append((level, what, then))

    def result(self) -> dict[str, Any]:
        n = Counter(i[0] for i in self.items)
        head = ("The data contradict the design as described." if n["FATAL"] else
                "The design stands or falls on the DECIDE items: settle them with the user or the documentation." if n["DECIDE"] else
                "Nothing in the data speaks against the design" + ("; carry the limits into the paper." if n["LIMIT"] else "."))
        kept: list[dict[str, str]] = []
        for lev in self.ORDER:
            same: Counter = Counter()
            for a, b, c in self.items:
                if a != lev:
                    continue
                same[c] += 1
                if c and same[c] > 4:  # wide files: name the rest, do not repeat the advice
                    last = next(k for k in reversed(kept) if k["then"] == c and k["level"] == lev)
                    last["finding"] += ("; also: " if same[c] == 5 else "; ") + b.split(" (")[0]
                else:
                    kept.append({"level": a, "finding": b, "then": c})
        return {"verdict": head, "findings": kept, "not_visible_in_data": self.unseen}


def quality(tab: Table, rep: Report, used: list[str], outcome: Optional[str]) -> None:
    for c in tab.names:
        v = tab.num(c)
        if v is None:
            continue
        known = [a for a in v if a is not None]
        codes = Counter(a for a in known if a in SENTINELS)
        for code, k in codes.items():
            rest = [a for a in known if a not in SENTINELS]
            if k >= 3 and len(rest) > 10 and (code > max(rest) + 3 * spread(rest) or code < min(rest) - 3 * spread(rest)):
                rep.add("FATAL" if c in used else "LIMIT", f"'{c}' contains {k} values of {code:g}, far outside the rest: a missing-value code read as a number",
                        "recode to missing, rerun this audit, then see whether missingness differs by treatment")
    fine = any(len(set(tab.raw[c])) > 0.3 * tab.n for c in tab.names if tab.num(c) and not IDLIKE.search(c))
    twice = tab.n - len(set(zip(*(tab.raw[c] for c in tab.names))))
    chance = tab.n ** 2 / 2
    for c in tab.names:
        chance *= sum((k / tab.n) ** 2 for k in Counter(tab.raw[c]).values())
    if fine and twice > 5 + 10 * chance and twice > 0.003 * tab.n:
        rep.add("DECIDE", f"{twice} rows ({twice / tab.n:.1%}) repeat another row in every column",
                "usually a merge that multiplied rows: these units count twice and the standard errors are too small. Drop the copies, or show that they are different observations")
    if outcome:
        gone = sum(tab.missing(outcome))
        if gone:
            rep.add("ok", f"outcome missing in {gone / tab.n:.1%} of rows (whether that is related to treatment is tested separately)")


def chi2_tail(x: float, k: int) -> float:
    """Upper tail of a chi-square with k degrees of freedom (Wilson-Hilferty)."""
    z = ((x / k) ** (1 / 3) - (1 - 2 / (9 * k))) / math.sqrt(2 / (9 * k))
    return 0.5 * math.erfc(z / math.sqrt(2))


def step_of(v: Iterable[float]) -> float:
    """The last decimal place the numbers were written with."""
    return 10.0 ** -max(len(repr(x).split(".")[1]) if "." in repr(x) and "e" not in repr(x) and x != int(x) else 0 for x in v)


def capped(rep: Report, name: str, v: Vec) -> None:
    """Values piled up at the largest one: the outcome was cut off there."""
    known = [x for x in v if x is not None]
    count = Counter(known)
    if len(count) < 30 or len(known) < 100:
        return
    top = max(known)
    usual = sorted(count.values())[-2]
    if count[top] >= 10 and count[top] > 0.03 * len(known) and count[top] > 4 * min(usual, count.most_common(2)[1][1]):
        rep.add("LIMIT", f"{count[top] / len(known):.0%} of untreated '{name}' sit exactly at the largest value ({top:g}): it was cut off there",
                "changes above the limit cannot be seen, so effects and trends of groups near it are too small: use the uncapped source, or an outcome the limit does not touch (share above a level, median)")


def uneven_assignment(tab: Table, a: argparse.Namespace, rep: Report, d: Vec, cols: list[str], y: Optional[Vec], who: str) -> None:
    """Was the chance of assignment the same in every block? Do the unassigned fare differently where many are assigned?"""
    if set(d) - {0.0, 1.0, None}:
        return
    if a.cluster and all(len({d[i] for i in idx}) == 1 for idx in rows_by(tab.raw[a.cluster]).values()):
        draws = [idx[0] for idx in rows_by(tab.raw[a.cluster]).values()]
    else:
        draws = [i for i in range(tab.n)]
    draws = [i for i in draws if d[i] is not None]
    p = fmean(d[i] for i in draws)
    found = []
    for c in cols:
        if c == a.cluster or not tab.groups(c) or (tab.num(c) and not IDLIKE.search(c)):
            continue
        by: dict[str, list[float]] = defaultdict(list)
        for i in draws:
            by[tab.raw[c][i]].append(d[i])
        k = len(by)
        if not MAX_LEVELS < k <= len(draws) / 8:
            continue
        x = sum(len(v) * (fmean(v) - p) ** 2 for v in by.values()) / (p * (1 - p))
        pv = chi2_tail(x, k - 1)
        shares = sorted(fmean(v) for v in by.values() if len(v) >= 5)
        t = 0.0
        varied = len({round(v, 3) for v in shares}) >= 10 and k >= 30 and spread(shares) > 0.05
        if y and varied and c not in a.fe and len(draws) == sum(v is not None for v in d):  # does the untreated outcome go with the share treated around them?
            low = [i for i in draws if d[i] == 0 and y[i] is not None]
            if len(low) > 100:
                part = Partial(len(low), [], [[tab.raw[f][i] for i in low] for f in a.fe], [tab.raw[c][i] for i in low])
                around = part.clean([fmean(by[tab.raw[c][i]]) for i in low])
                t = part.fit(part.clean([y[i] for i in low]), around)[1] if spread(around) > 0.03 else 0.0
        found.append((pv, c, k, shares, t))
    if not found:
        return
    m = len(found)
    pv, c, k, shares, _ = min(found, key=lambda f: (f[0] > 1e-6, f[2]))
    if pv * m < 0.001 and c not in a.fe and shares:
        rep.add("DECIDE", f"{who} is not equally likely across '{c}' ({k} groups): {shares[len(shares) // 10]:.0%} to {shares[-1 - len(shares) // 10]:.0%} between the 10th and 90th percentile, more than chance allows",
                f"a plain comparison mixes places with different odds: add fixed effects for '{c}' (or weight by the inverse odds). If the odds were meant to be equal, ask what went wrong")
    pt, c, t = min((t_p(f[4], f[2] - 2), f[1], f[4]) for f in found)
    if pt * m < 0.005:
        rep.add("DECIDE", f"outcomes of those not assigned go with the share assigned in their '{c}' (t = {t:+.1f})",
                f"either '{c}' groups with better odds differ to begin with (check a baseline outcome; then fixed effects repair it), or treatment reaches the untreated (then they do not: compare with groups where few are treated)")


def rows_by(ids: list[str]) -> dict[str, list[int]]:
    out: dict[str, list[int]] = defaultdict(list)
    for i, g in enumerate(ids):
        out[g].append(i)
    return out


# ------------------------------------------------------------------ panels: did, ddd, sc

class Panel:
    """Cells unit x period, adoption cohorts, and contrasts of treated and comparison units."""

    def __init__(self, unit: list[str], period: list[str], d: Vec, cluster: Optional[list[str]], marked: Iterable[list[str]] = (), one_start: bool = False):
        keep = [i for i in range(len(unit)) if d[i] is not None and unit[i].lower() not in MISSING and period[i].lower() not in MISSING]
        if not keep:
            raise DataError("no rows with unit, time and treatment all present")
        self.order = time_order({period[i] for i in keep})
        self.label = {i: v for v, i in self.order.items()}
        self.T = len(self.order)
        self.rows: dict[tuple[str, int], list[int]] = defaultdict(list)
        self.on: dict[str, dict[int, float]] = defaultdict(dict)
        self.cluster: dict[str, str] = {}
        self.mixed = 0
        for i in keep:
            u, t = unit[i], self.order[period[i]]
            self.rows[u, t].append(i)
            before = self.on[u].get(t)
            self.mixed += before is not None and before != d[i]
            self.on[u][t] = max(d[i], before if before is not None else d[i])
            self.cluster.setdefault(u, cluster[i] if cluster else u)
        self.first = {u: next((t for t in sorted(s) if s[t] > 0), None) for u, s in self.on.items()}
        if one_start and any(f is not None for f in self.first.values()):  # a unit not observed in the start period still starts then
            s0 = min(f for f in self.first.values() if f is not None)
            self.first = {u: f if f is None else max(s0, min(self.on[u])) for u, f in self.first.items()}
        self.early_exits, self.marker = 0, -1
        begins = {f for u, f in self.first.items() if f is not None and f > min(self.on[u])}
        if len(begins) == 1:
            self._count_early_exits(begins.pop(), unit, keep, marked)
        self.always = [u for u, f in self.first.items() if f is not None and f == min(self.on[u])]
        self.never = [u for u, f in self.first.items() if f is None]
        self.cohorts: dict[int, list[str]] = defaultdict(list)
        for u, f in self.first.items():
            if f is not None and u not in set(self.always):
                self.cohorts[f].append(u)
        self.reversals = [u for u, f in self.first.items() if f is not None and any(v == 0 for t, v in self.on[u].items() if t > f)]
        self.last_start = max(self.cohorts) if self.cohorts else None

    def _count_early_exits(self, start: int, unit: list[str], keep: list[int], marked: Iterable[list[str]]) -> None:
        """A unit that leaves before the start is never coded 1, yet it belongs to the group the policy was aimed at.

        If another column marks that group, use it. Otherwise the status of early leavers is unknown: drop them.
        """
        gone = {u for u in self.on if self.first[u] is None and max(self.on[u]) < start}
        stay = {u for u in self.on if u not in gone}
        if not gone:
            return
        for k, flag in enumerate(marked):
            value: dict[str, str] = {}
            if any(value.setdefault(unit[i], flag[i]) != flag[i] for i in keep) or len(set(value.values())) != 2:
                continue
            on, off = {value[u] for u in stay if self.first[u] is not None}, {value[u] for u in stay if self.first[u] is None}
            if len(on) == 1 and len(off) == 1 and on != off:
                back = [u for u in gone if value[u] in on]
                for u in back:
                    self.first[u] = start
                self.early_exits, self.marker = len(back), k
                return
        if len(stay) >= 0.3 * len(self.on):
            self.early_exits = -len(gone)
            for u in gone:
                del self.on[u], self.first[u]
            self.rows = defaultdict(list, {k: v for k, v in self.rows.items() if k[0] in self.on})

    def cells(self, v: Vec, untreated_only: bool = False) -> dict[str, dict[int, float]]:
        out: dict[str, dict[int, float]] = defaultdict(dict)
        for (u, t), idx in self.rows.items():
            if untreated_only and self.on[u][t] > 0:
                continue
            known = [v[i] for i in idx if v[i] is not None]
            if known:
                out[u][t] = fmean(known)
        return out

    def comparison(self, f: int) -> tuple[list[str], int]:
        """Units that stay untreated, and the first period at which that stops being true."""
        if len(self.never) >= 2 or not self.cohorts:
            return self.never, self.T
        if self.last_start is not None and f < self.last_start:
            return self.never + self.cohorts[self.last_start], self.last_start
        return self.never, self.T

    def contrast(self, x: dict[str, dict[int, float]], stat: Callable[[dict[int, float], int, int], Optional[float]],
                 only: Optional[int] = None) -> Optional[dict[str, float]]:
        """Treated minus comparison mean of a per-unit statistic, by cohort, with clustered inference.

        Series are first expressed relative to the comparison mean of the same period,
        so gaps in the panel do not turn common shocks into differences.
        """
        est, total = 0.0, 0
        psi: dict[str, float] = defaultdict(float)
        few_var, treated_clusters, comp_clusters = 0.0, set(), set()
        parts = []
        for f, units in sorted(self.cohorts.items()):
            if only is not None and f != only:
                continue
            comp, stop = self.comparison(f)
            if len(comp) < 2:
                continue
            base: dict[int, list[float]] = defaultdict(list)
            for u in comp:
                for t, a in x.get(u, {}).items():
                    if t < stop:
                        base[t].append(a)
            mean = {t: fmean(a) for t, a in base.items()}

            def one(u: str) -> Optional[float]:
                return stat({t: a - mean[t] for t, a in x.get(u, {}).items() if t in mean}, f, stop)
            tr = {u: s for u in units if (s := one(u)) is not None}
            co = {u: s for u in comp if (s := one(u)) is not None}
            if tr and len(co) >= 2:
                parts.append((tr, co))
                total += len(tr)
        for tr, co in parts:
            w = len(tr) / total
            mt, mc = fmean(tr.values()), fmean(co.values())
            est += w * (mt - mc)
            by_c: dict[str, list[float]] = defaultdict(list)
            for u, s in tr.items():
                psi[self.cluster[u]] += w * (s - mt) / len(tr)
                treated_clusters.add(self.cluster[u])
            for u, s in co.items():
                psi[self.cluster[u]] -= w * (s - mc) / len(co)
                by_c[self.cluster[u]].append(s)
                comp_clusters.add(self.cluster[u])
            means = [fmean(a) for a in by_c.values()]
            few_var = max(few_var, stdev(means) ** 2 if len(means) > 1 else 0.0)
        if not parts:
            return None
        nt, nc = len(treated_clusters), len(comp_clusters)
        if nc < 2:
            return None
        if nt < 6:  # too few treated clusters to estimate their variance: borrow it from the comparison units
            var, df = few_var * (1 / nt + 1 / max(nc, 1)), max(nc - 1, 1)
        else:
            var, df = sum(a * a for a in psi.values()) * (nt + nc) / max(nt + nc - 1, 1), max(min(nt, nc) - 1, 1)
        se = math.sqrt(var)
        t = 0.0 if abs(est) < 1e-12 else est / se if se > 1e-9 * abs(est) else math.copysign(math.inf, est)
        return {"est": est, "se": se, "t": t, "p": 1.0 if est == 0 else t_p(t, df), "nt": nt, "nc": nc}


def change(s: dict[int, float], f: int, stop: int) -> Optional[float]:
    pre, post = [a for t, a in s.items() if t < f], [a for t, a in s.items() if f <= t < stop]
    return fmean(post) - fmean(pre) if pre and post else None


def late(s: dict[int, float], f: int, stop: int) -> Optional[float]:
    """Last period against the one before treatment: exits accumulate."""
    return s[stop - 1] - s[f - 1] if stop - 1 >= f and stop - 1 in s and f - 1 in s else None


def jump(s: dict[int, float], f: int, stop: int) -> Optional[float]:
    pre, post = [s[t] for t in (f - 2, f - 1) if t in s], [s[t] for t in (f, f + 1) if t in s and t < stop]
    return fmean(post) - fmean(pre) if pre and post else None


def slope(s: dict[int, float], f: int, stop: int) -> Optional[float]:
    pts = [(t, a) for t, a in s.items() if t < f]
    if len(pts) < 3:
        return None
    mt, ma = fmean(t for t, _ in pts), fmean(a for _, a in pts)
    return sum((t - mt) * (a - ma) for t, a in pts) / sum((t - mt) ** 2 for t, _ in pts)


def dip(k: int) -> Callable[[dict[int, float], int, int], Optional[float]]:
    def stat(s: dict[int, float], f: int, stop: int) -> Optional[float]:
        near, far = [s[t] for t in range(f - k, f) if t in s], [a for t, a in s.items() if t < f - k]
        return fmean(near) - fmean(far) if near and len(far) >= 2 else None
    return stat


def build_treatment(tab: Table, a: argparse.Namespace, unit: list[str], rep: Report) -> Vec:
    """Treatment by unit and period, from a time-varying column, or an ever-treated flag plus a start, or an adoption date."""
    period = tab.raw[a.time]
    order = time_order({p for p in period if p.lower() not in MISSING})

    def rank(value: str) -> Optional[int]:
        if value in order:
            return order[value]
        try:
            v = period_key(value)
            later = [i for p, i in order.items() if period_key(p) >= v]
        except ValueError:
            later = [i for p, i in order.items() if p >= value]
        return min(later) if later else len(order)
    if a.adopted:
        starts = tab.raw[a.adopted]
        zero = MISSING | {"0", "0.0", "never", "inf"}
        return [None if p.lower() in MISSING else 0.0 if s.lower() in zero else float(order[p] >= rank(s))
                for p, s in zip(period, starts)]
    if a.treated:
        want = {x.strip() for x in a.treated.split(",")}
        if a.start is None or want - set(unit):
            raise DataError("--treated needs --start, and names found in the --unit column")
        s = rank(a.start)
        return [None if p.lower() in MISSING else float(u in want and order[p] >= s) for u, p in zip(unit, period)]
    if not a.treat:
        raise DataError("give --treat, or --treated UNIT --start PERIOD, or --adopted (a column with each unit's start period)")
    d = tab.binary(a.treat)
    seen: dict[str, set[float]] = defaultdict(set)
    for u, v in zip(unit, d):
        if v is not None:
            seen[u].add(v)
    fixed = all(len(s) == 1 for s in seen.values())
    if fixed:
        if a.start is None:
            raise DataError(f"'{a.treat}' never changes within a unit, so it marks who is treated, not when: add --start PERIOD "
                            "(or --adopted COLUMN if start dates differ)")
        s = rank(a.start)
        return [None if v is None or p.lower() in MISSING else v * (order[p] >= s) for v, p in zip(d, period)]
    return d


def by_quarter(tab: Table, a: argparse.Namespace, rep: Report) -> None:
    """Daily dates give periods too thin to compare: group them by quarter."""
    days = tab.dates(a.time)
    if not days or not all(k is None or len(k) == 3 for k in days) or len(set(days)) < 60:
        return
    def quarter(k: tuple[float, ...]) -> str:
        return f"{int(k[0])}Q{(int(k[1]) - 1) // 3 + 1}"
    tab.raw["(quarter)"] = ["" if k is None else quarter(k) for k in days]
    rep.add("ok", f"'{a.time}' holds days: periods are calendar quarters")
    a.time = "(quarter)"
    if a.start and len(period_key(a.start)) > 1:
        k = period_key(a.start)
        a.start = a.start if "q" in a.start.lower() else quarter((*k, 1))


def panel_audit(tab: Table, a: argparse.Namespace, rep: Report, others: list[str], controls: list[str]) -> None:
    by_quarter(tab, a, rep)
    unit, period = tab.raw[a.unit], tab.raw[a.time]
    if tab.n > 20 and len(set(unit)) > 0.95 * tab.n:
        raise DataError(f"every '{a.unit}' appears only once: these are repeated cross-sections. Give as --unit the level at which treatment was assigned (province, school)")
    if tab.n > 200 and len(set(period)) >= 5 and tab.n / len(set(unit)) < 2.5:
        raise DataError(f"'{a.unit}' is seen only {tab.n / len(set(unit)):.1f} times on average over {len(set(period))} periods: these are repeated cross-sections (sales, patients, respondents). "
                        "Give as --unit the place or group at which treatment was assigned; the audit then checks whether the mix of what is observed there changes")
    if a.start and a.treat and not a.adopted:  # an ever-treated flag that differs between rows of one unit, as for homes near and far in one tract
        flag = [f for f in tab.raw[a.treat]]
        split_ = {u for u, idx in rows_by([f"{u}\t{p}" for u, p in zip(unit, period)]).items() if len({flag[i] for i in idx}) > 1}
        if len(split_) > 0.02 * len(set(zip(unit, period))) and len(set(flag) - MISSING) == 2:
            tab.raw["(unit x group)"] = unit = [f"{u} | {a.treat}={f}" for u, f in zip(unit, flag)]
            rep.add("ok", f"'{a.treat}' differs between rows of the same '{a.unit}': the units compared are '{a.unit}' by '{a.treat}' cells")
            a.cluster = a.cluster or a.unit
            a.unit = "(unit x group)"
    d = build_treatment(tab, a, unit, rep)
    stated = bool(a.start and not a.adopted and (a.treated or max(Counter(u for u, _ in set(zip(unit, tab.raw[a.treat]))).values()) == 1))  # the start is ours, not the column's
    auto = assignment_level(tab, a, unit, period, d, others + controls)
    level = a.cluster or auto
    marks = [c for c in others if len(set(tab.raw[c])) == 2]
    pan = Panel(unit, period, d, tab.raw[level] if level else None, [tab.raw[c] for c in marks], stated)
    if pan.early_exits > 0:
        rep.add("LIMIT", f"{pan.early_exits} unit(s) with '{marks[pan.marker]}' set leave the file before treatment starts, so '{a.treat}' is 0 in all their rows",
                "they belong to the treated group: a regression on the time-varying column counts them as comparison units")
    elif pan.early_exits < 0:
        rep.add("LIMIT", f"{-pan.early_exits} unit(s) leave the file before treatment starts, and the file does not say whether they would have been treated",
                "left out of the checks below: find out which group they belong to")
    if not pan.cohorts:
        rep.add("FATAL", "no unit goes from untreated to treated inside the data window", "there is no before-after change to use")
        return
    dates = sorted(pan.cohorts)
    tc = {pan.cluster[u] for us in pan.cohorts.values() for u in us}
    cc = {pan.cluster[u] for u in pan.never} - tc
    desc = ", ".join(f"{pan.label[f]} ({len(pan.cohorts[f])})" for f in dates[:12])
    rep.add("ok", f"start periods (units): {desc}; never treated {len(pan.never)}, treated throughout {len(pan.always)}; "
                  f"{pan.T} periods {pan.label[0]} to {pan.label[pan.T - 1]}; pre-periods {min(dates)} to {max(dates)}")
    if auto and auto != a.cluster:
        rep.add("LIMIT", f"treatment only varies by '{auto}', not by '{a.unit}': {len(tc)} treated and {len(cc)} never-treated '{auto}' groups are the real sample size",
                f"cluster at '{auto}'" + ("; with this few treated groups use randomization inference or a wild bootstrap" if len(tc) < 10 else ""))
    elif len(tc) < 10 and a.design != "sc":
        rep.add("LIMIT", f"only {len(tc)} treated {level or a.unit} group(s)", "usual clustered errors are too small; use randomization inference")
    if a.start is not None and a.treat and not stated and len({v for v in d if v is not None}) > 1:
        claimed = a.start
        off = [(pan.label[f], len(us)) for f, us in pan.cohorts.items() if pan.label[f] != claimed]
        if off and claimed in pan.order:
            rep.add("FATAL", f"the stated start is {claimed}, but the treatment column starts elsewhere: " +
                    ", ".join(f"{k} unit(s) in {p}" for p, k in off[:8]), "ask which is right; earlier starts contaminate the pre-period")
    if len(dates) > 1:
        neg = negative_weights(pan)
        rep.add("LIMIT", f"adoption is staggered over {len(dates)} dates" +
                (f"; a single treated x post coefficient with two-way fixed effects would give {neg:.0%} of treated observations a negative weight" if neg > 0.01 else ""),
                "do not use one treated x post dummy with two-way fixed effects; use a cohort-based estimator with never- or not-yet-treated comparisons")
    if len(pan.never) < 2:
        rep.add("LIMIT" if len(dates) > 1 else "FATAL", "no never-treated comparison group",
                f"effects are identified only before {pan.label[dates[-1]]}, the last start" if len(dates) > 1 else "everyone is treated at the same time: this is not a difference-in-differences")
    if pan.always:
        rep.add("LIMIT", f"{len(pan.always)} unit(s) are treated from their first observation", "drop them: they have no pre-period and must not serve as comparisons")
    if pan.reversals:
        share = len(pan.reversals) / max(1, sum(map(len, pan.cohorts.values())) + len(pan.always))
        rep.add("LIMIT", f"{len(pan.reversals)} treated unit(s) ({share:.0%}) switch back to untreated", "treatment is not absorbing: define the effect of switching on, or use an estimator that allows exits")
    if pan.mixed:
        rep.add("LIMIT", f"{pan.mixed} row(s) disagree about treatment within the same {a.unit} and period", "treatment is not assigned at this level, or it is miscoded")
    dates_elsewhere(tab, a, pan, rep, others + controls)

    y_all = tab.num(a.outcome) if a.outcome else None
    if a.outcome and y_all is None:
        raise DataError(f"outcome '{a.outcome}' must be numeric")
    gone = tab.missing(a.outcome) if a.outcome else [False] * tab.n
    y = [None if (pan_on := d[i]) is None or pan_on > 0 else y_all[i] for i in range(tab.n)] if y_all else None  # treated outcomes are discarded here
    if a.group:
        g = tab.binary(a.group)
        gc = pan.cells(g)
        report_moves(rep, pan, [("share of the eligible group", a.group, gc)], set(), a.group)
        still = pan.cells([v if e == 0 else None for v, e in zip(y_all, g)]) if y_all else {}  # the ineligible are never treated
        r = pan.contrast(still, change) if still else None
        if r and r["p"] < 0.01 and not uneven(tab, pan, rep, a, still, [v if e == 0 else None for v, e in zip(y_all, g)], others + controls, r["est"]):
            rep.add("LIMIT", f"the ineligible group's outcome also moves in treated units after treatment ({r['est']:+.3g}, {pval(r['p'])})",
                    "a shock common to the place is what the third difference removes; a spillover from the eligible group is not. Argue which one it is")
        seen_y = y or [0.0] * tab.n  # without an outcome, only check that both groups exist in each cell
        hi, lo = pan.cells([v if e == 1 else None for v, e in zip(seen_y, g)], True), pan.cells([v if e == 0 else None for v, e in zip(seen_y, g)], True)
        ycell = {u: {t: hi[u][t] - lo[u][t] for t in hi[u] if t in lo.get(u, {})} for u in hi}
        if not any(ycell.values()):
            rep.add("FATAL", f"'{a.group}' does not split cells into two groups observed at the same place and time", "a triple difference needs both groups in every unit")
        ycell = ycell if y else {}
    else:
        ycell = pan.cells(y, True) if y else {}

    # Who is observed: rows disappearing, or outcomes going missing, because of treatment.
    seen = {u: {t: 0.0 for t in range(pan.T)} for u in pan.on}
    many = tab.n / max(1, len(pan.rows)) > 1.5
    for (u, t), idx in pan.rows.items():
        k = sum(not gone[i] for i in idx)
        seen[u][t] = math.log(k) if many and k else (k / len(idx) if not many else 0.0)
    for u, s in seen.items():  # joining the file late, before treatment starts, is not a response to treatment
        enter = min(pan.on[u])
        if enter <= min(pan.cohorts):
            seen[u] = {t: v for t, v in s.items() if t >= enter}
    if any(len(set(s.values())) > 1 for s in seen.values()):
        r = max((q for q in (pan.contrast(seen, change), pan.contrast(seen, late)) if q), key=lambda q: abs(q["t"]), default=None)
        if r and r["p"] < 0.005 and abs(r["est"]) > 0.02:
            what = "log number of observations per cell" if many else "share of units with an observed outcome"
            rep.add("FATAL" if abs(r["est"]) > 0.05 else "LIMIT", f"{what} changes by {r['est']:+.2f} in treated units after treatment, relative to the comparison ({pval(r['p'])})",
                    "treatment changes who is observed: estimate that first, then bound the effect or keep a sample fixed before treatment")
        elif r:
            rep.add("ok", f"no sign that treatment changes who is observed ({r['est']:+.3f}, {pval(r['p'])})")

    wide = tab.features(others + controls)
    if not a.treat:  # treatment was given by name or date, so a column that repeats it is the treatment itself
        copies = {col for col, _, v in wide if all(p is None or q is None or p == q for p, q in zip(v, d))}
        if copies:
            rep.add("ok", f"'{', '.join(sorted(copies))}' marks the same treatment")
        wide = [w for w in wide if w[0] not in copies]
    feats = [(lab, col, pan.cells(v)) for col, lab, v in wide]
    feats += from_coordinates(tab, pan)
    skip = same_treatment(rep, pan, feats)
    feats = [f for f in feats if f[1] not in skip]
    identity(rep, pan, tab, a, others + controls)
    report_moves(rep, pan, feats, set(controls), None)
    if y:
        filled_in(rep, pan, pan.cells(y, True), a.outcome)
        capped(rep, a.outcome, y)
    if ycell and a.design == "sc":
        synthetic(rep, pan, ycell, feats)
    elif ycell:
        pretrend(rep, pan, ycell, a, feats)
        if not a.group:
            level_or_log(rep, pan, ycell)
        trend_drivers(rep, pan, ycell, feats, set(controls))


def filled_in(rep: Report, pan: Panel, y: dict[str, dict[int, float]], name: str) -> None:
    """Outcome values that were copied, interpolated or measured in another unit rather than observed."""
    values = [v for s in y.values() for v in s.values()]
    if len(set(values)) < 0.3 * len(values) or len(values) < 60:
        return
    step = step_of(values)
    positive = min(values) > 0
    same: dict[tuple[bool, bool], list[bool]] = defaultdict(list)
    line: dict[tuple[bool, bool], list[bool]] = defaultdict(list)
    bends = []
    split = min(pan.cohorts)
    ends = {min(values), max(values)}  # a floor or a ceiling repeats without being filled in
    for u, s in y.items():
        for t, v in s.items():
            if v in ends:
                continue
            key = (pan.first[u] is not None, t >= split)
            if t - 1 in s:
                same[key].append(s[t - 1] == v)
                if t + 1 in s and s[t + 1] != v:
                    bend = s[t + 1] - 2 * v + s[t - 1]
                    bends.append(bend)
                    # on a line, or growing at one constant rate, up to rounding
                    line[key].append(abs(bend) <= 2.1 * step or positive and abs(s[t + 1] - v * v / s[t - 1]) <= 2.1 * step * max(1.0, v / s[t - 1], (v / s[t - 1]) ** 2))
    usual = spread(v - s[t - 1] for s in y.values() for t, v in s.items() if t - 1 in s)
    for kind, cells, sure in (("repeat the value of the period before", same, usual > 50 * step), ("lie exactly on a straight line, or a constant growth path, through their neighbours", line, spread(bends) > 100 * step if bends else False)):
        flat = [x for v in cells.values() for x in v]
        if not sure or not flat or fmean(flat) < 0.03:
            continue
        share = {k: fmean(v) for k, v in cells.items() if len(v) >= 10}
        parts = ", ".join(f"{'later-treated' if k[0] else 'never-treated'} {'from ' if k[1] else 'before '}{pan.label[split]} {v:.0%}" for k, v in sorted(share.items()))
        rep.add("DECIDE" if max(share.values()) - min(share.values()) > 0.1 or fmean(flat) > 0.2 else "LIMIT",
                f"{fmean(flat):.0%} of untreated '{name}' values {kind}: filled in, not observed ({parts})",
                "filled values hide changes and pre-trends and smooth the comparison group: go back to the observed values, use only periods with real data, or drop units that were filled")
    if min(values) <= 0:
        return
    moves: dict[int, list[tuple[str, float]]] = defaultdict(list)
    for u, s in y.items():
        for t, v in s.items():
            if t - 1 in s:
                moves[t].append((u, math.log(v / s[t - 1])))
    usual = median([abs(m) for v in moves.values() for _, m in v])
    broken = []
    for t, v in moves.items():
        mid = median([m for _, m in v])
        for u, m in v:
            before, after = [math.log(x) for q, x in y[u].items() if q < t], [math.log(x) for q, x in y[u].items() if q >= t]
            if abs(m - mid) > max(1.5, 10 * usual) and abs(fmean(after) - fmean(before)) > 1.2 and max(spread(before) if len(before) > 1 else 0, spread(after) if len(after) > 1 else 0) < 0.5 * abs(m):
                broken.append((u, t, math.exp(m - mid)))
    if broken and len(broken) <= 0.5 * len(y):
        u, t, _ = broken[0]
        f = median([b[2] for b in broken])
        ten = abs(math.log10(f) - round(math.log10(f))) < 0.15
        rep.add("FATAL" if ten else "DECIDE", f"'{name}' is {f:.3g} times its earlier level from one period to the next, and stays there, in {len(broken)} unit(s) while untreated (such as {u} in {pan.label[t]})",
                "most likely another unit of measurement or another source: put every unit on one scale first" if ten else "another definition, source or border: find out before using these units")


def uneven(tab: Table, pan: Panel, rep: Report, a: argparse.Namespace, still: dict, v: Vec, cols: list[str], total: float) -> bool:
    """Is the movement of the ineligible group common to all its members, as a shock to the place would be, or confined to some?"""
    for c in cols:
        levels = sorted(set(tab.raw[c]))
        if not tab.groups(c) or not 2 <= len(levels) <= 8:
            continue
        by = {}
        for lev in levels:
            q = pan.contrast(pan.cells([x if g == lev else None for x, g in zip(v, tab.raw[c])]), change)
            if q:
                by[lev] = q
        if len(by) < 2:
            continue
        top = max(by, key=lambda k: abs(by[k]["est"]))
        big = abs(by[top]["est"])
        moved = [k for k, q in by.items() if q["p"] * len(by) < 0.001 and q["est"] * by[top]["est"] > 0 and abs(q["est"]) > 0.35 * big]
        calm = [k for k, q in by.items() if abs(q["est"]) < 0.25 * big]
        if moved and calm:
            rep.add("FATAL", f"the ineligible group itself moves in treated places after treatment ({total:+.3g}), and only where {c} = {' or '.join(moved)} (" +
                    ", ".join(f"{k} {q['est']:+.3g}" for k, q in by.items()) + ")",
                    "a shock to the place would hit all of them. The third difference then measures what happened to that part of the comparison group (it may have been displaced), not an effect on the eligible: "
                    "show the difference-in-differences for each group separately, and compare with the parts that did not move")
            return True
    return False


def negative_weights(pan: Panel) -> float:
    """Share of treated cells that two-way fixed effects weight negatively. Uses the treatment pattern only."""
    cells = [(u, t, float(v > 0)) for u, s in pan.on.items() for t, v in s.items()]
    part = Partial(len(cells), [], [[u for u, _, _ in cells], [str(t) for _, t, _ in cells]], None)
    left = part.clean([v for _, _, v in cells])
    treated = [w for w, (_, _, v) in zip(left, cells) if v]
    return fmean(w < -1e-9 for w in treated) if treated else 0.0


def assignment_level(tab: Table, a: argparse.Namespace, unit: list[str], period: list[str], d: Vec, cols: list[str]) -> Optional[str]:
    """The coarsest column that contains whole units and still determines treatment in every period."""
    best, size = None, len(set(unit))
    for c in cols:
        ids = tab.raw[c]
        groups = set(ids)
        if not 3 < len(groups) < size or not tab.groups(c):
            continue
        home: dict[str, str] = {}
        if any(home.setdefault(u, g) != g for u, g in zip(unit, ids)):
            continue
        value: dict[tuple[str, str], float] = {}
        if all(v is None or value.setdefault((g, p), v) == v for g, p, v in zip(ids, period, d)):
            starts = Counter(min((p for (h, p), v in value.items() if h == g and v), default="") for g in groups)
            if len(groups) > len(starts):  # one group per start date is the start date itself, not a level of assignment
                best, size = c, len(groups)
    return best


def dated_after(a: argparse.Namespace, rep: Report, controls: list[str]) -> None:
    """Column names often say when something was measured: a control dated after treatment is a bad control."""
    given = YEAR.findall(" ".join(x for x in (a.treat, a.start) if x))
    for c in controls:
        years = YEAR.findall(c)
        if LATER.search(c) or (given and years and max(years) > min(given)):
            rep.add("FATAL", f"control '{c}' is, by its name, measured after treatment" + (f" ({min(given)})" if given else ""), "drop it, or use its value from before treatment")
        elif given and years and max(years) == min(given):
            rep.add("DECIDE", f"control '{c}' is dated in the treatment year", "if it was measured after treatment started, drop it or use the year before")


def dates_elsewhere(tab: Table, a: argparse.Namespace, pan: Panel, rep: Report, cols: list[str]) -> None:
    """A second date column (announcement, enforcement) that disagrees with the treatment column."""
    try:
        when = {float(p): i for p, i in pan.order.items()}
    except ValueError:
        return
    span = (min(when), max(when))
    for c in cols:
        v = tab.num(c)
        if v is None or c == a.adopted:
            continue
        val: dict[str, set[float]] = defaultdict(set)
        for (u, _), idx in pan.rows.items():
            val[u].update(v[i] for i in idx if v[i] not in (None, 0.0))
        treated = [u for us in pan.cohorts.values() for u in us]
        coded = [u for u in pan.never if len(val[u]) == 1 and span[0] <= next(iter(val[u])) <= span[1]]
        got = [(u, next(iter(val[u]))) for u in treated if len(val[u]) == 1]
        if len(got) < 0.8 * len(treated) or not all(span[0] <= x <= span[1] for _, x in got) or span[0] < 13:
            continue
        if coded and len(coded) < 0.5 * len(pan.never):
            rep.add("DECIDE", f"{len(coded)} unit(s) coded as never treated have a date in '{c}'", "if that is a start date they are treated, and spoil the comparison group")
        diff = [when.get(x, min((i for p, i in when.items() if p >= x), default=0)) - pan.first[u] for u, x in got]
        off = [k for k in diff if k]
        if off:
            early = sum(k < 0 for k in off)
            rep.add("DECIDE", f"'{c}' holds a date that differs from the first treated period for {len(off)} of {len(got)} treated units (median gap {median(off):+g} periods)",
                    "if it is an announcement or pilot, count event time from it" if early * 2 >= len(off) else "if it is the real start, treatment is coded too early")


def from_coordinates(tab: Table, pan: Panel) -> list[tuple[str, str, dict]]:
    """Distance from each never-treated unit to the nearest treated one, when the file holds latitude and longitude."""
    def find(pattern: str) -> Optional[str]:
        return next((c for c in tab.names if re.search(pattern, c, re.I) and tab.num(c)), None)
    lat, lon = find(r"^(lat|latitude|纬度)$|_lat$"), find(r"^(lon|lng|long|longitude|经度)$|_(lon|lng)$")
    if not lat or not lon:
        return []
    at = {}
    for (u, _), idx in pan.rows.items():
        if u not in at and tab.num(lat)[idx[0]] is not None and tab.num(lon)[idx[0]] is not None:
            at[u] = (math.radians(tab.num(lat)[idx[0]]), math.radians(tab.num(lon)[idx[0]]))
    treated = [at[u] for us in (*pan.cohorts.values(), pan.always) for u in us if u in at]

    def km(p: tuple[float, float], q: tuple[float, float]) -> float:
        a = math.sin((p[0] - q[0]) / 2) ** 2 + math.cos(p[0]) * math.cos(q[0]) * math.sin((p[1] - q[1]) / 2) ** 2
        return 12742 * math.asin(math.sqrt(min(1.0, a)))
    if not treated:
        return []
    far = {u: min(km(at[u], q) for q in treated) for u in pan.never if u in at}
    return [("distance to the nearest treated unit (km, from the coordinates)", "distance", {u: {t: d for t in pan.on[u]} for u, d in far.items()})]


def same_treatment(rep: Report, pan: Panel, feats: list[tuple[str, str, dict]]) -> set[str]:
    """A column that is zero in treated units until treatment starts is the treatment, measured another way. Do comparison units have it too?"""
    treated = [u for us in pan.cohorts.values() for u in us]
    out = set()
    for lab, col, x in feats:
        if lab != col or not all(u in x for u in treated):
            continue
        before = [v for u in treated for t, v in x[u].items() if t < pan.first[u]]
        after = [fmean(w) for u in treated if (w := [v for t, v in x[u].items() if t >= pan.first[u]])]
        if not before or any(before) or sum(v > 0 for v in after) < 0.9 * len(after):
            continue
        have = {u: min(t for t, v in x[u].items() if v > 0) for u in pan.never if any(v > 0 for v in x.get(u, {}).values())}
        if not have:
            out.add(col)
            rep.add("DECIDE", f"'{col}' is zero before treatment, positive after it, and always zero in comparison units",
                    "either it measures treatment itself (a dose: harmless, but never a control), or it is another policy that came with treatment, and then the effect is of both together")
        elif len(have) < 0.6 * len(pan.never):
            out.add(col)
            rep.add("FATAL", f"'{col}' starts together with treatment, and {len(have)} of {len(pan.never)} comparison units have it as well: " +
                    ", ".join(f"{u} from {pan.label[t]}" for u, t in sorted(have.items(), key=lambda z: z[1])[:8]),
                    "they received the same or a similar treatment: drop them from the comparison group or donor pool, then rerun")
    return out


def identity(rep: Report, pan: Panel, tab: Table, a: argparse.Namespace, cols: list[str]) -> None:
    """Signs that rows were put together wrongly: repeated keys, and fixed traits that change in a few units."""
    per = [len(i) for i in pan.rows.values()]
    twice = sum(k > 1 for k in per)
    if 0 < twice < 0.2 * len(per):
        rep.add("LIMIT", f"{twice} unit-period pair(s) appear more than once", "a merge duplicated rows, or the identifier is not unique: fix it before estimating")
    if fmean(per) > 1.2 or pan.T < 3:
        return
    treated = [u for us in pan.cohorts.values() for u in us]
    swapped: list[tuple[bool, str, str]] = []
    for c in cols:
        path: dict[str, dict[int, str]] = defaultdict(dict)
        for (u, t), idx in pan.rows.items():
            if tab.raw[c][idx[0]].lower() not in MISSING:
                path[u][t] = tab.raw[c][idx[0]]
        odd = {u for u, v in path.items() if len(set(v.values())) > 1}
        kinds = len({x for v in path.values() for x in v.values()})
        few = [u for u in odd if len(set(path[u].values())) <= 3]
        if not odd or len(odd) > 0.5 * len(path) or len(few) < 0.9 * len(odd) or (kinds <= 2 and not FIXED.search(c)):
            continue
        tr, co = (fmean(u in odd for u in g) if g else 0.0 for g in (treated, pan.never))
        # Does the change happen when treatment starts?
        at_start = sum(1 for u in treated if u in odd and (f := pan.first[u]) in path[u] and (b4 := [t for t in path[u] if t < f]) and path[u][max(b4)] != path[u][f])
        text = f"'{c}' is fixed in {len(path) - len(odd)} units but changes in {len(odd)}: {tr:.0%} of treated and {co:.0%} of comparison units"
        if len(treated) >= 5 and tr > 0.05 and tr > 2 * co and at_start > 0.5 * tr * len(treated):
            swapped.append((bool(FIXED.search(c)), c, text + f", mostly ({at_start}) in the very period treatment starts"))
        elif len(odd) < 0.1 * len(path) or FIXED.search(c):
            rep.add("LIMIT", text, "either these units really changed (moved, merged), or an identifier was reused or merged wrongly: check them, and assign group membership from before treatment")
    if swapped:
        swapped.sort(key=lambda z: not z[0])
        sure, _, text = swapped[0]
        rep.add("FATAL" if sure else "DECIDE", text + (f"; so do {', '.join(z[1] for z in swapped[1:])}" if len(swapped) > 1 else ""),
                "the same identifier stands for a different entity before and after (relinked, merged or relocated), so unit fixed effects do not hold the unit constant: "
                "keep units whose fixed traits stay the same, and look at the changers separately" if sure else
                "either treatment changed it (then it is an outcome), or the identifier now stands for a different entity: compare units where it stays the same")


def report_moves(rep: Report, pan: Panel, feats: list[tuple[str, str, dict]], controls: set[str], only: Optional[str]) -> None:
    """Difference-in-differences on every other column: what else moves when treatment starts?"""
    found, tested = [], 0
    for lab, col, x in feats:
        flat = [v for s in x.values() for v in s.values()]
        sd = spread(flat)
        if not sd or not any(len(set(s.values())) > 1 for s in x.values()):
            continue
        tested += 1
        r, j = pan.contrast(x, change), pan.contrast(x, jump)
        if r:
            found.append((lab, col, r, j, sd, set(flat) <= {0.0, 1.0}))
    done = set()
    for lab, col, r, j, sd, binary in sorted(found, key=lambda z: z[2]["p"]):
        if r["p"] * max(1, tested) > ALPHA or abs(r["est"]) < 0.1 * sd or col in done:
            continue
        done.add(col)
        sharp = j is not None and j["p"] < 0.05 and j["est"] * r["est"] > 0 and abs(j["est"]) > 0.4 * abs(r["est"])
        size = f"{lab} changes by {r['est']:+.3g} ({r['est'] / sd:+.2f} sd, {pval(r['p'])}) in treated units after treatment, relative to the comparison"
        if only:
            rep.add("FATAL", size, "treatment changes who counts as eligible: define the group by a characteristic fixed before treatment")
        elif col in controls:
            rep.add("FATAL", size + ", and it is on the control list", "treatment (or something arriving with it) moves this control: drop it, or freeze it at its pre-treatment value")
        elif binary and abs(r["est"]) > 0.15:
            rep.add("DECIDE", size + ("; it switches on with treatment" if sharp else ""),
                    "if it is another policy or event, the effect is of both together: separate them or change the comparison. If it is a result of treatment, never control for it")
        else:
            rep.add("DECIDE", size, "if treatment causes it, it is a mechanism: keep it out of the regression. If it has its own cause, it is a rival explanation; if it describes who is in the sample, the sample changed")
    if tested and not done and not only:
        rep.add("ok", f"none of {tested} other time-varying column(s) moves with treatment")


def pretrend_by_group(rep: Report, pan: Panel, y: dict, feats: list, sd: float, horizon: int) -> None:
    """Trends of opposite sign in two kinds of unit cancel in the average."""
    found, tested = [], 0
    for lab, col, x in feats:
        kind = {}
        for u, cells in x.items():
            got = set(cells.values())
            if len(got) == 1:
                kind[u] = got.pop()
        if len(kind) < 0.9 * len(x) or len(set(kind.values())) < 2:
            continue
        cut = 0.5 if set(kind.values()) <= {0.0, 1.0} else median(kind.values())
        for name, inside in ((lab if cut == 0.5 else f"{lab} > {cut:.3g}", {u for u, v in kind.items() if v > cut}),
                             (("not " + lab) if cut == 0.5 else f"{lab} <= {cut:.3g}", {u for u, v in kind.items() if v <= cut})):
            if sum(pan.first[u] is not None for u in inside) < 8 or sum(pan.first[u] is None for u in inside) < 8:
                continue
            tested += 1
            q = pan.contrast({u: v for u, v in y.items() if u in inside}, slope)
            if q and abs(q["est"]) * horizon > 0.1 * sd:
                found.append((q["p"], name, q["est"], col))
    sure = [f for f in sorted(found) if f[0] * tested < 0.005]
    if sure:
        rep.add("FATAL", "treated units were already on another path before treatment within some groups, which the average hides: " +
                "; ".join(f"{name} {est:+.3g} per period ({pval(p)})" for p, name, est, _ in sure[:3]),
                "flat average leads do not support parallel trends here. Compare within these groups, and only where the paths agree; an average over them mixes biases of opposite sign")


def pretrend(rep: Report, pan: Panel, y: dict, a: argparse.Namespace, feats: list) -> None:
    flat = [v for s in y.values() for v in s.values()]
    sd = spread(flat)
    r = pan.contrast(y, slope)
    if r and r["p"] < 0.05 and not a.group and min(flat) > 0:
        logs = {u: {t: math.log(v) for t, v in s.items()} for u, s in y.items()}
        g = pan.contrast(logs, slope)
        if g and g["p"] > 0.1 and abs(g["est"]) < 0.3 * abs(r["est"]) / fmean(flat):
            rep.add("LIMIT", f"before treatment the groups drift apart in levels ({r['est']:+.3g} per period, {pval(r['p'])}) but not in logs ({100 * g['est']:+.2g} log points, {pval(g['p'])})",
                    "they grow at the same rate from different levels: estimate in logs (a proportional effect). In levels the design would be wrong. The checks below are in logs")
            y, r = logs, g
            flat = [v for s in y.values() for v in s.values()]
            sd = spread(flat)
    best = min((q for k in (1, 2) if (q := pan.contrast(y, dip(k)))), key=lambda q: q["p"], default=None)
    # A single odd period right before treatment also tilts the fitted trend: look again without it.
    earlier = pan.contrast(y, lambda s, f, stop: slope(s, f - 1, stop))
    sudden = bool(best and best["p"] < 0.01 and earlier and earlier["p"] > 0.1 and abs(earlier["est"]) < 0.4 * abs(r["est"]))
    if not sd:
        return
    if r is None:
        rep.add("LIMIT", "fewer than 3 usable pre-periods: a pre-trend cannot be checked", "parallel trends rests on argument alone; look for earlier data")
        return
    horizon = pan.T - min(pan.cohorts)
    drift = r["est"] * horizon
    text = f"pre-treatment trend of treated minus comparison: {r['est']:+.3g} per period ({pval(r['p'])}); carried forward {horizon} periods that is {drift / sd:+.2f} sd of the outcome"
    if sudden:
        rep.add("ok", f"no trend difference up to the period before last ({earlier['est']:+.3g} per period, {pval(earlier['p'])})")
    elif r["p"] < 0.05 and abs(drift) > 0.05 * sd:
        rep.add("FATAL" if r["p"] < 0.01 else "LIMIT", text, "parallel trends fails before treatment: find a comparison with the same path, or show results under bounded violations (Rambachan and Roth 2023). Unit trends or synthetic DiD on a few pre-periods do not repair it")
    else:
        rep.add("ok", text + f"; this check would miss a trend smaller than about {2.8 * r['se']:.2g} per period")
    if len(pan.cohorts) > 1 and not r["p"] < 0.01:  # opposite trends of two cohorts cancel in the average
        for f in sorted(pan.cohorts):
            q = pan.contrast(y, slope, only=f) if len(pan.cohorts[f]) >= 5 else None
            if q and q["p"] * len(pan.cohorts) < 0.005 and abs(q["est"]) * horizon > 0.1 * sd:
                rep.add("FATAL", f"units starting in {pan.label[f]} already followed another trend before treatment ({q['est']:+.3g} per period, {pval(q['p'])}), which the average over cohorts hides",
                        "report cohorts separately; leave this one out of the average or bound it")
    if not a.group and not r["p"] < 0.01:
        pretrend_by_group(rep, pan, y, feats, sd, horizon)
    if best and best["p"] < 0.01 and (sudden or not (r["p"] < 0.01 and best["est"] * r["est"] > 0)):
        rep.add("FATAL" if best["p"] < 0.002 else "LIMIT", f"treated units depart from their own earlier path just before treatment ({best['est']:+.3g}, {best['est'] / sd:+.2f} sd, {pval(best['p'])})",
                "anticipation, or units enter treatment after an unusual period (Ashenfelter dip): move the reference period back, and ask what triggered treatment")


def level_or_log(rep: Report, pan: Panel, y: dict) -> None:
    """Parallel paths in levels and in logs exclude each other when baselines differ and the outcome grows."""
    f0 = min(pan.cohorts)
    if any(v <= 0 for s in y.values() for v in s.values()) or not pan.never:
        return
    def level(units: Iterable[str], early: bool) -> Optional[float]:
        got = [v for u in units for t, v in y.get(u, {}).items() if (t < f0) == early]
        return fmean(got) if got else None
    a, b, c = level([u for us in pan.cohorts.values() for u in us], True), level(pan.never, True), level(pan.never, False)
    if a and b and c and max(a / b, b / a) > 1.8 and abs(math.log(c / b)) > 0.1:
        rep.add("LIMIT", f"treated units start at {a / b:.1f} times the comparison level, and the comparison changes by {c / b - 1:+.0%}",
                "parallel trends cannot hold both in levels and in logs: argue for one scale before estimating, and show the other")


def trend_drivers(rep: Report, pan: Panel, y: dict, feats: list, controls: set[str]) -> None:
    """Untreated units: does the outcome path depend on a baseline trait that treated units have more of?"""
    f0 = min(pan.cohorts)
    comp = [u for u in pan.never if len(y.get(u, {})) >= 3]
    treated = [u for us in pan.cohorts.values() for u in us]
    if len(comp) < 10:
        return
    mean = {t: fmean(v) for t in range(pan.T) if (v := [y[u][t] for u in comp if t in y[u]])}
    move = {u: c for u in comp if (c := change({t: v - mean[t] for t, v in y[u].items()}, f0, pan.T)) is not None}
    odd_ones_out(rep, pan, move, f0)
    tested, hits = 0, []
    for lab, col, x in feats:
        base = {u: fmean(b) for u, s in x.items() if (b := [v for t, v in s.items() if t < f0])}
        if CLOSENESS.search(col):
            base = {u: fmean(s.values()) for u, s in x.items() if s}
        both = [u for u in move if u in base]
        sd = spread(base.values())
        if len(both) < 10 or not spread(base[u] for u in both):
            continue
        tested += 1
        p = Partial(len(both), [], [], [pan.cluster[u] for u in both])
        m_, b_ = [move[u] for u in both], [base[u] for u in both]
        _, t, corr = p.fit(center(m_), center(b_))
        prob = t_p(t, max(p.groups - 1, 1))
        if CLOSENESS.search(col):  # spillover usually stops at some distance: also compare each end with the rest
            cuts = sorted(b_)
            for edge in ([float(v <= cuts[len(cuts) // 3]) for v in b_], [float(v >= cuts[-len(cuts) // 3]) for v in b_]):
                if spread(edge):
                    _, t2, c2 = p.fit(center(m_), center(edge))
                    if (p2 := t_p(t2, max(p.groups - 1, 1))) < prob:
                        prob, corr = p2, c2
        fixed = all(len(set(s_.values())) == 1 for s_ in x.values() if s_)
        there = [base[u] for u in treated if u in base]
        gap = (fmean(there) - fmean(base[u] for u in both)) / sd if there and sd else 0.0
        hits.append((prob, lab, col, corr, gap, fixed))
    for prob, lab, col, corr, gap, fixed in sorted(hits):
        close = bool(CLOSENESS.search(col))
        if prob * (3 if close else tested) > ALPHA or abs(corr) < 0.15:
            continue
        if close:
            rep.add("DECIDE", f"among never-treated units, the outcome changes after {pan.label[f0]} by {lab} (correlation {corr:+.2f}, {pval(prob)})",
                    "looks like spillover onto the comparison group: drop the exposed units or compare with distant ones")
        elif there and lab != col and not any(there) and abs(corr) > 0.35:
            rep.add("DECIDE", f"comparison units with {lab} change by a different amount after {pan.label[f0]} than the other comparison units (correlation {corr:+.2f}), and no treated unit has {lab}",
                    "something else happened to part of the comparison group: find out what, and compare without them")
        elif abs(gap) > 0.25 and (col not in controls or fixed):
            rep.add("DECIDE" if abs(corr) > 0.6 and abs(gap) > 0.4 else "LIMIT", f"untreated outcomes evolve differently by {lab} (correlation {corr:+.2f}), and treated units differ on it by {gap:+.2f} sd",
                    f"parallel trends can only hold given baseline {col}: interact its pre-treatment value with time, or compare with units like the treated on it" +
                    (". As a plain control it does nothing, because the unit fixed effects absorb it" if fixed else ""))
        elif lab != col and abs(corr) > 0.35:
            rep.add("LIMIT", f"comparison units with {lab} change by a different amount after {pan.label[f0]} than the others (correlation {corr:+.2f})",
                    f"something hit that group of places: compare within '{col}' (group-by-period effects), and see whether the estimate depends on it")


def odd_ones_out(rep: Report, pan: Panel, move: dict[str, float], f0: int) -> None:
    """A few comparison units whose outcome shifts at the date far more than that of the others."""
    if len(move) < 12:
        return
    mid = median(move.values())
    mad = 1.4826 * median(abs(v - mid) for v in move.values())
    if not mad:
        return
    out = {u: v - mid for u, v in move.items() if abs(v - mid) > 5 * mad}
    up = sum(v > 0 for v in out.values())
    if not 2 <= len(out) <= 0.3 * len(move) or 0 < up < len(out):
        return
    pull = sum(out.values()) / len(move)
    se = stdev([v for u, v in move.items() if u not in out]) / math.sqrt(len(move))
    names = ", ".join(sorted(out)[:6])
    rep.add("DECIDE" if abs(pull) > 2 * se else "LIMIT", f"{len(out)} of {len(move)} comparison units shift by {fmean(out.values()):+.3g} after {pan.label[f0]} while the others stay together ({names})",
            f"they move the comparison average by {pull:+.3g}, which the design would read as an effect with the opposite sign: find out what happened there (another policy, a disaster, a new definition), then compare without them")


def drifting_donors(rep: Report, pan: Panel, y: dict, feats: list, w: dict[str, float], f: int) -> None:
    """A donor that carries the counterfactual must not have gone its own way after the date, in the outcome or in what drives it."""
    heavy = [u for u, a in w.items() if a > 0.1]
    top = max(w, key=w.get)
    if w[top] > 0.5:
        rep.add("LIMIT", f"one donor, {top}, carries {w[top]:.0%} of the weight", "the counterfactual is nearly a comparison with one unit: check what happened there, and show the result without it")
    log = all(v > 0 for u in pan.never for v in y[u].values())
    paths = [("the outcome", {u: {t: math.log(v) if log else v for t, v in y[u].items()} for u in pan.never})] + [(lab, x) for lab, _, x in feats]
    for lab, x in paths:
        moved = {}
        for u in pan.never:
            before, after = [v for t, v in x.get(u, {}).items() if f - 3 <= t < f], [v for t, v in x.get(u, {}).items() if t >= f]
            if before and len(after) >= 2:
                moved[u] = fmean(after) - fmean(before)
        if len(moved) < 6:
            continue
        for u in heavy:
            rest = [v for d_, v in moved.items() if d_ != u]
            mid = median(rest)
            mad = 1.4826 * median(abs(v - mid) for v in rest)
            if u in moved and mad > 0 and abs(moved[u] - mid) > 5 * mad and abs(moved[u] - mid) > 1.5 * max(abs(v - mid) for v in rest):
                rep.add("DECIDE", f"donor {u} (weight {w[u]:.2f}) goes its own way after {pan.label[f]}: {lab} changes by {moved[u]:+.3g}, against {mid:+.3g} for the typical donor",
                        "a shock of its own would be read as an effect on the treated unit: find out what happened there, drop it for that reason, and refit")


def synthetic(rep: Report, pan: Panel, y: dict, feats: list) -> None:
    f = min(pan.cohorts)
    treated = [u for us in pan.cohorts.values() for u in us]
    pre = [t for t in range(f) if all(t in y.get(u, {}) for u in treated)]
    donors = [u for u in pan.never if all(t in y.get(u, {}) for t in pre)]
    if f < 8 or len(donors) < 5:
        rep.add("LIMIT", f"{f} pre-periods and {len(donors)} donors with complete histories", "too little to judge a synthetic control: a good fit may be chance")
    if len(pre) < 3 or not donors:
        return
    target = [fmean(y[u][t] for u in treated) for t in pre]
    pool = [[y[u][t] for t in pre] for u in donors]

    def weights(rows: list[int]) -> list[float]:  # Frank-Wolfe on the simplex, exact line search
        w = [1 / len(donors)] * len(donors)
        fit = {t: sum(a * p[t] for a, p in zip(w, pool)) for t in rows}
        for _ in range(3000):
            res = {t: fit[t] - target[t] for t in rows}
            k = min(range(len(donors)), key=lambda i: sum(res[t] * pool[i][t] for t in rows))
            step = {t: pool[k][t] - fit[t] for t in rows}
            den = sum(s * s for s in step.values())
            g = -sum(res[t] * step[t] for t in rows) / den if den else 0.0
            g = max(0.0, min(1.0, g))
            if g < 1e-7:
                break
            w = [a * (1 - g) for a in w]
            w[k] += g
            fit = {t: fit[t] + g * step[t] for t in rows}
        return w

    def rmse(w: list[float], rows: list[int]) -> float:
        return math.sqrt(fmean((sum(a * p[t] for a, p in zip(w, pool)) - target[t]) ** 2 for t in rows))
    everything = list(range(len(pre)))
    own = spread(target) or 1.0
    noise = median(math.sqrt(fmean((p[t] - p[t - 1]) ** 2 for t in everything[1:])) for p in pool)
    err = rmse(w := weights(everything), everything)
    above = sum(target[t] > max(p[t] for p in pool) for t in everything)
    below = sum(target[t] < min(p[t] for p in pool) for t in everything)
    top = sorted(zip(w, donors), reverse=True)[:4]
    said = ", ".join(f"{u} {a:.2f}" for a, u in top if a > 0.01)
    if above + below > 0.5 * len(pre):
        rep.add("FATAL", f"the treated unit lies {'above' if above > below else 'below'} every donor in {max(above, below)} of {len(pre)} pre-periods",
                "no weighted average can reproduce it: use demeaned outcomes (synthetic DiD, or an intercept shift), or other donors")
    elif err > max(0.5 * own, 1.5 * noise):
        rep.add("FATAL", f"poor pre-treatment fit: error {fmt(err)} against {fmt(own)}, the treated unit's own variation", "do not read the post-treatment gap as an effect")
    else:
        rep.add("ok", f"pre-treatment fit error {fmt(err)} (treated unit's own sd {fmt(own)}); weights: {said}")
    cut = max(3, round(len(pre) * 0.65))
    if len(pre) - cut >= 2:
        trained = weights(everything[:cut])
        inside, outside = rmse(trained, everything[:cut]), rmse(trained, everything[cut:])
        if outside > 3 * max(inside, 0.3 * noise) and outside > noise:
            rep.add("LIMIT", f"weights fitted on the first {cut} pre-periods miss the later ones ({fmt(inside)} inside, {fmt(outside)} held out)", "the fit is overfitted or the treated unit was already diverging before treatment")
    drifting_donors(rep, pan, y, feats, dict(zip(donors, w)), f)
    # Donors are never treated, so their later outcomes may be read: one with its own shock spoils the weights.
    # Compare each donor's step at the date with the steps donors make at ordinary earlier dates.
    def steps(at: int) -> dict[str, float]:
        out = {}
        for u in pan.never:
            b, c = [y[u][t] for t in range(at, at + 3) if t in y[u]], [y[u][t] for t in range(at - 3, at) if t in y[u]]
            if b and c:
                out[u] = fmean(b) - fmean(c)
        mid = median(out.values()) if out else 0.0
        return {u: m - mid for u, m in out.items()}
    usual = [abs(m) for at in range(3, f - 2) for m in steps(at).values()]
    if len(pan.never) >= 5 and len(usual) >= 20:
        mad = 1.4826 * median(usual) or 1e-12
        for u, m in steps(f).items():
            if abs(m) > max(4.5 * mad, 1.2 * max(usual)):
                weight = dict(zip(donors, w)).get(u, 0.0)
                rep.add("DECIDE" if weight > 0.05 else "LIMIT", f"donor {u} (weight {weight:.2f}) jumps by {m:+.3g} at the treatment date relative to the other donors; ordinary jumps are about {fmt(mad)}",
                        "find out whether it had its own shock or was affected by the treatment; if so drop it")


# ------------------------------------------------------------------ cutoff

def tame(feats: list[tuple[str, str, Vec]]) -> list[tuple[str, str, Vec]]:
    """Positive traits with a long right tail (sales, income) are compared in logs: a few giants would hide a difference."""
    out = []
    for col, lab, v in feats:
        known = [x for x in v if x is not None]
        if known and min(known) > 0 and len(set(known)) > 20 and fmean(known) > 1.25 * median(known):
            out.append((col, f"log {lab}", [None if x is None else math.log(x) for x in v]))
        else:
            out.append((col, lab, v))
    return out


def local_jump(x: Vec, v: Vec, h: float) -> Optional[tuple[float, float, int]]:
    """Local linear jump at 0, triangular weights: estimate, t, observations used."""
    pts = [(a, b, 1 - abs(a) / h) for a, b in zip(x, v) if a is not None and b is not None and abs(a) < h]
    left = sum(p[0] < 0 for p in pts)
    if min(left, len(pts) - left) < 10 or len({p[0] for p in pts if p[0] < 0}) < 3 or len({p[0] for p in pts if p[0] >= 0}) < 3:
        return None
    rows = [[1.0, float(a >= 0), a, a * (a >= 0)] for a, _, _ in pts]
    b, se = wls(rows, [p[1] for p in pts], [p[2] for p in pts])
    t = b[1] / se[1] if se[1] > 1e-9 * max(abs(b[1]), 1e-9) else (0.0 if abs(b[1]) < 1e-9 else math.copysign(math.inf, b[1]))
    return b[1], t, len(pts)


def density_test(x: list[float], h: float, step: float) -> Optional[tuple[float, float]]:
    """Log density ratio right/left at 0 from local linear fits to binned counts, with its t statistic."""
    k = max(4, min(20, int(h / step)))
    at = [round(a / step, 6) for a in x if abs(a) < (k + 1) * step]  # rounded: 39.9 - 40 is not exactly -0.1
    count = [Counter(math.floor(a) for a in at if 0 <= a < k), Counter(math.ceil(-a) - 1 for a in at if -k <= a < 0)]
    out = []
    for c in count:
        ys = [float(c.get(i, 0)) for i in range(k)]
        if sum(ys) < 40:
            return None
        xs = [i + 0.5 for i in range(k)]
        w = [1 - (z / k) for z in xs]
        s0, s1, s2 = sum(w), sum(a * z for a, z in zip(w, xs)), sum(a * z * z for a, z in zip(w, xs))
        den = s0 * s2 - s1 * s1
        coef = [a * (s2 - s1 * z) / den for a, z in zip(w, xs)]
        lev = sum(a * b for a, b in zip(coef, ys))
        slope_ = sum(a * (s0 * z - s1) / den * b for a, z, b in zip(w, xs, ys))
        fitted = [max(lev + slope_ * z, 0.25) for z in xs]
        if lev <= 0.5:
            return None
        out.append((lev, sum(a * a * f for a, f in zip(coef, fitted))))
    (r, vr), (l, vl) = out
    return math.log(r / l), math.log(r / l) / math.sqrt(vr / r ** 2 + vl / l ** 2)


def one_score_per(tab: Table, a: argparse.Namespace, cols: list[str]) -> Optional[dict[str, list[int]]]:
    """Rows grouped by unit when the file is a panel in which each unit keeps one score."""
    best = None
    for c in ([a.unit] if a.unit else cols):
        ids = tab.raw[c]
        k = len(set(ids))
        if not 20 <= k <= 0.6 * tab.n or tab.dates(c):
            continue
        score: dict[str, str] = {}
        if all(score.setdefault(g, v) == v for g, v in zip(ids, tab.raw[a.running])) and (best is None or k > best[0]):
            best = (k, c)
    if not best:
        return None
    out: dict[str, list[int]] = defaultdict(list)
    for i, g in enumerate(tab.raw[best[1]]):
        out[g].append(i)
    return out


def heaping(raw: list[float], cutoff: float, h: float) -> Optional[float]:
    """The rounding step (5, 100, 500 ...) when scores pile up at round values in general, not only at the cutoff."""
    near = Counter(v for v in raw if abs(v - cutoff) < 6 * h)
    total = sum(near.values())
    for m in (10000, 5000, 1000, 500, 100, 50, 10, 5, 1, 0.5):
        if 12 * h / m > 2000:  # far more round values than could each hold a pile
            continue
        spots = [k * m for k in range(math.ceil((cutoff - 6 * h) / m), math.floor((cutoff + 6 * h) / m) + 1)]
        elsewhere = [p for p in spots if abs(p - cutoff) > 1e-9]
        if abs(cutoff / m - round(cutoff / m)) > 1e-9 or len(elsewhere) < 3:
            continue
        others = [c for v, c in near.items() if abs(v / m - round(v / m)) > 1e-6]
        if len(others) < 10:
            return None
        usual = max(fmean(others), 1.0)
        high = [p for p in elsewhere if near.get(p, 0) > 4 * usual and near.get(p, 0) >= 8]
        if len(high) >= 0.6 * len(elsewhere) and sum(near.get(p, 0) for p in spots) > 0.03 * total:
            return float(m)
    return None


def cutoff_audit(tab: Table, a: argparse.Namespace, rep: Report, others: list[str], controls: list[str]) -> None:
    raw, d = tab.must_num(a.running), tab.binary(a.treat)
    x = [None if v is None else v - a.cutoff for v in raw]
    everyone = list(range(tab.n))
    seats = one_score_per(tab, a, others)  # a panel repeats each unit's score: test sorting and balance on units, not rows
    rows_of = list(seats.values()) if seats else [[i] for i in everyone]

    def per_unit(v: Vec, use: Optional[set[int]] = None) -> Vec:
        if not seats and use is None:
            return v
        out = []
        for idx in rows_of:
            got = [v[i] for i in idx if v[i] is not None and (use is None or i in use)]
            out.append(fmean(got) if got else None)
        return out
    known = [v for v in x if v is not None]
    if min(known) >= 0 or max(known) < 0:
        raise DataError(f"all values of '{a.running}' are on one side of {a.cutoff:g}")
    strict = [dd for v, dd in zip(x, d) if v == 0 and dd is not None]
    side = 1.0 if fmean([dd for v, dd in zip(x, d) if v is not None and dd is not None and v > 0] or [0]) >= \
        fmean([dd for v, dd in zip(x, d) if v is not None and dd is not None and v < 0] or [0]) else -1.0
    # If the rule is "above the cutoff" rather than "at or above", ties belong to the left.
    if strict and (fmean(strict) < 0.5) == (side > 0) and fmean(strict) in (0.0, 1.0):
        gap = min((v for v in known if v > 0), default=1.0) / 2
        x = [None if v is None else v - gap for v in x]
    xu = per_unit(x)
    known = [v for v in xu if v is not None]
    if seats:
        rep.add("ok", f"the score is fixed within {len(seats)} units: sorting and balance are tested on units, not on the {tab.n} rows")
    distinct = sorted(set(known))
    gaps = sorted(q - p for p, q in zip(distinct, distinct[1:]))
    grain = min(gaps) if gaps else 1.0
    discrete = len(distinct) < 0.2 * len(known)
    sd = spread(known)
    h = min(1.84 * sd * len(known) ** -0.2, max(-min(known), 0) or sd, max(known) or sd)
    near = sorted(abs(v) for v in known)
    h = max(h, near[min(len(near) - 1, 59)], (6 * grain if discrete else 0))
    inside = [v for v in known if abs(v) < h]
    rep.add("ok", f"{sum(v < 0 for v in inside)} observations left and {sum(v >= 0 for v in inside)} right within ±{h:.3g} of the cutoff" +
            (f"; the score takes {len(distinct)} distinct values" if discrete else ""))
    if min(sum(v < 0 for v in inside), sum(v >= 0 for v in inside)) < 50:
        rep.add("LIMIT", "fewer than 50 observations near the cutoff on one side", "the design is underpowered; do not widen the window to rescue it")

    # Periods or places where nobody is treated: the rule was not in force, so nothing may jump there
    y_all = tab.must_num(a.outcome) if a.outcome else None
    idle: set[int] = set()
    for c in others + controls:
        if not tab.groups(c) or not 2 <= len(set(tab.raw[c])) <= 40:
            continue
        by_lev: dict[str, list[int]] = defaultdict(list)
        for i in everyone:
            by_lev[tab.raw[c][i]].append(i)
        off = [g for g, idx in by_lev.items() if len(idx) >= 40 and not any(d[i] for i in idx) and any(x[i] is not None and x[i] * side > 0 for i in idx)]
        if off and len(off) < len(by_lev):
            idle = {i for g in off for i in by_lev[g]}
            shown = f"{min(off)} to {max(off)}" if len(off) > 2 else " and ".join(sorted(off))
            rep.add("ok", f"nobody is treated where {c} is {shown}: used as a placebo, and left out of the check of the rule")
            r = local_jump(xu, per_unit(y_all, idle), h) if y_all else None
            r2 = local_jump(xu, per_unit(y_all, idle), 0.6 * h) if r else None
            if r and t_p(r[1], r[2] - 4) < 0.005 and r2 and r2[0] * r[0] > 0 and abs(r2[0]) > 0.4 * abs(r[0]):
                rep.add("FATAL", f"the outcome already jumps by {r[0]:+.3g} (t = {r[1]:.1f}) at the cutoff where nobody was treated ({c} {shown})",
                        "the jump is not the effect of this treatment: something else changes at the cutoff. Compare the jump before and after (difference-in-discontinuities)")
            elif r:
                rep.add("ok", f"the outcome does not jump at the cutoff where nobody was treated ({r[0]:+.3g}, t = {r[1]:.1f})")
            break
    d = [None if i in idle else v for i, v in enumerate(d)]

    # Treatment at the cutoff
    lo = [dd for v, dd in zip(x, d) if v is not None and dd is not None and v < 0]
    hi = [dd for v, dd in zip(x, d) if v is not None and dd is not None and v >= 0]
    if len(set(lo)) == 1 and len(set(hi)) == 1 and set(lo) != set(hi):
        rep.add("ok", "sharp: treatment follows the cutoff rule without exception")
    else:
        fs = local_jump(x, d, h)
        size, t = (fs[0], fs[1]) if fs else (0.0, 0.0)
        wrong = fmean([dd if side > 0 else 1 - dd for dd in lo]), 1 - fmean([dd if side > 0 else 1 - dd for dd in hi])
        text = f"not sharp: treatment jumps by {size:+.2f} at the cutoff (F = {fmt(t * t)}); {wrong[0]:.0%} on the untreated side are treated, {wrong[1]:.0%} on the other are not"
        if t * t < 10 or abs(size) < 0.05:
            rep.add("FATAL", text, "the cutoff barely moves treatment: check the rule, the date and the cutoff value")
        else:
            rep.add("LIMIT", text, "fuzzy design: use crossing the cutoff as the instrument; the effect is for units the cutoff moves. Do not regress on treatment received or drop non-compliers")
        for c in others + controls:
            levels = Counter(v for v in tab.raw[c] if v.lower() not in MISSING)
            if not 2 <= len(levels) <= 15:
                continue
            by, noise = {}, {}
            for lev in levels:
                sel = [(v, dd) for v, dd, g in zip(x, d, tab.raw[c]) if g == lev and v is not None and dd is not None and abs(v) < h]
                l, r = [dd for v, dd in sel if v < 0], [dd for v, dd in sel if v >= 0]
                if len(l) >= 15 and len(r) >= 15:
                    by[lev] = fmean(r) - fmean(l)
                    noise[lev] = math.sqrt(0.25 / len(l) + 0.25 / len(r))
            against = [k for k, v in by.items() if v * size < 0 and abs(v) > 4 * noise[k] and abs(v) > 0.05]
            if against:
                rep.add("FATAL", f"crossing the cutoff moves treatment in opposite directions across '{c}': " + ", ".join(f"{k} {v:+.2f}" for k, v in sorted(by.items())),
                        "monotonicity fails: the pooled fuzzy estimate weights some effects negatively and may lie outside all of them. Estimate each part separately, and find out what the rule does where the sign is reversed")
                continue
            if len(by) > 1 and max(map(abs, by.values())) > 0.3 and min(map(abs, by.values())) < 0.1:
                rep.add("DECIDE", f"treatment jumps in some values of '{c}' and not in others: " + ", ".join(f"{k} {v:+.2f}" for k, v in sorted(by.items())),
                        "the rule was not in force everywhere: keep only the cases it governed, and use the rest as a placebo")
                break

    # Sorting
    step = grain * max(1, round(h / 12 / grain)) if discrete else h / 12
    dens = [r for m in (1.0, 0.6) if (r := density_test(known, h * m, step if discrete else step * m))]
    round_to = heaping([v for v in per_unit(raw) if v is not None], a.cutoff, h)
    if round_to:
        def is_round(v: float) -> bool:
            return abs(v / round_to - round(v / round_to)) < 1e-6
        plain = [w for v, w in zip(per_unit(raw), xu) if v is not None and not is_round(v)]
        n_round = len(known) - len(plain)
        # Taking the round values out leaves holes, one of them at the cutoff: fill each with what its neighbours hold.
        unit_ = step_of([v for v in per_unit(raw) if v is not None])
        tally = Counter(round(w / unit_) for w in plain)
        for v in {v for v in per_unit(raw) if v is not None and is_round(v)}:
            at_ = round((v - a.cutoff) / unit_)
            plain += [at_ * unit_] * round((tally[at_ - 1] + tally[at_ + 1]) / 2)
        dens = [r for m in (1.0, 0.6) if (r := density_test(plain, h * m, step if discrete else step * m))]
        rep.add("LIMIT", f"scores pile up at multiples of {round_to:g} throughout the range ({n_round} values), the cutoff included",
                "rounding, not sorting by itself: the density is tested without the round values; repeat the estimate without them")
        near_ = [i for i, w in enumerate(xu) if w is not None and abs(w) < h]
        flags = [float(is_round(v)) if v is not None else None for v in per_unit(raw)]
        differ = []
        cols = tab.features(others + controls)
        for col, lab, v in cols + ([("", f"the outcome '{a.outcome}' of the untreated", [None if (dd is None or dd > 0) else q for q, dd in zip(y_all, d)])] if y_all else []):
            u = per_unit(v)
            pick = [i for i in near_ if u[i] is not None and flags[i] is not None]
            if len(pick) > 60 and (sd_ := spread(u[i] for i in pick)):
                b, t, _ = Partial(len(pick), [], [], None).fit(center([u[i] for i in pick]), center([flags[i] for i in pick]))
                differ.append((abs(t), abs(b) / sd_, lab, b))
        worst_ = max((z for z in differ if z[1] > 0.3), default=None)
        if worst_ and t_p(worst_[0], 1e6) * len(differ) < 0.001:
            rep.add("FATAL", f"units reporting round scores are different people: {worst_[2]} differs by {worst_[3]:+.3g} ({worst_[1]:.2f} sd) near the cutoff",
                    "the pile exactly at the cutoff puts them all on one side, which creates a jump without any effect: drop round values, or use only scores that were measured rather than reported")
    if dens:
        ps = [t_p(t, 1e6) for _, t in dens]
        text = ("without the round values, " if round_to else "") + f"density just right of the cutoff is {math.exp(dens[0][0]):.2f} times that just left ({pval(ps[0])})"
        if ps[0] < 0.005 and all(p < 0.05 for p in ps) and all(r[0] * dens[0][0] > 0 for r in dens):
            rep.add("FATAL", text, "units sort around the cutoff: find who controls the score. A smooth outcome comparison no longer holds; report bounds (Gerard, Rokkanen and Rothe 2020) or drop the design. A donut does not repair it")
        elif ps[0] < 0.05 and all(p < 0.1 for p in ps):
            rep.add("LIMIT", text, "borderline: run rddensity and look at the histogram")
        else:
            rep.add("ok", text + ": no sorting")
    for c in others + controls:
        if seats or round_to or any(f[0] == "FATAL" and "density" in f[1] for f in rep.items):
            break
        levels = Counter(g for g, v, m in zip(tab.raw[c], x, tab.missing(c)) if v is not None and not m)
        if not 2 <= len(levels) <= 25 or (tab.num(c) is not None and any(v is not None and v != int(v) for v in tab.num(c))):
            continue
        shares = [local_jump(x, [None if m else float(g == lev) for g, m in zip(tab.raw[c], tab.missing(c))], h) for lev in levels]
        if any(r and abs(r[1]) > 3 for r in shares):
            continue  # the column itself changes at the cutoff, reported below
        within = []
        for lev in levels:
            mine = [v for g, v in zip(tab.raw[c], x) if g == lev and v is not None]
            if r := density_test(mine, h * 1.5, step if discrete else h / 8):
                within.append((t_p(r[1], 1e6), lev, math.exp(r[0])))
        worst = min(within, default=None)
        if worst and worst[0] * len(within) < 0.002:
            rep.add("FATAL", f"where {c} = {worst[1]}, density just right of the cutoff is {worst[2]:.2f} times that just left ({pval(worst[0])})",
                    "scores are adjusted in that part of the sample: find out why, and drop it by that reason, or treat the whole rule as compromised")
            break
    pile = sum(v == 0 for v in known) if discrete and not round_to else 0
    beside = [sum(v == s * k * grain for v in known) for s in (-1, 1) for k in (1, 2)]
    if pile and pile > 2 * max(beside) and pile > 20 and binom_two_sided(pile, pile + max(beside)) < 0.001:
        rep.add("LIMIT", f"{pile} observations sit exactly at the cutoff, against at most {max(beside)} at the next values", "heaping: repeat without the cutoff value (donut) and find out who rounds")

    # Everything else at the cutoff
    if a.outcome and any(tab.missing(a.outcome)):
        r = local_jump(x, [float(m) for m in tab.missing(a.outcome)], h)
        if r and abs(r[1]) > 3 and abs(r[0]) > 0.02:
            rep.add("FATAL", f"the share of missing outcomes jumps by {r[0]:+.2f} at the cutoff (t = {r[1]:.1f})", "attrition depends on treatment: bound the effect, or use an outcome observed for all")
        elif r:
            rep.add("ok", f"missing outcomes do not jump at the cutoff ({r[0]:+.3f}, t = {r[1]:.1f})")
    feats = tame(tab.features(others + controls))
    x = xu
    tested, hits = 0, []
    for col, lab, v in feats:
        v = per_unit(v)
        r = local_jump(x, v, h)
        if not r or not spread(v):
            continue
        tested += 1
        half = local_jump(x, v, h * 0.6)
        steady = half is None or (half[0] * r[0] > 0 and abs(half[0]) > 0.4 * abs(r[0]) and abs(half[1]) > 1.6)
        hits.append((t_p(r[1], r[2] - 4), lab, col, r, steady, spread(v), set(v) - {None} <= {0.0, 1.0}))
    done = set()
    for p, lab, col, r, steady, s, binary in sorted(hits, key=lambda z: z[0]):
        if p * tested > ALPHA or not steady or abs(r[0]) < 0.05 * s or col in done:
            continue
        done.add(col)
        rep.add("DECIDE", f"{lab} jumps by {r[0]:+.3g} at the cutoff ({r[0] / s:+.2f} sd, {pval(p)})",
                ("if it is another programme using the same cutoff, the effect is of both. " if binary else "") +
                "If it was fixed before the score, units sort or differ at the cutoff and the design fails; if it is a result of treatment, never control for it")
    if not done:
        hidden, looked = [], 0
        for c in others + controls:
            levels = Counter(g for g, v, m in zip(tab.raw[c], x, tab.missing(c)) if v is not None and not m) if not seats else {}
            if not 2 <= len(levels) <= 12:
                continue
            for lev, k in levels.items():
                wide_h = h * (len(known) / k) ** 0.2  # fewer observations, wider window
                part_ = [v if g == lev else None for g, v in zip(tab.raw[c], x)]
                rest = [v if g != lev else None for g, v in zip(tab.raw[c], x)]
                for col, lab, v in feats:
                    if col == c or k < 200:
                        continue
                    # own jump minus the jump elsewhere: curvature common to all groups cancels, so the window can be twice as wide
                    got = [(local_jump(part_, v, z), local_jump(rest, v, z)) for z in (2 * wide_h, wide_h)]
                    if not all(p_ and q_ and p_[1] and q_[1] for p_, q_ in got):
                        continue
                    looked += 1
                    (est, t), (est2, t2) = [(p_[0] - q_[0], (p_[0] - q_[0]) / math.hypot(p_[0] / p_[1], q_[0] / q_[1])) for p_, q_ in got]
                    if est * est2 > 0 and abs(got[0][0][0]) > abs(got[0][1][0]) and abs(t2) > 2 and abs(est2) > 0.5 * abs(est) and abs(est) > 0.2 * (spread(v) or 1):
                        hidden.append((t_p(t, got[0][0][2] - 4), lab, f"{c} = {lev}", (est, t), spread(v), k))
        hidden = [z for z in sorted(hidden, key=lambda z: z[0]) if z[0] * looked < 0.01]
        for p, lab, where, r, sd_, k in hidden[:3]:
            done.add(lab)
            rep.add("DECIDE", f"where {where} ({k / len(known):.0%} of observations), {lab} jumps by {r[0]:+.3g} at the cutoff relative to the other observations ({r[0] / sd_:+.2f} sd, {pval(p)}), which the whole sample hides",
                    "scores may have been adjusted for some applicants there; the density can stay smooth when scores swap places. If the trait was fixed before the score, drop that part, and check that the effect does not come from it alone")
    if tested and not done:
        rep.add("ok", f"none of {tested} other column(s) jumps at the cutoff, overall or within groups")


# ------------------------------------------------------------------ cross-section or pooled: iv, observables, experiment

def setup(tab: Table, a: argparse.Namespace, controls: list[str]) -> tuple[Partial, list[tuple[str, str, Vec]]]:
    absorb = [tab.raw[c] for c in a.fe]
    feats = tab.features(controls)
    return Partial(tab.n, [v for _, _, v in feats], absorb, tab.raw[a.cluster] if a.cluster else None), feats


def group_level(tab: Table, v: Vec, cols: list[str]) -> Optional[str]:
    """Coarsest grouping column inside which v never changes: the level at which it was assigned."""
    best, size = None, tab.n / 1.5
    for c in cols:
        ids = tab.raw[c]
        k = len(set(ids))
        if not 5 < k < size or not tab.groups(c) or MEASURER.search(c):
            continue
        value: dict[str, Any] = {}
        if all(value.setdefault(g, x) == x for g, x in zip(ids, v)) and len(set(value.values())) > 1:
            best, size = c, k
    return best


def iv_audit(tab: Table, a: argparse.Namespace, rep: Report, others: list[str], controls: list[str]) -> None:
    d = tab.binary(a.treat)
    named = a.instrument[0]
    if len(a.instrument) == 1 and tab.groups(named) and 8 <= len(set(tab.raw[named])) <= tab.n / 8 and \
            (tab.num(named) is None or IDLIKE.search(named) or re.search(r"judge|examiner|officer|caseworker|法官|审查", named, re.I)):
        tab.add_column("leniency", leave_one_out(tab, a, d, tab.raw[named]))
        rep.add("ok", f"'{named}' names {len(set(tab.raw[named]))} decision makers: the instrument tested is the leave-one-out mean of '{a.treat}' among their other cases, given the fixed effects")
        a.cluster, a.instrument = a.cluster or named, ["leniency"]
    zs = [tab.binary(z) for z in a.instrument]
    pool = others + controls + a.fe + ([a.cluster] if a.cluster else [])
    level = group_level(tab, zs[0], pool)
    if level and level != a.cluster:
        rep.add("LIMIT", f"'{a.instrument[0]}' only varies by '{level}' ({len(set(tab.raw[level]))} groups for {tab.n} rows)",
                f"the instrument was assigned at that level: cluster there. This audit does; the user's plan {'clusters by ' + a.cluster if a.cluster else 'did not say so'}")
        a.cluster = level
    part, _ = setup(tab, a, controls)
    dc, zc = part.clean(d), [part.clean(z) for z in zs]
    for name, z, c in zip(a.instrument, zs, zc):
        if spread(c) < 1e-6 * (spread(z) or 1):
            rep.add("FATAL", f"'{name}' does not vary once the controls and fixed effects are taken out", "it cannot serve as an instrument in this specification")
            return
    if len(zc) == 1:
        b, t, corr = part.fit(dc, zc[0])
        f = t * t
    else:
        k = len(zc)
        zz = [[sum(p * q for p, q in zip(zc[i], zc[j])) for j in range(k)] for i in range(k)]
        coef = solve(zz, [sum(p * q for p, q in zip(z, dc)) for z in zc])
        res = [dv - sum(c * z[i] for c, z in zip(coef, zc)) for i, dv in enumerate(dc)]
        sc: dict[str, list[float]] = defaultdict(lambda: [0.0] * k)
        for i, g in enumerate(part.cluster):
            for j in range(k):
                sc[g][j] += zc[j][i] * res[i]
        meat = [[sum(s[i] * s[j] for s in sc.values()) for j in range(k)] for i in range(k)]
        zd = [sum(p * q for p, q in zip(z, dc)) for z in zc]
        f = sum(p * q for p, q in zip(zd, solve(meat, zd))) / k
        b, corr = coef[0], 0.0
    text = f"first stage: coefficient {b:+.3g}, F = {f:.1f} (" + (f"clustered by '{a.cluster}', {part.groups} groups" if a.cluster else "robust") + ", given the controls and fixed effects)"
    if f < 10:
        rep.add("FATAL", text, "too weak: 2SLS is biased towards OLS and its intervals are wrong. Report Anderson-Rubin intervals, or find a stronger source of variation")
    elif f < 25:
        rep.add("LIMIT", text, "borderline: report Anderson-Rubin intervals next to 2SLS")
    else:
        rep.add("ok", text)
    if a.cluster and part.groups < 30:
        rep.add("LIMIT", f"only {part.groups} clusters", "use a wild cluster bootstrap")
    if len(a.instrument) == 1:
        own_mean(tab, a, rep, d, zs[0], pool)
        # Same sign everywhere? A flipped first stage in a subgroup breaks monotonicity.
        flips, seen_ = [], 0
        for col, lab, v in tab.features(others + controls):
            vals = [x for x in v if x is not None]
            mid = 0.5 if set(vals) <= {0.0, 1.0} else median(vals)
            for name, rows in ((f"{lab}" + ("" if mid == 0.5 else f" > {mid:.3g}"), [i for i, x in enumerate(v) if x is not None and x > mid]),
                               (("not " if mid == 0.5 else "") + f"{lab}" + ("" if mid == 0.5 else f" <= {mid:.3g}"), [i for i, x in enumerate(v) if x is not None and x <= mid])):
                if len(rows) >= 100:
                    seen_ += 1
                    bb, tt, _ = part.fit(dc, zc[0], rows)
                    if bb * b < 0 and t_p(tt, max(part.groups - 1, 1)) * max(20, seen_) < ALPHA:
                        flips.append((abs(tt), f"{name}: {bb:+.3g} (t = {tt:.1f}, n = {len(rows)})"))
        if flips:
            rep.add("FATAL", "the first stage has the opposite sign in a subgroup: " + max(flips)[1], "monotonicity fails: the IV estimate mixes effects with negative weights. Restrict to the group where the instrument works as argued")
        elif seen_:
            rep.add("ok", f"first stage keeps its sign in all {seen_} subgroups checked")
        if set(zs[0]) <= {0.0, 1.0, None}:
            uneven_assignment(tab, a, rep, zs[0], others + controls + a.fe, None, f"the instrument '{a.instrument[0]}'")
        where_it_works(tab, a, rep, part, dc, zc[0], b, others + controls + a.fe)
        if a.outcome:
            silent_first_stage(tab, a, rep, part, dc, zc[0], b, others + controls + a.fe)
    balance(tab, a, rep, part, zc[0], others, controls, f"the instrument '{a.instrument[0]}'",
            "if it was fixed before the instrument, the instrument is not as good as random: control for it and explain why nothing similar is missing. If the instrument could move it other than through treatment, exclusion fails. If it is a result of treatment, never control for it")
    if a.outcome:
        measured_alike(tab, a, rep, zs[0], others, "the instrument")
        balance_within(tab, a, rep, part, zc[0], others + controls, f"the instrument '{a.instrument[0]}'")
        lost(tab, a, rep, part, zc[0], "the instrument")


def leave_one_out(tab: Table, a: argparse.Namespace, d: Vec, ids: list[str]) -> Vec:
    part = Partial(tab.n, [], [tab.raw[c] for c in a.fe], None)
    left = part.clean(d)
    tot, k = defaultdict(float), Counter(ids)
    for g, v in zip(ids, left):
        tot[g] += v
    return [(tot[g] - v) / (k[g] - 1) if k[g] > 1 else None for g, v in zip(ids, left)]


def where_it_works(tab: Table, a: argparse.Namespace, rep: Report, part: Partial, dc: Vec, zc: Vec, b: float, cols: list[str]) -> None:
    """Does the first stage come from a few periods or places only?"""
    for c in cols:
        by = {g: idx for g, idx in rows_by(tab.raw[c]).items() if len(idx) >= 100}
        if c == a.cluster or not tab.groups(c) or not 2 <= len(by) <= 12:
            continue
        fits = [(g, len(idx), *part.fit(dc, zc, idx)[:2]) for g, idx in by.items()]
        top = max(fits, key=lambda f: f[3] * (1 if b > 0 else -1))[2]
        off = [(g, k, bg) for g, k, bg, t in fits if abs(bg) + 2 * (abs(bg / t) if t and not math.isinf(t) else math.inf) < 0.35 * abs(top)]
        on = [(g, k, bg) for g, k, bg, _ in fits if g not in {o[0] for o in off}]
        quiet = sum(k for _, k, _ in off)
        if on and quiet > 0.3 * tab.n:
            rep.add("LIMIT", f"the instrument moves treatment only where {c} is {', '.join(sorted(g for g, _, _ in on))}; not where it is {', '.join(sorted(g for g, _, _ in off)[:8])} ({quiet / tab.n:.0%} of rows)",
                    "find out why, keep only the rows where it can work (by a rule stated in advance), and say whose effect that is. Where it cannot work, the reduced form should be zero")


def silent_first_stage(tab: Table, a: argparse.Namespace, rep: Report, part: Partial, dc: Vec, zc: Vec, b: float, cols: list[str]) -> None:
    """Where the instrument does not move treatment, it must not move the outcome (zero-first-stage test).

    The outcome is used only inside such a group, where no treatment effect can show up.
    """
    y = tab.num(a.outcome)
    if y is None or not b:
        return
    groups, best = [], abs(b)
    for col, lab, v in tab.features(cols):
        known = sorted(x for x in v if x is not None)
        if len(set(known)) <= 2:
            groups += [(lab, [i for i, x in enumerate(v) if x == known[-1]]), ("not " + lab, [i for i, x in enumerate(v) if x == known[0]])]
        else:
            lo, hi = known[len(known) // 5], known[-len(known) // 5]
            groups += [(f"{lab} up to {lo:g}", [i for i, x in enumerate(v) if x is not None and x <= lo]), (f"{lab} from {hi:g}", [i for i, x in enumerate(v) if x is not None and x >= hi])]
    fits = []
    for name, rows in groups:
        if len(rows) >= 200:
            bs, ts, _ = part.fit(dc, zc, rows)
            if ts and not math.isinf(ts):
                fits.append((name, rows, bs, abs(bs / ts)))
                if abs(ts) > 4:
                    best = max(best, abs(bs))
    quiet = [(name, rows, bs) for name, rows, bs, se in fits if abs(bs) + 2 * se < 0.2 * best]
    if not quiet:
        return
    yc = part.clean([v if v is not None else None for v in y])
    found = []
    for name, rows, bs in quiet:
        seen = [i for i in rows if y[i] is not None]
        r, t, _ = part.fit(yc, zc, seen)
        found.append((t_p(t, max(len({part.cluster[i] for i in seen}) - 1, 1)), name, bs, r, t, len(seen)))
    p, name, bs, r, t, n = min(found)
    if p * len(groups) < 0.01:
        rep.add("FATAL", f"where {name}, the instrument does not move treatment ({bs:+.3g} against {b:+.3g} overall), yet it moves the outcome ({r:+.3g}, t = {t:.1f}, n = {n})",
                "it reaches the outcome another way: exclusion fails, and more controls will not repair it")
    else:
        rep.add("ok", f"where the instrument does not move treatment ({name}), it does not move the outcome either ({pval(p)})")


def own_mean(tab: Table, a: argparse.Namespace, rep: Report, d: Vec, z: Vec, pool: list[str]) -> None:
    for c in pool:
        by: dict[str, list[float]] = defaultdict(list)
        inst: dict[str, set] = defaultdict(set)
        for g, dv, zv in zip(tab.raw[c], d, z):
            if dv is not None and zv is not None:
                by[g].append(dv)
                inst[g].add(round(zv, 9))
        if 5 < len(by) < tab.n / 3 and all(len(s) == 1 for s in inst.values()):
            if all(abs(fmean(v) - next(iter(inst[g]))) < 6e-3 for g, v in by.items()):
                rep.add("FATAL", f"'{a.instrument[0]}' equals the average treatment within '{c}', each unit's own treatment included", "rebuild it leaving the unit out (leave-one-out); otherwise the first stage is mechanical")
                return


def balance(tab: Table, a: argparse.Namespace, rep: Report, part: Partial, v: Vec, others: list[str], controls: list[str], who: str, then: str) -> None:
    feats = tame(tab.features(others))
    hits = []
    d_raw = tab.binary(a.treat)
    for col, lab, x in feats:
        if col in a.fe or col == a.cluster:
            continue
        if set(d_raw) <= {0.0, 1.0, None} and all(not z for z, w in zip(x, d_raw) if w == 0) and any(z for z in x):
            rep.add("ok", f"'{lab}' is zero for everyone untreated: it looks like the amount of treatment received, so it is no control and no sign of imbalance")
            continue
        _, t, corr = part.fit(part.clean(x), v)
        stem = a.instrument[0].split("_")[0].lower() if a.instrument else ""
        if a.design == "iv" and abs(corr) > 0.8 and len(stem) > 2 and col.lower().startswith(stem):
            rep.add("ok", f"'{lab}' looks like another version of the instrument (partial correlation {corr:+.2f})")
            continue
        if a.design == "iv" and abs(corr) > 0.95:
            rep.add("DECIDE", f"{who} is almost the same variable as '{lab}' (partial correlation {corr:+.3f})",
                    f"identification rests on '{lab}' alone, whatever else went into the instrument: argue why '{lab}' is as good as random, or show results without it. Standard errors for many independent shocks do not apply")
            continue
        hits.append((t_p(t, max(part.groups - 1, 1)), lab, col, corr))
    done = []
    for p, lab, col, corr in sorted(hits):
        if p * len(hits) < ALPHA and abs(corr) > 0.04 and col not in done:
            done.append(col)
            rep.add("DECIDE", f"{who} is related to {lab}, which is not controlled for (partial correlation {corr:+.2f}, {pval(p)})", then)
    if hits and not done:
        rep.add("ok", f"{who} is unrelated to all {len(hits)} column(s) left out of the controls")


def balance_within(tab: Table, a: argparse.Namespace, rep: Report, part: Partial, v: Vec, cols: list[str], who: str) -> None:
    """Assignment can fail in one place only; the pooled table then looks fine."""
    raw = tab.binary(a.instrument[0] if a.instrument else a.treat)
    if set(raw) - {0.0, 1.0, None} or any(f[0] == "DECIDE" and f[1].startswith(who) for f in rep.items):
        return
    feats = [f for f in tame(tab.features(cols)) if f[0] not in a.fe and f[0] != a.cluster
             and any(x for x, z in zip(f[2], tab.binary(a.treat)) if z == 0) and not MEASURER.search(f[0])]  # not the dose received
    found, looked = [], 0
    for c in dict.fromkeys(cols + a.fe):
        by = {g: idx for g, idx in rows_by(tab.raw[c]).items() if len(idx) >= 100}
        if not tab.groups(c) or not 2 <= len(by) <= 12 or c == a.cluster:
            continue
        for col, lab, x in feats:
            if col == c:
                continue
            xc = part.clean(x)
            for g, idx in by.items():
                looked += 1
                k = len({part.cluster[i] for i in idx})
                if k >= 10:
                    _, t, corr = part.fit(xc, v, idx)
                    found.append((t_p(t, k - 1), lab, f"{c} = {g}", corr, len(idx)))
    for p, lab, where, corr, k in sorted(found)[:2]:
        if p * looked < 0.005 and abs(corr) > 0.1:
            rep.add("DECIDE", f"{who} is related to {lab} where {where} (correlation {corr:+.2f}, {pval(p)}, n = {k}), which the pooled comparison hides",
                    "if it was measured before, assignment was not followed there: ask how it was done, and show the result without that part")


def measured_alike(tab: Table, a: argparse.Namespace, rep: Report, v: Vec, cols: list[str], who: str) -> None:
    """Were both arms measured by the same people and at the same time?"""
    if set(v) - {0.0, 1.0, None}:
        return
    ok = [i for i, z in enumerate(v) if z is not None]
    p = fmean(v[i] for i in ok)
    for c in tab.names:
        if MEASURER.search(c):
            by = rows_by(tab.raw[c])
            sizes = [(len(idx), fmean(v[i] for i in idx if v[i] is not None)) for g, idx in by.items() if g.lower() not in MISSING and any(v[i] is not None for i in idx)]
            if len(sizes) > 1 and chi2_tail(sum(k * (q - p) ** 2 for k, q in sizes) / (p * (1 - p)), len(sizes) - 1) < 1e-4:
                rep.add("DECIDE", f"the two arms of {who} were not measured by the same people: the assigned share runs from {min(q for _, q in sizes):.0%} to {max(q for _, q in sizes):.0%} across '{c}'",
                        "a difference between measurers would look like an effect: compare within measurers if they saw both arms; if they did not, the two cannot be separated")
        days = tab.dates(c)
        if days and all(k is None or len(k) == 3 for k in days):
            try:
                num = [None if k is None else float(datetime.date(*map(int, k)).toordinal()) for k in days]
            except ValueError:
                continue
            one, zero = [num[i] for i in ok if v[i] == 1 and num[i] is not None], [num[i] for i in ok if v[i] == 0 and num[i] is not None]
            if min(len(one), len(zero)) < 30:
                continue
            gap = fmean(one) - fmean(zero)
            se = math.sqrt(stdev(one) ** 2 / len(one) + stdev(zero) ** 2 / len(zero)) or 1e-9
            if abs(gap) > 5 and abs(gap / se) > 5:
                rep.add("DECIDE" if a.design != "observables" else "LIMIT", f"'{c}' is on average {abs(gap):.0f} days {'later' if gap > 0 else 'earlier'} for the assigned than for the others",
                        "if the outcome was recorded then, the arms were measured after different lengths of time: compare people measured in the same weeks, or adjust for the date")


def lost(tab: Table, a: argparse.Namespace, rep: Report, part: Partial, v: Vec, who: str) -> None:
    gone = tab.missing(a.outcome)
    if any(gone):
        m = [float(x) for x in gone]
        b, t, corr = part.fit(part.clean(m), v)
        p = t_p(t, max(part.groups - 1, 1))
        if p < 0.01 and abs(corr) > 0.03:
            rep.add("FATAL", f"missing outcomes are related to {who} (slope {b:+.3f}, {pval(p)}; {fmean(m):.1%} missing overall)", "the analysed sample is selected: bound the effect (Lee 2009) or use an outcome observed for all")
        else:
            rep.add("ok", f"missing outcomes are unrelated to {who} ({pval(p)})")
            if fmean(m) > 0.03:
                selective_loss(tab, a, rep, part, v, gone, who)


def selective_loss(tab: Table, a: argparse.Namespace, rep: Report, part: Partial, v: Vec, gone: list[bool], who: str) -> None:
    """Equal shares missing can hide that different people are missing in each arm."""
    lost_rows = [i for i, g in enumerate(gone) if g]
    used = {a.outcome, a.treat, a.cluster, *a.fe, *a.instrument}
    feats = [f for f in tab.features(c for c in tab.names if c not in used and not MADE.match(c))]
    tests = []
    for col, lab, x in feats:
        c = part.clean(x)
        _, t_all, corr_all = part.fit(c, v)
        _, t, corr = part.fit(c, v, lost_rows)
        tests.append((t_p(t, max(len(lost_rows) - 2, 1)), lab, corr, corr_all))
    for p, lab, corr, corr_all in sorted(tests)[:2]:
        if p * len(tests) < 0.01 and abs(corr) > 3 * abs(corr_all) and abs(corr) > 0.1:
            rep.add("FATAL", f"as many outcomes are missing in each arm, but not of the same people: among the missing, {lab} differs by {who} (correlation {corr:+.2f}, {pval(p)})",
                    "the remaining arms are not comparable: weight by the chance of being observed, and bound the effect")


def observables_audit(tab: Table, a: argparse.Namespace, rep: Report, others: list[str], controls: list[str]) -> None:
    d = tab.binary(a.treat)
    trial = a.design == "experiment"
    level = group_level(tab, d, others + controls + a.fe + ([a.cluster] if a.cluster else []))
    if trial and a.cluster and fmean(len({d[i] for i in idx}) > 1 for idx in rows_by(tab.raw[a.cluster]).values()) > 0.5:
        rep.add("LIMIT", f"treatment was assigned within '{a.cluster}', not to whole '{a.cluster}' groups", f"standard errors need no clustering by '{a.cluster}'; fixed effects for it are enough. The tests here treat individuals as the unit assigned")
        a.cluster = None
    if level and level != a.cluster:
        n_t = len({g for g, v in zip(tab.raw[level], d) if v})
        rep.add("LIMIT", f"treatment only varies by '{level}' ({n_t} treated of {len(set(tab.raw[level]))} groups)", f"cluster at '{level}': rows are not independent draws")
        a.cluster = level
    part, feats = setup(tab, a, controls)
    dc = part.clean(d)
    if spread(dc) < 1e-6:
        rep.add("FATAL", "the controls and fixed effects determine treatment completely", "there is nobody comparable: a control is the treatment under another name, or treatment follows a rule (look for a cutoff design)")
        return
    lost_ok = a.outcome is not None
    treated = [i for i, v in enumerate(d) if v is not None and v > 0]
    rest = [i for i, v in enumerate(d) if v == 0]
    if not treated or not rest:
        raise DataError("treatment needs both treated and untreated rows")
    if trial:
        balance(tab, a, rep, part, dc, others, controls, "treatment assignment",
                "if it was measured before assignment, randomization failed, or it was done within strata that must be controlled for. If it was measured after, it is an outcome")
        for col, lab, v in feats:
            _, t, corr = Partial(tab.n, [], [], part.cluster).fit(center(v), center(d))
            if abs(corr) > 0.1 and abs(t) > 4:
                rep.add("LIMIT", f"assignment depends on control {lab} (correlation {corr:+.2f})", "keep it in: the assignment probability differs along it")
        y0 = [v if e == 0 else None for v, e in zip(tab.must_num(a.outcome), d)] if a.outcome else None
        uneven_assignment(tab, a, rep, d, others + controls + a.fe, y0, "treatment")
        measured_alike(tab, a, rep, d, others, "the experiment")
        balance_within(tab, a, rep, part, dc, others + controls, "treatment assignment")
        if y0:
            capped(rep, a.outcome, y0)
    else:
        measured_when(tab, a, rep, d)
        separation(tab, rep, others + controls, d, set(controls))
        empty_cells(tab, rep, others + controls, d)
        overlap(rep, d, feats)
        overlap_within(tab, rep, d, feats, controls + others)
        measured_alike(tab, a, rep, d, others, "the comparison")
        y_all = tab.must_num(a.outcome) if a.outcome else None
        if y_all:
            capped(rep, a.outcome, [v if d[i] == 0 else None for i, v in enumerate(y_all)])
            y = [v if d[i] == 0 else None for i, v in enumerate(y_all)]
            keep = [i for i in rest if y[i] is not None]
            ids = [part.cluster[i] for i in keep]
            sub = Partial(len(keep), [[v[i] for i in keep] for _, _, v in feats], [[f[i] for i in keep] for f in part.fe], ids)
            yc = sub.clean([y[i] for i in keep])
            cand = [(col, lab, v) for col, lab, v in tab.features(others) if col not in a.fe and col != a.cluster]
            hits = []
            for col, lab, v in cand:
                vc = part.clean(v)
                _, t1, c1 = part.fit(vc, dc)
                _, t2, c2 = sub.fit(yc, sub.clean([v[i] for i in keep]))
                p = max(t_p(t1, max(part.groups - 1, 1)), t_p(t2, max(sub.groups - 1, 1)))
                hits.append((p, lab, col, c1, c2))
            done = set()
            for p, lab, col, c1, c2 in sorted(hits, key=lambda z: -abs(z[3] * z[4])):
                if p * len(hits) < ALPHA and abs(c1) > 0.04 and abs(c2) > 0.04 and col not in done:
                    done.add(col)
                    rep.add("DECIDE", f"{lab} is left out, yet given the controls it goes with treatment ({c1:+.2f}) and with the outcome of the untreated ({c2:+.2f})",
                            "if it was fixed before treatment it is a confounder: put it in. If treatment could move it, leave it out and say so")
            if hits and not done:
                rep.add("ok", f"no column left out ({len(hits)} tested) goes with both treatment and the untreated outcome, given the controls")
    if lost_ok:
        lost(tab, a, rep, part, dc, "treatment")
    for col in controls:
        gone = [float(m) for m in tab.missing(col)]
        if any(gone):
            _, t, corr = part.fit(part.clean(gone), dc)
            if abs(corr) > 0.1 and abs(t) > 4:
                rep.add("LIMIT", f"control '{col}' is missing far more often in one treatment arm (correlation {corr:+.2f})", "dropping incomplete rows selects the sample: ask why it is missing")


def measured_when(tab: Table, a: argparse.Namespace, rep: Report, d: Vec) -> None:
    """Two date columns: was a survey, test or record taken after treatment, and equally so in both groups?"""
    found = {c: k for c in tab.names if (k := tab.dates(c))}
    on, off = [i for i, v in enumerate(d) if v], [i for i, v in enumerate(d) if v == 0]
    begin = re.compile(r"treat|start|enrol|adopt|loan|grant|join|index|admission|begin", re.I)
    for s_, ks in found.items():
        only_treated = sum(ks[i] is not None for i in off) < 0.05 * max(1, len(off))
        for c, k in found.items():
            if c == s_:
                continue
            tr = [k[i] > ks[i] for i in on if k[i] is not None and ks[i] is not None]
            co = [k[i] > ks[i] for i in off if k[i] is not None and ks[i] is not None]
            if len(tr) < 20:
                continue
            uneven_ = len(co) >= 20 and fmean(tr) - fmean(co) > 0.15
            if uneven_ or fmean(tr) > 0.05 and only_treated or fmean(tr) > 0.5 and (only_treated or begin.search(s_) and not begin.search(c)):
                rep.add("DECIDE", f"'{c}' is later than '{s_}' for {fmean(tr):.0%} of the treated" + (f" and {fmean(co):.0%} of the untreated" if len(co) >= 20 else ""),
                        "whatever was recorded on that date is measured after treatment for them, even if it is called a baseline: do not control for what treatment could change. "
                        "Use a value from before, or only people recorded before in both groups")


def separation(tab: Table, rep: Report, cols: list[str], d: Vec, controls: set[str]) -> None:
    """Single columns that decide treatment on their own: a rule, or a relabelled treatment."""
    for c in cols:
        v = tab.num(c)
        if v is None or len(set(v)) < 10:
            continue
        pts = sorted((x, t) for x, t in zip(v, d) if x is not None and t is not None)
        total, n = sum(t for _, t in pts), len(pts)
        left, best = 0.0, (0.0, 0.0)
        for i in range(n - 1):
            left += pts[i][1]
            if pts[i][0] != pts[i + 1][0] and 0.02 * n < i + 1 < 0.98 * n:
                gap = (total - left) / (n - i - 1) - left / (i + 1)
                if abs(gap) > abs(best[0]):
                    best = (gap, pts[i + 1][0])
        if abs(best[0]) > 0.9:
            rep.add("FATAL" if c in controls else "DECIDE", f"treatment is almost fully decided by '{c}' crossing {best[1]:g} (treated share moves by {best[0]:+.2f})",
                    "that is an assignment rule: use a regression discontinuity there. Matching or regression has no comparable units across it")


def empty_cells(tab: Table, rep: Report, cols: list[str], d: Vec) -> None:
    """Categories in which everybody is treated: nobody there shows what would have happened."""
    total = sum(1 for v in d if v)
    for c in cols:
        if not tab.groups(c) or not 2 <= len(set(tab.raw[c])) <= 60:
            continue
        by: dict[str, list[float]] = defaultdict(list)
        for g, v in zip(tab.raw[c], d):
            if v is not None:
                by[g].append(v)
        full = {g: v for g, v in by.items() if len(v) >= 20 and fmean(v) > 0.97}
        share = sum(map(sum, full.values())) / total if total else 0
        if share > 0.1:
            rep.add("FATAL" if share > 0.3 else "LIMIT", f"{share:.0%} of the treated are in values of '{c}' where practically everyone is treated ({', '.join(list(full)[:6])})",
                    "no comparison exists there: drop those values and say so, or find out whether a rule assigned them")


def overlap_within(tab: Table, rep: Report, d: Vec, feats: list[tuple[str, str, Vec]], cols: list[str]) -> None:
    """Common support can hold on average and fail in one kind of unit."""
    if any(f[0] in ("FATAL", "LIMIT") and f[1].startswith("propensity") for f in rep.items):
        return
    for c in [c for c in cols if tab.groups(c)][:8]:
        by = rows_by(tab.raw[c])
        if not 2 <= len(by) <= 6:
            continue
        for g, idx in by.items():
            tr = sum(1 for i in idx if d[i])
            if tr < 40 or len(idx) - tr < 40 or len(idx) < 0.03 * tab.n:
                continue
            inside = set(idx)
            sub = Report()
            overlap(sub, [v if i in inside else None for i, v in enumerate(d)], [f for f in feats if f[0] != c])
            if any(f[0] == "FATAL" for f in sub.items):
                rep.add("DECIDE", f"where {c} = {g} ({len(idx) / tab.n:.0%} of the sample) treated and untreated hardly overlap, though they do on average: " + sub.items[0][1],
                        "the adjusted estimate there is extrapolation: leave that part out, and say whom the effect is about")
                return


def overlap(rep: Report, d: Vec, feats: list[tuple[str, str, Vec]]) -> None:
    if not feats:
        rep.add("FATAL", "no controls are listed", "this design rests entirely on them: list what decides treatment and also moves the outcome")
        return
    keep = [i for i, v in enumerate(d) if v is not None]
    if len(keep) > 6000:
        stride = len(keep) / 6000
        keep = [keep[int(k * stride)] for k in range(6000)]
    cols = []
    for _, _, v in feats[:30]:
        c = center([v[i] for i in keep])
        s = spread(c)
        if s:
            cols.append([x / s for x in c])
    x = [[1.0] + list(r) for r in zip(*cols)] if cols else [[1.0] for _ in keep]
    y = [float(d[i] > 0) for i in keep]
    k = len(x[0])
    b = [0.0] * k
    for _ in range(12):  # Newton steps with a light ridge, so separation cannot blow up
        eta = [max(-30.0, min(30.0, sum(p * q for p, q in zip(b, r)))) for r in x]
        p_ = [1 / (1 + math.exp(-e)) for e in eta]
        w = [q * (1 - q) for q in p_]
        h = [[sum(wi * r[i] * r[j] for wi, r in zip(w, x)) + (1.0 if i == j and i else 0.0) for j in range(k)] for i in range(k)]
        g = [sum((yi - q) * r[i] for yi, q, r in zip(y, p_, x)) - (b[i] if i else 0.0) for i in range(k)]
        s = solve(h, g)
        b = [u + v for u, v in zip(b, s)]
        if max(map(abs, s)) < 1e-6:
            break
    t_ps, c_ps = sorted(q for q, yi in zip(p_, y) if yi), sorted(q for q, yi in zip(p_, y) if not yi)
    top = c_ps[int(0.99 * (len(c_ps) - 1))]
    off = fmean(q > top for q in t_ps)
    # At a score above 0.9 there are nine treated or more for each untreated unit like them. Counting treated above
    # the untreated's 99th percentile alone would condemn any study with a very large comparison pool.
    sure = fmean(q > 0.9 for q in t_ps)
    unlike = fmean(q < t_ps[int(0.05 * (len(t_ps) - 1))] for q in c_ps)
    text = f"propensity score: {sure:.0%} of treated score above 0.9, where almost nobody is untreated; {off:.0%} of treated lie above the untreated's 99th percentile"
    worst = (0.0, "")
    for _, lab, v in feats:  # which control pulls the groups apart
        tv, cv = sorted(v[i] for i in keep if d[i] > 0 and v[i] is not None), sorted(v[i] for i in keep if d[i] == 0 and v[i] is not None)
        if len(tv) > 10 and len(cv) > 10 and len(set(cv)) > 10:
            hi, lo = cv[int(0.99 * (len(cv) - 1))], cv[int(0.01 * (len(cv) - 1))]
            out = fmean(q > hi or q < lo for q in tv)
            worst = max(worst, (out, f"; on {lab} alone {out:.0%} of treated lie outside the untreated's 1st to 99th percentile ({lo:g} to {hi:g})"))
    if worst[0] > 0.1:
        text += worst[1]
    if sure > 0.25:
        rep.add("FATAL", text, "little overlap: the average effect on the treated is not supported. Trim, and restate for whom the effect holds, or choose another comparison group")
    elif sure > 0.1:
        rep.add("LIMIT", text, "trim to the region of overlap and say whom the estimate is about")
    elif unlike > 0.5:
        rep.add("LIMIT", f"{unlike:.0%} of the untreated look unlike 95% of the treated", "match, weight or trim before any regression: otherwise it extrapolates from people who are nothing like the treated")
    else:
        rep.add("ok", text)


# ------------------------------------------------------------------ interrupted time series

def late_records(tab: Table, a: argparse.Namespace, rep: Report, days: list, period: list[str]) -> set[str]:
    """Events reach the file with a delay (paid, reported, registered): the last periods are then incomplete."""
    def num(k: Optional[tuple[float, ...]]) -> Optional[int]:
        return datetime.date(int(k[0]), int(k[1]), int(k[2])).toordinal() if k and len(k) == 3 else None
    try:
        when = [num(k) for k in days]
        for c in tab.names:
            k = tab.dates(c) if c != a.time else None
            if not k:
                continue
            arrive = [num(v) for v in k]
            lag = [(w, r - w) for w, r in zip(when, arrive) if w is not None and r is not None]
            if len(lag) < 200 or fmean(g >= 0 for _, g in lag) < 0.95:
                continue
            first, last = min(w for w, _ in lag), max(w for w, _ in lag)
            old = sorted(g for w, g in lag if w < first + 0.6 * (last - first))
            end = max(r for r in arrive if r is not None)
            short = []
            for p in sorted(set(period) - {""}, key=period_key):
                mid = [w for w, q in zip(when, period) if q == p and w is not None]
                room = end - fmean(mid)
                done = sum(g <= room for g in old) / len(old)
                if done < 0.97:
                    short.append((p, done))
            if short:
                keep = end - last
                rep.add("FATAL", f"records arrive with a delay ('{c}' is {old[len(old) // 2]} days after '{a.time}' at the median, {old[int(0.9 * len(old))]} at the 90th percentile) and the file ends on "
                        f"{datetime.date.fromordinal(end)}: the last {len(short)} period(s) are incomplete, down to about {short[-1][1]:.0%} in {short[-1][0]}. They are left out below",
                        f"a decline near the end is made by the delay: count only records that arrive within {keep} days in every period, or drop those periods, or wait for a later extract")
            else:
                rep.add("ok", f"the delay between '{a.time}' and '{c}' does not cut off the last periods")
                continue
            return {p for p, _ in short}
    except ValueError:
        pass
    return set()


def series_audit(tab: Table, a: argparse.Namespace, rep: Report, others: list[str], controls: list[str]) -> None:
    period = tab.raw[a.time]
    days = tab.dates(a.time)
    if days and max(len(k) for k in days if k) == 3 and len({k for k in days if k}) > 150:  # one row per event: count by month
        period = ["" if k is None else f"{int(k[0])}-{int(k[1]):02d}" for k in days]
        if a.start and len(period_key(a.start)) == 3:
            y0, m0, _ = period_key(a.start)
            a.start = f"{int(y0)}-{int(m0):02d}"
        rep.add("ok", f"'{a.time}' holds days: rows are grouped by calendar month")
        short = late_records(tab, a, rep, days, period)
        if a.start in short:
            rep.add("LIMIT", "no complete period after the change", "only records that arrived within the same fixed window can be compared now: rebuild the series that way, then audit it")
            return
        period = ["" if p in short else p for p in period]
    order = time_order({p for p in period if p.lower() not in MISSING})
    label = {i: p for p, i in order.items()}
    n = len(order)
    from_col = None
    if a.treat:
        d = tab.binary(a.treat)
        on = [order[p] for p, v in zip(period, d) if v and p in order]
        off = [order[p] for p, v in zip(period, d) if v == 0 and p in order]
        if not on or not off:
            raise DataError(f"'{a.treat}' does not change over time")
        from_col = min(on)
        if max(off) > from_col:
            rep.add("LIMIT", f"'{a.treat}' is 0 again, or in some rows, after {label[from_col]}", "some rows stay untreated later: use them as a comparison group (difference-in-differences)")
    start = order.get(a.start) if a.start else from_col
    if start is None and a.start:
        try:
            start = min((i for p, i in order.items() if period_key(p) >= period_key(a.start)), default=None)
        except ValueError:
            raise DataError(f"--start {a.start!r} is not a period in the data") from None
    if start is None or not 0 < start < n:
        raise DataError("give --start (a period in the data) or --treat (0 before, 1 after)")
    if from_col is not None and a.start and from_col != start:
        rep.add("FATAL", f"the stated start is {a.start}, but '{a.treat}' starts in {label[from_col]}", "settle the date first")
    rep.add("ok", f"{start} periods before and {n - start} from {label[start]} on")
    try:
        keys = [period_key(label[t]) for t in range(n)]
        if all(len(k) == 2 for k in keys):
            size = 4 if max(k[1] for k in keys) <= 4 else 12
            at = [int(k[0]) * size + int(k[1]) for k in keys]
            holes = [(label[t - 1], label[t], at[t] - at[t - 1] - 1) for t in range(1, n) if at[t] - at[t - 1] > 1]
            if holes and len(holes) < 0.2 * n:
                rep.add("LIMIT", "periods are missing: " + ", ".join(f"{k} between {p} and {q}" for p, q, k in holes[:4]),
                        "ask why: a gap at a change of system or definition breaks the series. Number the periods by the calendar, not by row")
    except ValueError:
        pass
    if start < 12:
        rep.add("LIMIT", f"only {start} periods before the change", "too few to learn the untreated path; treat the result as descriptive")

    def series(v: Vec) -> dict[int, float]:
        by: dict[int, list[float]] = defaultdict(list)
        for p, x in zip(period, v):
            if x is not None and p in order:
                by[order[p]].append(x)
        return {t: fmean(x) for t, x in by.items()}

    per = 0
    try:
        subs = {period_key(p)[1:] for p in order}
        if n >= 16 and all(len(k) == 1 for k in subs):
            per = 4 if max(subs)[0] <= 4 else 12
    except ValueError:
        pass
    season = {t: int(period_key(label[t])[1]) for t in range(n)} if per else {}

    def deseason(s: dict[int, float]) -> dict[int, float]:
        """Remove calendar-month (or quarter) means of the linearly detrended pre-period."""
        pre = [t for t in s if t < start]
        if not per or len(pre) < 2 * per:
            return s
        b, _ = wls([[1.0, float(t)] for t in pre], [s[t] for t in pre])
        by: dict[int, list[float]] = defaultdict(list)
        for t in pre:
            by[season[t]].append(s[t] - b[0] - b[1] * t)
        return {t: v - fmean(by.get(season[t]) or [0.0]) for t, v in s.items()}

    def step(s: dict[int, float], at: int, lo: int, hi: int) -> Optional[tuple[float, float]]:
        """Level shift at a date, linear trend each side, Newey-West errors."""
        pts = [(t, s[t]) for t in range(lo, hi) if t in s]
        if sum(t < at for t, _ in pts) < 4 or sum(t >= at for t, _ in pts) < 4:
            return None
        x = [[1.0, float(t - at), float(t >= at), float((t - at) * (t >= at))] for t, _ in pts]
        k, y = 4, [v for _, v in pts]
        xx = [[sum(r[i] * r[j] for r in x) for j in range(k)] for i in range(k)]
        b = solve(xx, [sum(r[i] * v for r, v in zip(x, y)) for i in range(k)])
        inv = solve(xx, [0.0, 0.0, 1.0, 0.0])
        u = [sum(p * q for p, q in zip(inv, r)) * (v - sum(p * q for p, q in zip(b, r))) for r, v in zip(x, y)]
        lag = max(2, int(1.3 * len(u) ** 0.5) // 2)
        var = sum(e * e for e in u) + 2 * sum((1 - l / (lag + 1)) * sum(p * q for p, q in zip(u, u[l:])) for l in range(1, lag + 1))
        se = math.sqrt(max(var, 0) * len(u) / max(1, len(u) - k))
        return b[2], (b[2] / se if se > 1e-9 * max(abs(b[2]), 1e-9) else (0.0 if abs(b[2]) < 1e-9 else math.copysign(math.inf, b[2])))

    count = Counter(order[p] for p in period if p in order)
    feats = [(lab, series(v)) for _, lab, v in tab.features(others + controls)]
    if max(count.values()) > 1 and not a.outcome:
        rep.add("ok", "no --outcome given: the number of rows per period is taken as the outcome, and only its values before the change are used")
    elif max(count.values()) > 1:
        feats.append(("number of rows per period", {t: float(c) for t, c in count.items()}))
    if a.outcome and any(tab.missing(a.outcome)):
        feats.append((f"share of missing {a.outcome}", series([float(m) for m in tab.missing(a.outcome)])))
    moved, tested, near = 0, 0, []
    for lab, s in feats:
        sd = spread(s.values())
        r = step(deseason(s), start, 0, n) if sd else None
        if not r:
            continue
        tested += 1
        if t_p(r[1] / 1.4, n - 4) * len(feats) < ALPHA and abs(r[0]) > 0.5 * sd:  # 1.4: short-series errors are too small
            moved += 1
            rep.add("DECIDE", f"{lab} shifts by {r[0]:+.3g} ({r[0] / sd:+.1f} sd, t = {fmt(r[1])}) in the same period",
                    "something else changed at the date (another policy, a new definition, a different sample): with one series the two cannot be separated. If it is the number of units reporting, use the outcome per unit")
        elif t_p(r[1] / 1.4, n - 4) < 0.01 and abs(r[0]) > 0.3 * sd:
            near.append((abs(r[1]), f"{lab} by {r[0]:+.3g} (t = {fmt(r[1])})"))
    if near:
        rep.add("LIMIT", "smaller shifts in the same period: " + "; ".join(t for _, t in sorted(near, reverse=True)[:3]),
                "if one of them is a neighbouring category of the outcome (another offence, diagnosis or account), cases may only have been recorded elsewhere: analyse the sum of the two")
    if tested and not moved and not near:
        rep.add("ok", f"none of {tested} other series breaks at {label[start]}")
    if not a.outcome and max(count.values()) == 1:
        return
    whole = series(tab.must_num(a.outcome)) if a.outcome else {t: float(c) for t, c in count.items()}
    y = deseason({t: v for t, v in whole.items() if t < start})  # later outcomes are discarded here
    sd = spread(y.values())
    placebo = [(abs(r[1]), r, t) for t in range(4, start - 3) if (r := step(y, t, 0, start))]
    if placebo and sd:
        _, r, t = max(placebo, key=lambda z: z[0])
        if abs(r[1]) > 8 and t_p(r[1] / 1.4, start - 4) * len(placebo) < 0.01 and abs(r[0]) > sd:
            rep.add("LIMIT", f"the outcome already breaks at {label[t]}, before the change ({r[0]:+.3g}, t = {r[1]:.1f})", "the series jumps without treatment: explain that break, or shorten the pre-period")
    tail = [t for t in sorted(y) if t >= start - 3]
    fit = [t for t in sorted(y) if t < start - 3]
    if len(fit) >= 8 and sd:
        b, _ = wls([[1.0, float(t)] for t in fit], [y[t] for t in fit])
        res = [y[t] - b[0] - b[1] * t for t in fit]
        z = [(y[t] - b[0] - b[1] * t) / (stdev(res) or 1e-12) for t in tail]
        if abs(fmean(z)) > 2.6 or abs(z[-1]) > 4.5:
            rep.add("DECIDE", f"the last {len(z)} periods before the change leave the earlier path (by {fmean(z):+.1f} residual sd; last one {z[-1]:+.1f})", "anticipation, or the change was a reaction to an unusual period and the series would have returned anyway")
    if per:
        if start < 2 * per or (n - start) % per:
            rep.add("LIMIT", f"{start} periods before and {n - start} after do not cover whole years evenly", "model the season (month or quarter terms), or the shift may be the calendar")


# ------------------------------------------------------------------ command line

UNSEEN = {
    "did": ["whether treatment was timed in response to where the outcome was heading", "whether a policy absent from the file started at the same time", "spillover onto comparison units"],
    "ddd": ["whether anything else hit the eligible group in treated places at the same time", "spillover from the eligible to the ineligible group"],
    "sc": ["another shock to the treated unit at the same date", "whether donors were affected by the treatment"],
    "rd": ["whether another rule uses the same cutoff", "who computes the score, and whether they know the cutoff", "whether the score was measured before treatment"],
    "iv": ["exclusion: whether the instrument reaches the outcome another way", "why the instrument is as good as random"],
    "observables": ["confounders not in the file", "whether each control was fixed before treatment"],
    "experiment": ["whether the assignment was carried out as recorded", "contact between treated and control units"],
    "its": ["any other change at the same date that is not in the file"],
}
NEED = {"did": ("unit", "time"), "ddd": ("unit", "time", "group"), "sc": ("unit", "time"), "rd": ("running", "cutoff", "treat"),
        "iv": ("treat", "instrument"), "observables": ("treat",), "experiment": ("treat",), "its": ("time",)}


def overview(tab: Table) -> str:
    lines = [f"{tab.n} rows, {len(tab.names)} columns. Rerun with --design and the roles below.", ""]
    for c in tab.names:
        vals = [v for v in tab.raw[c] if v.lower() not in MISSING]
        k, num = len(set(vals)), tab.num(c)
        known = [v for v in num if v is not None] if num else []
        what = (f"0/1, mean {fmean(known):.2f}" if known and set(known) <= {0.0, 1.0} else
                f"number {min(known):g} to {max(known):g}, {k} values" if known else
                f"text, {k} values: {', '.join(sorted(set(vals))[:4])}{' ...' if k > 4 else ''}")
        lines.append(f"  {c}: {what}" + (f", {1 - len(vals) / tab.n:.1%} missing" if len(vals) < tab.n else ""))
    lines += ["", "designs: " + "; ".join(f"{d} needs {', '.join('--' + r for r in NEED[d])}" for d in DESIGNS),
              "all: --outcome, --controls a,b, --cluster. Panels: --treat (0/1 by period), or an ever-treated flag plus --start, or --adopted COLUMN"]
    return "\n".join(lines)


def audit(argv: list[str]) -> dict[str, Any]:
    a = parser().parse_args(argv)
    split = lambda s: [c.strip() for c in s.split(",") if c.strip()] if s else []  # noqa: E731
    tab = Table(a.csv)
    if not a.design:
        return {"overview": overview(tab)}
    a.fe, a.instrument, controls = split(a.fe), split(a.instrument), split(a.controls)
    lacking = [r for r in NEED[a.design] if getattr(a, r) in (None, "", [])]
    if lacking:
        raise DataError(f"design '{a.design}' needs {', '.join('--' + r for r in lacking)}")
    roles = [a.outcome, a.unit, a.time, a.treat, a.adopted, a.running, a.group, *a.instrument]
    tab.need([*roles, a.cluster, *a.fe, *controls])
    taken = {r for r in roles if r} | set(split(a.ignore))
    twice = [c for c in controls if c in taken]
    rep = Report()
    if twice:
        rep.add("FATAL", f"{', '.join(twice)}: listed as a control and in another role", "a column plays one role")
        controls = [c for c in controls if c not in taken]
    others = [c for c in tab.names if c not in taken and c not in controls and not MADE.match(c)]
    copies = [c for c in others if same_order(tab, c, a.outcome)] if a.outcome and a.design != "rd" else []
    if copies:
        rep.add("ok", f"{', '.join(copies)}: the outcome in another form, left out")
        others = [c for c in others if c not in copies]
    hidden = [c for c in split(a.ignore) if c in tab.raw and c not in roles and not IDLIKE.search(c) and not (a.outcome and same_order(tab, c, a.outcome))]
    if hidden:
        rep.add("LIMIT", f"not tested, because --ignore names them: {', '.join(hidden)}", "problems often sit in the columns that look irrelevant: run again without --ignore")
    if a.design not in ("did", "ddd", "sc", "its"):
        others = [c for c in others if c not in a.fe and c != a.cluster]
    quality(tab, rep, [c for c in [*roles, *controls] if c], a.outcome)
    dated_after(a, rep, controls)
    run = {"did": panel_audit, "ddd": panel_audit, "sc": panel_audit, "rd": cutoff_audit, "iv": iv_audit,
           "observables": observables_audit, "experiment": observables_audit, "its": series_audit}[a.design]
    run(tab, a, rep, others, controls)
    rep.unseen = UNSEEN[a.design]
    return rep.result()


def same_order(tab: Table, c: str, outcome: Optional[str]) -> bool:
    """Is c a rescaled or logged copy of the outcome? Compares ranks."""
    v, y = tab.num(c), tab.num(outcome) if outcome else None
    if not v or not y or c == outcome:
        return False
    both = [(p, q) for p, q in zip(v, y) if p is not None and q is not None]
    if len(both) < 20 or len({p for p, _ in both}) < 10 or len({q for _, q in both}) < 10:
        return False

    def ranks(z: list[float]) -> list[float]:
        place: dict[float, float] = {}
        for i, a in enumerate(sorted(z)):
            place.setdefault(a, float(i))
        return center([place[a] for a in z])
    p, q = ranks([a for a, _ in both]), ranks([b for _, b in both])
    return sum(a * b for a, b in zip(p, q)) > 0.995 * math.sqrt(sum(a * a for a in p) * sum(b * b for b in q))


def finite(text: str) -> float:
    val = number(text)
    if val is None:
        raise argparse.ArgumentTypeError("needs a number")
    return val


def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Check a claimed research design against a CSV.", epilog="Without --design: lists the columns.")
    ap.add_argument("csv")
    ap.add_argument("--design", choices=DESIGNS)
    ap.add_argument("--outcome")
    ap.add_argument("--treat", help="treatment column: 0/1 by period, or an ever-treated flag together with --start")
    ap.add_argument("--start", help="first treated period as the user states it")
    ap.add_argument("--adopted", help="column with each unit's start period (blank or 0 = never)")
    ap.add_argument("--treated", help="name(s) of the treated unit(s) when no column marks them; together with --start")
    ap.add_argument("--unit")
    ap.add_argument("--time")
    ap.add_argument("--group", help="ddd: 0/1 column for the eligible group")
    ap.add_argument("--running")
    ap.add_argument("--cutoff", type=finite)
    ap.add_argument("--instrument", help="one column, or several separated by commas")
    ap.add_argument("--controls", help="planned controls, separated by commas")
    ap.add_argument("--fe", help="iv, observables, experiment: fixed effects, separated by commas")
    ap.add_argument("--cluster", help="column the user plans to cluster by")
    ap.add_argument("--ignore", help="rarely needed: columns not to test. Identifiers and other forms of the outcome are recognised without it")
    ap.add_argument("--json", action="store_true")
    return ap


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    try:
        out = audit(argv)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if "overview" in out:
        print(out["overview"])
        return 0
    if "--json" in argv:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(out["verdict"])
        for f in out["findings"]:
            print(f"\n[{f['level']}] {f['finding']}" + (f"\n    -> {f['then']}" if f["then"] else ""))
        print("\nNot visible in the data, ask or read up: " + "; ".join(out["not_visible_in_data"]) + ".")
    return 1 if any(f["level"] in ("FATAL", "DECIDE") for f in out["findings"]) else 0


if __name__ == "__main__":
    sys.exit(main())
