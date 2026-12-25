"""Tests for the identification-strategy scripts. Stdlib only.

python3 -m unittest discover -s <this folder> -p "test_*.py"
"""

import contextlib
import datetime
import copy
import csv
import importlib.util
import io
import json
import math
import random
import re
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, SKILL / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sd, pd_, cv, au = load("screen_designs"), load("profile_data"), load("check_variables"), load("audit")


def facts(**known):
    return sd.load_facts({"facts": known})


# A well-behaved DiD: every condition of the design settled in its favour.
GOOD_DID = dict(dated_policy=True, outcome_observed_before=True, clean_comparison_exists=True, selected_on_trend=False,
                concurrent_policy=False, n_pre_periods=6, n_treated_units=40, n_comparison_units=90, treatment_binary=True,
                absorbing=True, staggered=False, anticipation=False, spillover_to_comparison=False, composition_changes=False)
GOOD_RD = dict(cutoff_rule=True, running_variable_is_geographic=False, running_variable_observed=True,
               treatment_jumps_at_cutoff=True, cutoff_precisely_manipulable=False, other_rules_at_cutoff=False,
               enough_obs_near_cutoff=True)
NOTHING = {k: False for k, (typ, _) in sd.FACTS.items() if typ == "bool"}


def status(out, design):
    for key in ("candidates", "needs_facts", "unexplored", "ruled_out"):
        for r in out[key]:
            if r["id"] == design:
                return r["status"]
    return "not-applicable" if design in out["not_applicable"] else None


class Screen(unittest.TestCase):
    def test_no_facts_gives_no_design(self):
        out = sd.screen(facts())
        self.assertEqual(out["verdict"], "need-facts")
        self.assertEqual(out["candidates"], [])
        self.assertEqual(out["ask_next"][0]["fact"], "dated_policy")

    def test_no_variation_is_not_identified(self):
        out = sd.screen(facts(**NOTHING))
        self.assertEqual(out["verdict"], "not-identified")
        self.assertEqual(out["candidates"], [])

    def test_clean_designs_proceed(self):
        self.assertEqual(sd.screen(facts(**GOOD_DID))["verdict"], "proceed")
        out = sd.screen(facts(**GOOD_RD))
        self.assertEqual((out["verdict"], out["candidates"][0]["id"]), ("proceed", "rd"))

    def test_each_fatal_problem_rules_the_design_out(self):
        for fact, bad in (("selected_on_trend", True), ("concurrent_policy", True), ("clean_comparison_exists", False),
                          ("outcome_observed_before", False)):
            self.assertEqual(status(sd.screen(facts(**{**GOOD_DID, fact: bad})), "did"), "ruled-out", fact)
        for fact, bad in (("cutoff_precisely_manipulable", True), ("other_rules_at_cutoff", True),
                          ("treatment_jumps_at_cutoff", False)):
            self.assertEqual(status(sd.screen(facts(**{**GOOD_RD, fact: bad})), "rd"), "ruled-out", fact)

    def test_unknown_never_counts_as_fine(self):
        for fact in ("selected_on_trend", "concurrent_policy"):
            self.assertEqual(status(sd.screen(facts(**{**GOOD_DID, fact: None})), "did"), "needs-facts", fact)
        out = sd.screen(facts(**{**GOOD_DID, "spillover_to_comparison": None}))
        self.assertEqual(out["verdict"], "proceed-with-limits")

    def test_shared_cutoff_points_to_diff_in_disc(self):
        out = sd.screen(facts(**{**GOOD_RD, "other_rules_at_cutoff": True, "dated_policy": True, "outcome_observed_before": True}))
        self.assertEqual(out["candidates"][0]["id"], "diff-in-disc")

    def test_one_treated_unit_offers_synthetic_control(self):
        out = sd.screen(facts(**{**GOOD_DID, "n_treated_units": 1, "n_pre_periods": 20, "n_comparison_units": 30}))
        self.assertEqual(status(out, "synthetic-control"), "feasible")
        self.assertEqual(status(out, "did"), "feasible-with-limits")
        self.assertEqual(out["candidates"][0]["id"], "synthetic-control")

    def test_nationwide_policy_leaves_only_time_series_designs(self):
        out = sd.screen(facts(**{**NOTHING, "known_start_date": True, "outcome_observed_before": True, "n_pre_periods": 60}))
        self.assertEqual([c["id"] for c in out["candidates"]], ["interrupted-time-series"])
        self.assertEqual(out["verdict"], "proceed-with-limits")

    def test_nationwide_policy_with_uneven_exposure_reaches_dose_did(self):
        known = {**NOTHING, "known_start_date": True, "exposure_differs": True, "outcome_observed_before": True, "n_pre_periods": 6}
        out = sd.screen(facts(**known))
        self.assertEqual([c["id"] for c in out["candidates"]], ["dose-did"])
        self.assertEqual(out["verdict"], "proceed-with-limits")
        self.assertEqual(status(sd.screen(facts(**{**known, "concurrent_policy": True})), "dose-did"), "ruled-out")

    def test_asks_first_about_the_live_design(self):
        known = {k: v for k, v in GOOD_DID.items() if k not in ("selected_on_trend", "concurrent_policy", "anticipation")}
        ask = [q["fact"] for q in sd.screen(facts(**known))["ask_next"]]
        self.assertEqual(ask[:3], ["selected_on_trend", "concurrent_policy", "anticipation"])

    def test_nationwide_policy_asks_about_exposure_before_exotic_variation(self):
        out = sd.screen(facts(known_start_date=True, dated_policy=False, outcome_observed_before=True, n_pre_periods=6))
        self.assertEqual(out["ask_next"][0]["fact"], "exposure_differs")

    def test_untestable_designs_never_get_a_clean_verdict(self):
        out = sd.screen(facts(**{**NOTHING, "selection_drivers_observed": True, "overlap": True}))
        self.assertEqual(out["verdict"], "proceed-with-limits")

    def test_staggered_note(self):
        did = sd.screen(facts(**{**GOOD_DID, "staggered": True}))["candidates"][0]
        self.assertIn("already-treated", did["notes"][0])

    def test_bad_facts_are_rejected(self):
        for bad in ({"randomised": True}, {"randomized": "yes"}, {"n_pre_periods": True}, {"n_pre_periods": -1}, {"randomized": 1}):
            with self.assertRaises(sd.FactsError):
                facts(**bad)

    def test_every_condition_uses_a_declared_fact(self):
        used = {c[1] for d in sd.DESIGNS for c in d["conditions"]}
        self.assertEqual(used - set(sd.FACTS), set())
        self.assertEqual(set(sd.FACTS) - used, {"staggered"})  # decides the estimator, not the design


class Card(unittest.TestCase):
    def setUp(self):
        self.card = json.loads((SKILL / "assets/example_card.json").read_text(encoding="utf-8"))
        self.facts = sd.load_facts(json.loads((SKILL / "assets/example_facts.json").read_text(encoding="utf-8")))

    def test_example_is_valid(self):
        self.assertEqual(sd.check_card(self.card, self.facts), [])

    def problems(self, facts_=None, **change):
        return " ".join(sd.check_card({**copy.deepcopy(self.card), **change}, facts_ or self.facts))

    def test_problems_are_caught(self):
        self.assertIn("must be 'proceed-with-limits'", self.problems(verdict="proceed"))
        self.assertIn("rule out 'rd'", self.problems(design="rd"))
        self.assertIn("not one of", self.problems(design="psm-did"))
        self.assertIn("lacks if_fails", self.problems(diagnostics=[{"check": "a", "supports_if": "b"}]))
        self.assertIn("untestable", self.problems(untestable=""))
        self.assertIn("missing 'variables'", self.problems(variables=None))
        self.assertIn("measured after treatment", self.problems(variables={**self.card["variables"], "controls": {"exports_2015": "after"}}))
        self.assertIn("needs 'unit'", self.problems(variables={**self.card["variables"], "unit": None}))
        self.assertIn("unknown facts: concurrent_policy", self.problems({**self.facts, "concurrent_policy": None}))

    def test_a_card_that_stops_short_needs_less(self):
        short = {"question": "q", "design": "did", "verdict": "need-facts", "open_questions": ["who chose?"], "next_step": "ask"}
        self.assertEqual(sd.check_card(short, self.facts), [])
        self.assertIn("open_questions", " ".join(sd.check_card({**short, "open_questions": []}, self.facts)))
        self.assertIn("estimates_already_seen", self.problems(estimates_already_seen=None))

    def test_not_identified_card(self):
        self.assertIn("design 'none'", self.problems(verdict="not-identified"))
        self.assertEqual(self.problems(verdict="not-identified", design="none"), "")


def panel(starts, periods=range(2010, 2020), **extra):
    """starts: unit -> first treated year or None."""
    return [{"id": u, "year": str(t), "d": str(int(s is not None and t >= s)), **extra} for u, s in starts.items() for t in periods]


class ProfilePanel(unittest.TestCase):
    def run_(self, rows, **kw):
        return pd_.profile_panel(rows, "id", "year", "d", **kw)

    def test_cohorts(self):
        out = self.run_(panel({"a": 2013, "b": 2013, "c": 2016, "d": None, "e": 2010}))
        self.assertEqual([(c["first_treated"], c["units"]) for c in out["cohorts"]], [("2013", 2), ("2016", 1)])
        self.assertEqual((out["never_treated_units"], out["always_treated_units"]), (1, 1))
        f = out["facts"]
        self.assertEqual((f["staggered"], f["absorbing"], f["n_pre_periods"], f["n_treated_units"]), (True, True, 3, 3))

    def test_everyone_treated_at_once_has_no_comparison(self):
        f = self.run_(panel({"a": 2014, "b": 2014}))["facts"]
        self.assertFalse(f["dated_policy"] or f["clean_comparison_exists"])

    def test_claimed_start_is_checked_and_offenders_named(self):
        rows = panel({"a": 2014, "b": 2016, "old": 2010, "d": None})
        text = " ".join(self.run_(rows, claimed_start="2014")["conflicts"])
        self.assertIn("before the claimed start 2014: old", text)
        self.assertIn("after the claimed start 2014: b", text)
        self.assertEqual(self.run_(panel({"a": 2014, "d": None}), claimed_start="2014")["conflicts"], [])
        with self.assertRaises(pd_.DataError):
            self.run_(rows, claimed_start="1999")

    def test_outcome_is_checked_for_missingness_only(self):
        rows = panel({"a": 2014, "d": None}, y="not-a-number")  # would raise if a value were ever parsed
        self.assertTrue(self.run_(rows, outcome="y")["facts"]["outcome_observed_before"])
        for r in rows:
            if int(r["year"]) < 2014:
                r["y"] = "NA"
        out = self.run_(rows, outcome="y")
        self.assertFalse(out["facts"]["outcome_observed_before"])
        self.assertTrue(any("missing in 40.0%" in w for w in out["warnings"]))

    def test_no_never_treated_units(self):
        out = self.run_(panel({"a": 2013, "b": 2016}))
        self.assertTrue(out["facts"]["clean_comparison_exists"])
        self.assertTrue(any("only identified before 2016" in w for w in out["warnings"]))

    def test_switching_off_and_dose(self):
        rows = panel({"a": 2013, "b": None})
        rows[8]["d"] = "0"
        self.assertFalse(self.run_(rows)["facts"]["absorbing"])
        rows[5]["d"] = "0.4"
        self.assertFalse(self.run_(rows)["facts"]["treatment_binary"])

    def test_counts_clusters_not_rows(self):
        rows = [r for c in range(4) for r in panel({f"{c}-{i}": 2014 if c < 2 else None for i in range(25)}, city=str(c))]
        f = self.run_(rows, assigned_at="city")["facts"]
        self.assertEqual((f["n_treated_units"], f["n_comparison_units"]), (2, 2))

    def test_duplicates_and_missing_are_reported(self):
        rows = panel({"a": 2013, "b": None})
        rows += [dict(rows[0])] + [{"id": "a", "year": "2011", "d": "NA"}]
        text = " ".join(self.run_(rows)["warnings"])
        self.assertIn("1 duplicate", text)
        self.assertIn("1 row(s) dropped", text)


class ProfileCutoff(unittest.TestCase):
    def rows(self, n=4000, sort=0.0, comply=1.0, digits=6):
        rng, out = random.Random(7), []
        for _ in range(n):
            x = rng.uniform(40, 80)
            if 59 <= x < 60 and rng.random() < sort:
                x += 1
            out.append({"s": f"{x:.{digits}f}", "d": str(int(x >= 60 and rng.random() < comply))})
        return out

    def test_clean_sharp_design(self):
        out = pd_.profile_cutoff(self.rows(), "s", 60, "d")
        self.assertEqual(out["type"], "sharp")
        self.assertTrue(out["facts"]["treatment_jumps_at_cutoff"])
        self.assertGreater(out["count_check"]["p_value"], 0.05)

    def test_sorting_is_flagged(self):
        out = pd_.profile_cutoff(self.rows(sort=0.8), "s", 60, "d")
        self.assertLess(out["count_check"]["p_value"], 0.001)
        self.assertNotIn("cutoff_precisely_manipulable", out["facts"])  # a count is a clue, not a verdict

    def test_fuzzy_and_no_jump(self):
        self.assertEqual(pd_.profile_cutoff(self.rows(comply=0.6), "s", 60, "d")["type"], "fuzzy")
        self.assertFalse(pd_.profile_cutoff(self.rows(comply=0.0), "s", 60, "d")["facts"]["treatment_jumps_at_cutoff"])

    def test_coarse_score_skips_count_test(self):
        out = pd_.profile_cutoff(self.rows(digits=0), "s", 60, "d")
        self.assertIsNone(out["count_check"]["p_value"])

    def test_one_sided_data_is_an_error(self):
        with self.assertRaises(pd_.DataError):
            pd_.profile_cutoff(self.rows(), "s", 10, "d")


class EndToEnd(unittest.TestCase):
    def call(self, mod, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = mod.main([str(a) for a in argv])
        return code, out.getvalue(), err.getvalue()

    def test_claim_contradicted_by_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            data, fx = Path(tmp, "p.csv"), Path(tmp, "f.json")
            rows = panel({**{f"t{i}": 2013 + 2 * (i % 3) for i in range(12)}, **{f"c{i}": None for i in range(20)}})
            with data.open("w", newline="") as fh:
                w = csv.DictWriter(fh, rows[0])
                w.writeheader()
                w.writerows(rows)
            fx.write_text(json.dumps({"facts": {"staggered": False}}))
            args = (data, "--unit", "id", "--time", "year", "--treat", "d", "--facts", fx, "--write", fx)
            code, out, _ = self.call(pd_, *args)
            self.assertEqual(code, 3)
            self.assertIn("staggered", json.loads(out)["conflicts"][0])
            merged = json.loads(fx.read_text())["facts"]
            self.assertFalse(merged["staggered"])  # the claim is kept until a person resolves it
            self.assertEqual(merged["n_treated_units"], 12)
            self.assertEqual(self.call(sd, fx, "--json")[0], 0)

    def test_errors_exit_2(self):
        code, _, err = self.call(sd, SKILL / "no-such-file.json")
        self.assertEqual(code, 2)
        self.assertIn("error:", err)


def separated_by_paths(g, a, b, given):
    """Independent d-separation check: walk every simple path and apply the blocking rules to each."""
    given = set(given)

    def blocked(path):
        for x, m, y in zip(path, path[1:], path[2:]):
            collider = x in g.parents[m] and y in g.parents[m]
            if collider and not ({m} | g.descendants(m)) & given:
                return True
            if not collider and m in given:
                return True
        return False

    def walk(path):
        if path[-1] == b:
            return not blocked(path)
        near = [n for n in g.nodes if n in g.parents[path[-1]] or path[-1] in g.parents[n]]
        return any(walk(path + [n]) for n in near if n not in path)
    return not walk([a])


def spec(design="selection-on-observables", controls=(), graph=(), **more):
    return {"design": design, "treatment": "t", "outcome": "y", "controls": dict.fromkeys(controls, "before"), "graph": list(graph), **more}


class Variables(unittest.TestCase):
    CONFOUNDED = ["x -> t", "x -> y", "t -> m", "m -> y"]

    def problems(self, *a, data=None, **k):
        return " | ".join(cv.check(spec(*a, **k), data)["problems"])

    def test_separation_agrees_with_path_enumeration(self):
        rng = random.Random(7)
        for _ in range(250):
            nodes = "abcdef"
            edges = [f"{p} -> {q}" for i, p in enumerate(nodes) for q in nodes[i + 1:] if rng.random() < 0.4] + ["a -> b"]
            g = cv.Graph(edges)
            a, b, *rest = rng.sample(g.nodes, len(g.nodes))
            given = [n for n in rest if rng.random() < 0.4]
            self.assertEqual(g.open_path(a, b, given) is None, separated_by_paths(g, a, b, given), (edges, a, b, given))

    def test_adjustment_sets_match_brute_force(self):
        rng = random.Random(11)
        for _ in range(150):
            nodes = "abcdef"
            edges = [f"{p} -> {q}" for i, p in enumerate(nodes) for q in nodes[i + 1:] if rng.random() < 0.45] + ["c -> f"]
            g = cv.Graph(edges)
            back = g.without_effects_of(["c"])
            usable = {n for n in g.nodes if rng.random() < 0.7}
            pool = sorted(usable - g.descendants("c") - {"c", "f"})
            valid = [set(s) for k in range(len(pool) + 1) for s in cv.itertools.combinations(pool, k)
                     if separated_by_paths(back, "c", "f", s)]
            got = cv.adjustment_sets(g, "c", "f", usable, set())
            self.assertEqual(bool(got), bool(valid), edges)
            if valid:
                self.assertEqual(len(got[0]), min(map(len, valid)), edges)

    def test_open_back_door_and_bad_controls(self):
        self.assertIn("back door is open: t <- x -> y", self.problems(graph=self.CONFOUNDED, controls=["z"]))
        self.assertEqual(self.problems(graph=self.CONFOUNDED, controls=["x"]), "")
        self.assertIn("'m' is caused by t", self.problems(graph=self.CONFOUNDED, controls=["x", "m"]))
        hidden = self.problems(graph=["t <-> y", "x -> t"], controls=["x"])
        self.assertIn("more controls will not help", hidden)
        m_bias = ["a -> t", "a -> x", "b -> x", "b -> y", "t -> y"]
        self.assertIn("back door is open", self.problems(graph=m_bias, controls=["x"], unmeasured=["a", "b"]))

    def test_design_absorbs_what_it_differences_out(self):
        graph = ["city -> t", "city -> y", "t -> y"]
        did = dict(design="did", unit="city", time="year")
        self.assertEqual(self.problems(graph=graph, unmeasured=["city"], **did), "")
        self.assertIn("back door", self.problems(graph=graph + ["slump -> t", "slump -> y"], unmeasured=["city", "slump"], **did))
        self.assertEqual(self.problems("rd", graph=["s -> t", "s -> y", "t -> y"], running_variable="s", cutoff=60), "")

    def test_instruments(self):
        graph = ["z -> t", "t <-> y", "t -> y"]
        self.assertEqual(self.problems("iv", graph=graph, instrument="z"), "")
        self.assertIn("without going through t: z -> w -> y", self.problems("iv", graph=graph + ["z -> w", "w -> y"], instrument="z"))
        self.assertIn("not connected", self.problems("iv", graph=["z -> q", "t -> y"], instrument="z"))
        shared = graph + ["r -> z", "r -> y"]
        self.assertIn("z <- r -> y", self.problems("iv", graph=shared, instrument="z"))
        self.assertEqual(self.problems("iv", graph=shared, instrument="z", controls=["r"]), "")

    def test_structure(self):
        self.assertIn("needs 'instrument'", self.problems("iv"))
        self.assertIn("also a control", self.problems("iv", instrument="z", controls=["z"]))
        self.assertIn("used as treatment and instrument", self.problems("iv", instrument="t"))
        self.assertIn("needs a graph", self.problems(controls=["x"]))
        self.assertIn("settle whether", " ".join(cv.check({**spec("experiment"), "controls": {"x": "unknown"}})["problems"]))
        self.assertEqual(set(cv.NEEDS), {d["id"] for d in sd.DESIGNS})

    def test_bad_input_is_refused(self):
        for bad in (spec(graph=["a causes b"]), spec(graph=["t -> y", "y -> t"]), spec("psm"), {**spec(), "contols": {}},
                    {**spec(), "controls": ["x"]}, {**spec(), "controls": {"x": "yes"}}):
            with self.assertRaises(cv.SpecError):
                cv.check(bad)

    def test_data_checks(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "p.csv"
            with open(path, "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["id", "year", "t", "y", "fixed", "moving", "group", "const", "stray"])
                for i in range(6):
                    for yr in (2010, 2011, 2012):
                        on = int(i < 3 and yr > 2010)
                        w.writerow([i, yr, on, "secret", i, yr * i, "ab"[on], 1, 0])
            base = dict(design="did", unit="id", time="year", data=str(path))
            out = cv.check(spec("did", ["fixed", "moving"], unit="id", time="year"), str(path))
            self.assertEqual(out["problems"], [])
            notes = " ".join(out["notes"])
            self.assertIn("'fixed' never changes within a unit", notes)
            self.assertIn("'moving' changes over time", notes)
            self.assertIn("group, const, stray", notes)
            self.assertNotIn("secret", json.dumps(out))
            self.assertIn("one value per treatment group", self.problems(controls=["group"], **base))
            self.assertIn("does not vary", self.problems(controls=["const"], **base))
            self.assertIn("no column 'size'", self.problems(controls=["size"], **base))
            self.assertIn("not inside the range", self.problems("rd", running_variable="moving", cutoff=-5, data=str(path)))


class Documents(unittest.TestCase):
    def test_links_and_handoff_cover_every_design(self):
        for md in [SKILL / "SKILL.md", *(SKILL / "references").glob("*.md")]:
            for link in re.findall(r"\]\(([^)#]+)\)", md.read_text(encoding="utf-8")):
                if "://" not in link:
                    self.assertTrue((md.parent / link).exists(), f"{md.name}: {link}")
        handoff = (SKILL / "references/handoff.md").read_text(encoding="utf-8")
        self.assertIn(f"screens {len(sd.DESIGNS)} research designs", (SKILL / "SKILL.md").read_text(encoding="utf-8"))
        for d in sd.DESIGNS:
            self.assertIn(f"`{d['id']}`", handoff)
            self.assertTrue((SKILL / "references" / d["reference"]).exists())

    def test_handoff_paths_exist_in_the_repository(self):
        root = SKILL.parents[2]
        if not (root / "catalog/skills.json").exists():
            self.skipTest("installed outside the AERS repository")
        for path in set(re.findall(r"`(skills/[^`]+/)`", (SKILL / "references/handoff.md").read_text(encoding="utf-8"))):
            self.assertTrue((root / path).is_dir(), path)

    def test_template_lists_every_fact(self):
        t = json.loads((SKILL / "assets/facts_template.json").read_text(encoding="utf-8"))["facts"]
        self.assertEqual(list(t), list(sd.FACTS))


def make_panel(seed, flaw=None, units=60, periods=12, start=7):
    """Units with a random level, common trend, AR(1) noise and a true effect of 1.5."""
    r, rows = random.Random(seed), []
    for i in range(units):
        treated, level, e, w, far = i < 24, r.gauss(0, 2), 0.0, r.gauss(0, 1), r.uniform(0, 100)
        for t in range(periods):
            on = int(treated and t >= start)
            e, w = 0.5 * e + r.gauss(0, 1), 0.7 * w + r.gauss(0, 0.5)
            y = 10 + level + 0.3 * t + e + 1.5 * on
            y += 0.5 * t if flaw == "trend" and treated else 0
            y -= 4 if flaw == "dip" and treated and t == start - 1 else 0
            y += 3 if flaw == "spill" and not treated and t >= start and far < 30 else 0
            if flaw == "exit" and on and r.random() < 0.3:
                continue
            rows.append({"city": f"c{i}", "year": 2005 + t, "pilot": on, "ever": int(treated), "y": round(y, 3),
                         "gdp": round(w + (1.5 if flaw == "control" else 0) * on, 3), "km_to_pilot": round(far, 1),
                         "subsidy": on if flaw == "policy" else int(r.random() < 0.15), "province": i % 24 if flaw != "level" else i // 12})
    return rows


def scores(seed, flaw=None, n=3000):
    r, rows = random.Random(seed), []
    for i in range(n):
        s = min(100, max(0, r.gauss(55, 14)))
        if flaw == "sorting" and 56 <= s < 60 and r.random() < 0.5:
            s = 60 + 2 * r.random()
        over = int(s >= 60)
        got = over if flaw != "fuzzy" else int(r.random() < 0.1 + 0.6 * over)
        lost = flaw == "lost" and over and r.random() < 0.25
        rows.append({"score": round(s, 3), "funded": got, "y": "" if lost else round(0.05 * s + got + r.gauss(0, 1), 3),
                     "age": round(30 + 0.1 * s + r.gauss(0, 6) + (5 if flaw == "jump" else 0) * over, 2), "female": int(r.random() < 0.5)})
    return rows


def people(seed, flaw=None, n=3000):
    r, rows = random.Random(seed), []
    offer = [int(r.random() < 0.5) for _ in range(60)]
    for _ in range(n):
        c, able, age, female = r.randrange(60), r.gauss(0, 1), r.gauss(40, 9), int(r.random() < 0.5)
        z = offer[c] if flaw == "cluster" else int(r.random() < 0.5)
        push = {"weak": 0.03, "cluster": 0.4}.get(flaw, -0.6 if flaw == "defiers" and female else 0.9)
        d = int(-0.3 + push * z + 0.7 * able + r.gauss(0, 1) > 0)
        rows.append({"county": c, "offer": z, "college": d, "y": round(able + 0.5 * d + r.gauss(0, 1), 3), "age": round(age, 1),
                     "female": female, "income": round(r.gauss(0, 1) + (0.5 * z if flaw == "channel" else 0), 3)})
    return rows


def workers(seed, flaw=None, n=3000):
    r, rows = random.Random(seed), []
    for _ in range(n):
        age, prior = r.gauss(40, 9), r.gauss(0, 1)
        index = 0.05 * (age - 40) if flaw != "apart" else 0.6 * (age - 40)
        d = int(index + (0.8 * prior if flaw == "omitted" else 0) - 0.4 + r.gauss(0, 1.3) > 0)
        rows.append({"age": round(age, 1), "prior_wage": round(prior, 3), "trained": d, "y": round(0.05 * age + 0.6 * prior + d + r.gauss(0, 1), 3)})
    return rows


class Audit(unittest.TestCase):
    PANEL = ["--design", "did", "--unit", "city", "--time", "year", "--treat", "pilot", "--outcome", "y", "--controls", "gdp"]
    RD = ["--design", "rd", "--running", "score", "--cutoff", "60", "--treat", "funded", "--outcome", "y"]
    IV = ["--design", "iv", "--treat", "college", "--instrument", "offer", "--outcome", "y", "--controls", "age,female"]
    OBS = ["--design", "observables", "--treat", "trained", "--outcome", "y", "--controls", "age"]

    def run_on(self, rows, args):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "d.csv"
            with path.open("w", newline="") as fh:
                w = csv.DictWriter(fh, rows[0].keys())
                w.writeheader()
                w.writerows(rows)
            return au.audit([str(path), *args])

    def serious(self, rows, args):
        return " | ".join(f["finding"] for f in self.run_on(rows, args)["findings"] if f["level"] in ("FATAL", "DECIDE"))

    def test_sound_designs_raise_no_alarm(self):
        for make, args in ((make_panel, self.PANEL), (scores, self.RD), (people, self.IV), (workers, self.OBS)):
            alarms = [self.serious(make(seed), args) for seed in range(10)]
            self.assertLessEqual(sum(map(bool, alarms)), 2,  # a few chance alarms are expected at these thresholds
                                  (make.__name__, alarms))

    def test_planted_flaws_are_found(self):
        cases = ((make_panel, self.PANEL, {"trend": "pre-treatment trend", "dip": "just before treatment", "control": "gdp changes by",
                                      "policy": "'subsidy' is zero before treatment", "spill": "km_to_pilot", "exit": "observed outcome"}),
                 (scores, self.RD, {"sorting": "density", "jump": "age jumps", "lost": "missing outcomes"}),
                 (people, self.IV, {"weak": "first stage", "channel": "income", "defiers": "opposite sign"}),
                 (workers, self.OBS, {"omitted": "prior_wage", "apart": "propensity"}))
        for make, args, flaws in cases:
            for flaw, words in flaws.items():
                self.assertIn(words, self.serious(make(3, flaw), args), flaw)

    def test_treated_outcomes_are_never_used(self):
        rows = make_panel(1)
        changed = [{**r, "y": r["y"] + 1000 if r["pilot"] else r["y"]} for r in rows]
        self.assertEqual(self.run_on(rows, self.PANEL), self.run_on(changed, self.PANEL))
        for make, args in ((scores, self.RD), (people, self.IV)):  # here no outcome is used at all
            rows = make(1)
            self.assertEqual(self.run_on(rows, args), self.run_on([{**r, "y": 7} for r in rows], args))
        rows = workers(1)
        changed = [{**r, "y": r["y"] * 50 if r["trained"] else r["y"]} for r in rows]
        self.assertEqual(self.run_on(rows, self.OBS), self.run_on(changed, self.OBS))

    def test_claims_are_checked(self):
        ever = [*self.PANEL[:6], "--treat", "ever", "--outcome", "y"]
        with self.assertRaises(au.DataError):  # who is treated, but not when
            self.run_on(make_panel(1), ever)
        out = self.run_on(make_panel(1), [*ever, "--start", "2012"])
        self.assertIn("2012 (24)", json.dumps(out))
        self.assertIn("stated start is 2010", self.serious(make_panel(1), [*self.PANEL, "--start", "2010"]))

    def test_dates_in_names_and_columns(self):
        rows = [{"trained_2016": r["trained"], "size_2018": r["age"], "size_2014": r["age"], "y": r["y"]} for r in workers(1)]
        text = self.serious(rows, ["--design", "observables", "--treat", "trained_2016", "--outcome", "y", "--controls", "size_2018,size_2014"])
        self.assertIn("'size_2018' is, by its name, measured after", text)
        self.assertNotIn("'size_2014' is", text)
        rows = [{**r, "law_year": 2010 if r["ever"] else 2011 if r["city"] == "c50" else ""} for r in make_panel(1)]
        text = self.serious(rows, self.PANEL)
        self.assertIn("coded as never treated have a date in 'law_year'", text)
        self.assertIn("differs from the first treated period for 24 of 24", text)

    def test_assignment_level_is_found(self):
        rows = [{**r, "pilot": int(r["province"] < 2 and r["year"] >= 2012)} for r in make_panel(1, "level")]
        self.assertIn("only varies by 'province'", json.dumps(self.run_on(rows, self.PANEL)))
        self.assertIn("only varies by 'county'", json.dumps(self.run_on(people(1, "cluster"), self.IV)))

    def test_fuzzy_cutoff_is_a_limit_not_a_failure(self):
        out = self.run_on(scores(1, "fuzzy"), self.RD)
        self.assertTrue(any(f["level"] == "LIMIT" and "not sharp" in f["finding"] for f in out["findings"]))

    def test_time_series(self):
        def series(flaw):
            r = random.Random(2)
            return [{"month": f"{2013 + t // 12}-{t % 12 + 1:02d}", "y": round(50 + 0.1 * t + r.gauss(0, 1) + 3 * (t >= 36), 2),
                     "clinics": round(400 + r.gauss(0, 3) + (90 if flaw and t >= 36 else 0))} for t in range(72)]
        args = ["--design", "its", "--time", "month", "--start", "2016-01", "--outcome", "y"]
        self.assertEqual(self.serious(series(False), args), "")
        self.assertIn("clinics shifts", self.serious(series(True), args))

    def test_synthetic_control(self):
        def regions(level):
            r = random.Random(4)
            f = [0.0]
            for _ in range(24):
                f.append(0.9 * f[-1] + r.gauss(0, 1))
            return [{"region": f"r{j}", "year": 1990 + t, "law": int(j == 0 and t >= 17),
                     "y": round((level if j == 0 else 14 + j / 2) + f[t] + r.gauss(0, 0.2), 3)} for j in range(21) for t in range(25)]
        args = ["--design", "sc", "--unit", "region", "--time", "year", "--treat", "law", "--outcome", "y"]
        self.assertEqual(self.serious(regions(19), args), "")
        self.assertIn("above every donor", self.serious(regions(40), args))

    def test_leaving_before_the_start_is_not_being_untreated(self):
        r = random.Random(5)
        last = {f"c{i}": r.choice([2009, 2010, 2016]) if i < 24 else 2016 for i in range(60)}
        rows = [x for x in make_panel(1) if x["year"] <= last[x["city"]]]
        out = self.run_on(rows, self.PANEL)
        self.assertIn("unit(s) with 'ever' set leave the file before treatment starts", json.dumps(out))
        self.assertIn("observed outcome changes by -", self.serious(rows, self.PANEL))
        unmarked = [{k: v for k, v in x.items() if k != "ever"} for x in rows]
        self.assertIn("does not say whether they would have been treated", json.dumps(self.run_on(unmarked, self.PANEL)))

    def test_comparison_units_that_were_treated_too(self):
        rows = [{**x, "fee": x["pilot"] * 5 or (3 if x["city"] in ("c40", "c50") and x["year"] >= 2013 else 0)} for x in make_panel(1)]
        text = self.serious(rows, self.PANEL)
        self.assertIn("2 of 36 comparison units have it as well: c40 from 2013, c50 from 2013", text)

    def test_trends_that_cancel_across_cohorts(self):
        rows = []
        for x in make_panel(1, start=99):
            i = int(x["city"][1:])
            start = 2011 if i < 12 else 2013 if i < 24 else 9999
            tilt = 0.8 if i < 12 else -0.55 if i < 24 else 0
            rows.append({**x, "pilot": int(x["year"] >= start), "y": x["y"] + tilt * (x["year"] - 2005)})
        self.assertIn("another trend before treatment", self.serious(rows, self.PANEL))

    def test_negative_weights_of_two_way_fixed_effects(self):
        on = {("a", t): t >= 1 for t in range(4)} | {("b", t): t >= 3 for t in range(4)}
        pan = au.Panel([u for u, _ in on], [str(t) for _, t in on], [float(v) for v in on.values()], None)
        # By hand: D - unit mean - period mean + grand mean is .5-.25... for a in periods 1 to 3, b in period 3.
        want = [v - {"a": 0.75, "b": 0.25}[u] - {0: 0, 1: 0.5, 2: 0.5, 3: 1}[t] + 0.5 for (u, t), v in on.items() if v]
        self.assertAlmostEqual(au.negative_weights(pan), sum(w < -1e-9 for w in want) / len(want))
        self.assertGreater(au.negative_weights(pan), 0)

    def test_start_date_column_is_not_a_cluster(self):
        rows = [{**x, "start_year": 2012 + int(x["city"][1:]) % 4, "pilot": int(x["year"] >= 2012 + int(x["city"][1:]) % 4)} for x in make_panel(2)]
        self.assertNotIn("only varies by 'start_year'", json.dumps(self.run_on(rows, self.PANEL)))

    def test_repeated_cross_sections_are_explained(self):
        rows = [{**x, "person": i} for i, x in enumerate(make_panel(1))]
        with self.assertRaisesRegex(au.DataError, "repeated cross-sections"):
            self.run_on(rows, [*self.PANEL, "--unit", "person"])

    def test_controls_recorded_after_treatment(self):
        rows = [{**x, "loan_date": f"2016-0{1 + i % 9}-15" if x["trained"] else "", "survey_date": f"2017-0{1 + i % 5}-10"} for i, x in enumerate(workers(1))]
        self.assertIn("'survey_date' is later than 'loan_date' for 100%", self.serious(rows, self.OBS))

    def test_instrument_that_is_one_share(self):
        r = random.Random(3)
        rows = []
        for _ in range(500):
            steel, wood = r.random(), r.random()
            z = 30 * steel + 0.5 * wood
            rows.append({"sh_steel": round(steel, 4), "sh_wood": round(wood, 4), "z": round(z, 4), "imports": round(z + r.gauss(0, 5), 3), "y": 1})
        text = self.serious(rows, ["--design", "iv", "--treat", "imports", "--instrument", "z", "--outcome", "y"])
        self.assertIn("almost the same variable as 'sh_steel'", text)

    def test_same_loss_different_people(self):
        r = random.Random(6)
        rows = []
        for _ in range(3000):
            t, skill = int(r.random() < 0.5), r.gauss(0, 1)
            gone = r.random() < (0.35 if (skill > 0) == bool(t) else 0.02)
            rows.append({"arm": t, "skill": round(skill, 3), "y": "" if gone else round(skill, 3)})
        self.assertIn("not of the same people", self.serious(rows, ["--design", "experiment", "--treat", "arm", "--outcome", "y"]))

    def test_identifier_that_now_names_another_unit(self):
        def firms(relinked):
            r = random.Random(4)
            born = {f"c{i}": (r.randint(1980, 2004), r.randint(1980, 2004)) for i in range(60)}
            return [{**x, "founded": born[x["city"]][int(relinked and x["pilot"] and int(x["city"][1:]) % 2)]} for x in make_panel(1)]
        self.assertEqual(self.serious(firms(False), self.PANEL), "")
        self.assertIn("'founded' is fixed in 48 units but changes in 12", self.serious(firms(True), self.PANEL))

    def test_distance_is_computed_from_coordinates(self):
        def places(flaw):
            r = random.Random(8)
            where = {f"c{i}": (30 + r.random() * 6, 110 + r.random() * 6) for i in range(60)}
            near = {c: min((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 for d, q in where.items() if int(d[1:]) < 24) ** 0.5 < 0.6 for c, p in where.items()}
            return [{**{k: v for k, v in x.items() if k != "km_to_pilot"}, "lat": where[x["city"]][0], "lon": where[x["city"]][1],
                     "y": x["y"] + 3 * (flaw and near[x["city"]] and int(x["city"][1:]) >= 24 and x["year"] >= 2012)} for x in make_panel(1)]
        self.assertEqual(self.serious(places(False), self.PANEL), "")
        self.assertIn("from the coordinates", self.serious(places(True), self.PANEL))

    def test_treated_unit_can_be_named(self):
        rows = [{k: v for k, v in x.items() if k not in ("pilot", "ever")} for x in make_panel(1)]
        by_name = [*self.PANEL[:6], "--outcome", "y", "--treated", ",".join(f"c{i}" for i in range(24)), "--start", "2012"]
        self.assertIn("2012 (24)", json.dumps(self.run_on(rows, by_name)))
        self.assertNotIn("subsidy", self.serious([{**x, "subsidy": y["pilot"]} for x, y in zip(rows, make_panel(1))], by_name))
        with self.assertRaisesRegex(au.DataError, "--treated"):
            self.run_on(rows, [*by_name[:-4], "--treated", "nowhere", "--start", "2012"])

    def test_round_scores(self):
        def reported(other_people):
            r = random.Random(9)
            rows = []
            for _ in range(5000):
                v, poor = round(r.uniform(2000, 5000)), int(r.random() < 0.3)
                if r.random() < (0.05 + 0.6 * poor if other_people else 0.25):
                    v = 500 * round(v / 500)
                rows.append({"income": v, "poor": poor, "aid": int(v <= 3500), "y": round(r.gauss(0, 1), 3)})
            return rows
        args = ["--design", "rd", "--running", "income", "--cutoff", "3500", "--treat", "aid", "--outcome", "y"]
        out = self.run_on(reported(False), args)
        self.assertEqual(self.serious(reported(False), args), "")
        self.assertIn("multiples of 500", json.dumps(out))
        self.assertIn("round scores are different people: poor", self.serious(reported(True), args))

    def test_cutoff_in_a_panel(self):
        def villages(old_gap):
            r = random.Random(11)
            rows = []
            for i in range(1500):
                s, a = round(r.uniform(20, 100), 2), r.gauss(0, 1)
                rows += [{"village": f"v{i}", "year": 2008 + t, "score": s, "funded": int(s >= 60 and t >= 4),
                          "y": round(a + 0.02 * s + r.gauss(0, 0.5) + old_gap * (s >= 60) + (s >= 60 and t >= 4), 3)} for t in range(8)]
            return rows
        out = self.run_on(villages(0), self.RD)
        self.assertEqual(self.serious(villages(0), self.RD), "")
        self.assertIn("score is fixed within 1500 units", json.dumps(out))
        self.assertIn("already jumps by", self.serious(villages(1.5), self.RD))

    def test_decision_makers_as_instrument(self):
        def cases(flip):
            r = random.Random(12)
            strict = {f"j{k}": r.uniform(-0.25, 0.25) for k in range(40)}
            rows = []
            for _ in range(8000):
                j, drug = r.choice(list(strict)), int(r.random() < 0.35)
                lean = -strict[j] if flip and drug else strict[j]
                rows.append({"judge_id": j, "drug": drug, "age": r.randint(18, 60), "jail": int(r.random() < 0.5 + lean), "y": int(r.random() < 0.4)})
            return rows
        args = ["--design", "iv", "--treat", "jail", "--instrument", "judge_id", "--outcome", "y"]
        self.assertEqual(self.serious(cases(False), args), "")
        self.assertIn("opposite sign in a subgroup: drug", self.serious(cases(True), args))

    def test_instrument_where_it_cannot_work(self):
        def counties(direct):
            r = random.Random(13)
            rows = []
            for _ in range(4000):
                wet, rain = r.random(), r.gauss(0, 1)
                income = 10 + (0 if wet > 0.7 else 2) * rain + r.gauss(0, 2)
                rows.append({"irrigated": round(wet, 3), "rain": round(rain, 3), "income": round(income, 3),
                             "crime": round(5 - 1.0 * income + direct * rain + r.gauss(0, 1), 3)})
            return rows
        args = ["--design", "iv", "--treat", "income", "--instrument", "rain", "--outcome", "crime"]
        self.assertNotIn("moves the outcome", self.serious(counties(0), args))
        self.assertIn("yet it moves the outcome", self.serious(counties(-0.4), args))

    def test_records_that_arrive_late(self):
        def claims(end):
            r, day0 = random.Random(14), datetime.date(2019, 1, 1)
            rows = []
            for _ in range(20000):
                d = r.randrange(5 * 365)
                paid = d + int(r.expovariate(1 / 80))
                if paid <= end:
                    rows.append({"service": day0 + datetime.timedelta(d), "paid": day0 + datetime.timedelta(paid), "amount": round(r.gauss(100, 5), 1)})
            return rows
        args = ["--design", "its", "--time", "service", "--start", "2022-06-01"]
        self.assertIn("are incomplete", self.serious(claims(5 * 365), args))
        self.assertNotIn("are incomplete", self.serious(claims(9 * 365), args))

    def test_test_date_after_the_start_for_the_treated_only(self):
        def trainees(late):
            r = random.Random(15)
            return [{**x, "index_date": f"2016-{r.randint(4, 6):02d}-10",
                     "test_date": f"2016-{r.randint(7, 9) if late and x['trained'] and r.random() < 0.6 else r.randint(1, 3):02d}-10"} for x in workers(1)]
        self.assertEqual(self.serious(trainees(False), self.OBS), "")
        self.assertIn("'test_date' is later than 'index_date'", self.serious(trainees(True), self.OBS))

    def test_ineligible_group_moves_in_one_part_only(self):
        def cells(flaw):
            r = random.Random(16)
            rows = []
            for i in range(40):
                a = r.gauss(0, 1)
                for t in range(12):
                    for mother in (0, 1):
                        for age in ("18-24", "25-34", "35-44"):
                            hit = flaw and not mother and age == "18-24" and i < 16 and t >= 6
                            rows.append({"state": f"s{i}", "year": 2005 + t, "aid": int(i < 16 and t >= 6), "mother": mother, "age_group": age,
                                         "y": round(a + 0.1 * t + mother + r.gauss(0, 0.4) - 1.5 * bool(hit), 3)})
            return rows
        args = ["--design", "ddd", "--unit", "state", "--time", "year", "--treat", "aid", "--group", "mother", "--outcome", "y"]
        self.assertEqual(self.serious(cells(False), args), "")
        self.assertIn("only where age_group = 18-24", self.serious(cells(True), args))

    def test_filled_in_or_rescaled_outcomes(self):
        def panel(kind):
            rows = make_panel(1)
            path = {}
            for x in rows:
                path.setdefault(x["city"], {})[x["year"]] = x
            for c, at in path.items():
                i, last = int(c[1:]), max(at)
                for y, x in at.items():
                    if kind == "carried" and i >= 24 and i % 2 and y >= 2013:
                        x["y"] = at[2012]["y"]
                    elif kind == "interpolated" and i % 2 and (k := (y - min(at)) % 3) and y - k + 3 <= last:
                        lo, hi = at[y - k]["y"], at[y - k + 3]["y"]
                        x["y"] = round(lo + (hi - lo) * k / 3, 4)
                    elif kind == "rescaled" and i >= 48 and y >= 2012:
                        x["y"] = round(x["y"] / 10, 4)
            return rows
        self.assertEqual(self.serious(panel(""), self.PANEL), "")
        self.assertIn("repeat the value of the period before", self.serious(panel("carried"), self.PANEL))
        self.assertIn("straight line", self.serious(panel("interpolated"), self.PANEL))
        self.assertIn("in 12 unit(s) while untreated", self.serious(panel("rescaled"), self.PANEL))
        cap = sorted(x["y"] for x in make_panel(1))[570]
        out = self.run_on([{**x, "y": min(cap, x["y"])} for x in make_panel(1)], self.PANEL)
        self.assertIn("it was cut off there", json.dumps(out))
        self.assertNotIn("filled in", json.dumps(out))

    def test_rows_multiplied_by_a_merge(self):
        rows = workers(1)
        self.assertIn("repeat another row in every column", self.serious(rows + rows[:100], self.OBS))

    def test_odds_and_interference_in_a_trial(self):
        def trial(odds, reach):
            r = random.Random(17)
            rows = []
            for v in range(100):
                p, base = (r.choice([0.2, 0.8]) if odds else 0.5), r.gauss(0, 0.3)
                rows += [{"village": f"v{v}", "arm": (t := int(r.random() < p)), "age": r.randint(18, 60),
                          "y": round(base + t + reach * p * (1 - t) + r.gauss(0, 1), 3)} for _ in range(30)]
            return rows
        args = ["--design", "experiment", "--treat", "arm", "--outcome", "y"]
        self.assertEqual(self.serious(trial(False, 0), args), "")
        text = self.serious(trial(True, 1.5), args)
        self.assertIn("not equally likely across 'village'", text)
        self.assertIn("go with the share assigned in their 'village'", text)
        self.assertNotIn("not equally likely", self.serious(trial(True, 0), [*args, "--fe", "village"]))

    def test_instrument_that_works_in_one_year(self):
        r = random.Random(18)
        rows = []
        for _ in range(4000):
            year, z = r.choice([2010, 2011, 2012, 2013]), int(r.random() < 0.5)
            rows.append({"year": year, "offer": z, "college": int(r.random() < 0.3 + 0.5 * z * (year == 2010)), "age": r.randint(18, 30),
                         "female": r.randrange(2), "y": round(r.gauss(0, 1), 3)})
        self.assertIn("only where year is 2010", json.dumps(self.run_on(rows, self.IV)))

    def test_opposite_trends_within_groups(self):
        def towns(tilt):
            return [{**x, "coastal": (c := int(x["city"][1:]) % 2), "y": round(x["y"] + (tilt if c else -tilt) * (x["year"] - 2005) * (int(x["city"][1:]) < 24), 3)}
                    for x in make_panel(1)]
        self.assertEqual(self.serious(towns(0), self.PANEL), "")
        self.assertIn("within some groups, which the average hides", self.serious(towns(0.6), self.PANEL))

    def test_same_growth_from_different_levels(self):
        r = random.Random(19)
        rows = []
        for i in range(80):
            level = r.uniform(80, 100) if i < 30 else r.uniform(40, 60)
            rows += [{"city": f"c{i}", "year": 2005 + t, "pilot": int(i < 30 and t >= 7), "income": round(level * 1.08 ** t * (1 + r.gauss(0, 0.01)), 3)} for t in range(12)]
        args = [*self.PANEL[:8], "--outcome", "income"]
        self.assertEqual(self.serious(rows, args), "")
        self.assertIn("estimate in logs", json.dumps(self.run_on(rows, args)))

    def test_joining_late_is_not_attrition(self):
        rows = [x for x in make_panel(1) if int(x["city"][1:]) < 40 or x["year"] >= 2009]
        self.assertEqual(self.serious(rows, self.PANEL), "")

    def test_donor_that_goes_its_own_way(self):
        def regions(shock):
            r = random.Random(20)
            trend = [0.0]
            for _ in range(24):
                trend.append(trend[-1] + r.gauss(0.03, 0.02))
            rows = []
            for j in range(20):
                base = 10 + 0.02 * (j - 1) if j else 10.0
                for t in range(25):
                    late = shock and j == 1 and t >= 17
                    rows.append({"region": f"r{j}", "year": 1990 + t, "tax": int(j == 0 and t >= 17), "mining": round(10 + r.gauss(0, 0.3) - 8 * late, 2),
                                 "y": round(math.exp(base + trend[t] * (1 if j < 2 else 0.5 + j / 10) + r.gauss(0, 0.004) - 0.03 * (t - 16) * late), 2)})
            return rows
        args = ["--design", "sc", "--unit", "region", "--time", "year", "--treat", "tax", "--outcome", "y"]
        self.assertEqual(self.serious(regions(False), args), "")
        self.assertIn("donor r1", self.serious(regions(True), args))

    def test_sorting_in_one_channel(self):
        def firms(flaw):
            r = random.Random(21)
            rows = []
            for _ in range(6000):
                s, city = round(r.uniform(40, 80), 2), int(r.random() < 0.15)
                rows.append({"score": s, "channel": "city" if city else "province", "funded": int(s >= 60),
                             "sales_before": round(r.gauss(0, 1) + 0.9 * (flaw and city and 60 <= s < 68), 3), "y": 0})
            return rows
        self.assertEqual(self.serious(firms(False), self.RD), "")
        self.assertIn("channel = city", self.serious(firms(True), self.RD))

    def test_neighbouring_category(self):
        r = random.Random(22)
        rows = [{"month": f"{2012 + t // 12}-{t % 12 + 1:02d}", "burglary": round(700 + r.gauss(0, 20)), "other_theft": round(2800 + r.gauss(0, 40) + 60 * (t >= 60))} for t in range(108)]
        self.assertIn("other_theft", json.dumps([f for f in self.run_on(rows, ["--design", "its", "--time", "month", "--start", "2017-01", "--outcome", "burglary"])["findings"] if f["level"] != "ok"]))

    def test_comparison_units_with_their_own_shock(self):
        def cities(hit):
            return [{**x, "y": x["y"] - 9 * (x["city"] in hit and x["year"] >= 2012)} for x in make_panel(1)]
        self.assertEqual(self.serious(cities(()), self.PANEL), "")
        self.assertIn("4 of 36 comparison units shift by", self.serious(cities(("c30", "c36", "c42", "c48")), self.PANEL))

    def test_trials_that_fail_in_the_field(self):
        def trial(kind=""):
            r = random.Random(23)
            rows = []
            for _ in range(4000):
                site, t = r.randrange(8), int(r.random() < 0.5)
                before = r.gauss(0, 1) + 0.6 * t * (kind == "site" and site == 3)
                rows.append({"site": f"S{site}", "arm": t, "before": round(before, 3),
                             "interviewer": f"E{r.randrange(5) + 5 * t if kind == 'people' else r.randrange(10)}",
                             "endline": datetime.date(2019, 5, 1) + datetime.timedelta(r.randrange(20) + 45 * t * (kind == "late")),
                             "y": round(before + r.gauss(0, 1), 3)})
            return rows
        args = ["--design", "experiment", "--treat", "arm", "--outcome", "y"]
        self.assertEqual(self.serious(trial(), args), "")
        for kind, words in (("site", "before where site = S3"), ("people", "not measured by the same people"), ("late", "days later for the assigned")):
            self.assertIn(words, self.serious(trial(kind), args))

    def test_overlap_that_fails_in_one_group(self):
        def people_(flaw):
            r = random.Random(24)
            rows = []
            for _ in range(5000):
                rural, size = int(r.random() < 0.2), r.gauss(0, 1)
                p = (0.98 if size > 0 else 0.02) if flaw and rural else 0.4
                rows.append({"rural": rural, "size": round(size, 3), "trained": int(r.random() < p), "y": round(size + r.gauss(0, 1), 3)})
            return rows
        args = ["--design", "observables", "--treat", "trained", "--outcome", "y", "--controls", "size,rural"]
        self.assertEqual(self.serious(people_(False), args), "")
        self.assertIn("hardly overlap", self.serious(people_(True), args))

    def test_missing_periods(self):
        r = random.Random(25)
        rows = [{"month": f"{2010 + t // 12}-{t % 12 + 1:02d}", "y": round(r.gauss(100, 3), 1)} for t in range(96) if t not in (50, 51, 52)]
        self.assertIn("3 between 2014-02 and 2014-06", json.dumps(self.run_on(rows, ["--design", "its", "--time", "month", "--start", "2015-01", "--outcome", "y"])))

    def test_scores_with_one_decimal(self):
        r = random.Random(26)
        rows = [{"score": round(r.gauss(40, 9), 1), "y": round(r.gauss(0, 1), 3)} for _ in range(9000)]
        rows = [{**x, "funded": int(x["score"] >= 40)} for x in rows]
        args = ["--design", "rd", "--running", "score", "--cutoff", "40", "--treat", "funded", "--outcome", "y"]
        self.assertNotIn("density", self.serious(rows, args))

    def test_cutoff_that_pushes_some_groups_out(self):
        r = random.Random(27)
        rows = []
        for _ in range(8000):
            s, remote = r.uniform(20, 60), int(r.random() < 0.4)
            p = (0.6 - 0.35 * (s >= 40)) if remote else (0.2 + 0.4 * (s >= 40))
            rows.append({"score": round(s, 2), "remote": remote, "got": int(r.random() < p), "y": round(r.gauss(0, 1), 3)})
        self.assertIn("opposite directions across 'remote'", self.serious(rows, ["--design", "rd", "--running", "score", "--cutoff", "40", "--treat", "got", "--outcome", "y"]))

    def test_sorting_in_one_of_many_offices(self):
        def firms(flaw):
            r = random.Random(28)
            rows = []
            for _ in range(7000):
                size, office = r.gauss(0, 1), r.randrange(7)
                s = 55 + 4 * size + r.gauss(0, 10)
                if flaw and office == 4 and 54 <= s < 60 and size > 0:
                    s = 60 + 3 * r.random()
                rows.append({"score": round(s, 1), "office": office + 1, "funded": int(round(s, 1) >= 60), "sales": round(math.exp(6 + size), 1), "y": 0})
            return rows
        self.assertEqual(self.serious(firms(False), self.RD), "")
        text = self.serious(firms(True), self.RD)
        self.assertIn("office = 5", text)
        self.assertNotIn("office = 2", text)

    def test_ignored_columns_are_named(self):
        args = [*self.PANEL, "--ignore", "subsidy,city"]
        out = json.dumps(self.run_on(make_panel(1, "policy"), args))
        self.assertIn("because --ignore names them: subsidy\"", out)

    def test_outcome_in_another_form_is_not_a_covariate(self):
        rows = [{**x, "log_y": round(math.log(x["y"] + 50), 5)} for x in make_panel(1)]
        self.assertNotIn("log_y", self.serious(rows, self.PANEL))

    def test_cluster_above_the_level_of_the_lottery(self):
        r = random.Random(29)
        rows = [{"branch": r.randrange(5), "arm": int(r.random() < 0.5), "before": round(r.gauss(0, 1), 3), "y": round(r.gauss(0, 1), 3)} for _ in range(3000)]
        out = self.run_on([{**x, "before": round(x["before"] + 0.3 * x["arm"], 3)} for x in rows],
                          ["--design", "experiment", "--treat", "arm", "--outcome", "y", "--cluster", "branch"])
        self.assertIn("before", " ".join(f["finding"] for f in out["findings"] if f["level"] in ("FATAL", "DECIDE")))
        self.assertTrue(any(f["level"] == "LIMIT" and "branch" in f["finding"] for f in out["findings"]))

    def sales(self, flaw):
        """House sales with a day each; near and far homes share a tract, and one tract sells nothing near in the first quarter after the start."""
        r = random.Random(30)
        rows = []
        for _ in range(9000):
            day, tract, near = datetime.date(2012, 1, 1) + datetime.timedelta(r.randrange(8 * 365)), r.randrange(30), int(r.random() < 0.4)
            late = day >= datetime.date(2016, 4, 1)
            if tract == 3 and near and late and day < datetime.date(2016, 7, 1):
                continue
            rows.append({"day": day, "tract": tract, "near": near, "built": round(r.gauss(1975, 10) + 15 * (flaw and near and late)), "price": round(100 + tract + r.gauss(0, 5), 2)})
        return rows

    def test_daily_sales_become_cells_by_quarter(self):
        args = ["--design", "did", "--unit", "tract", "--time", "day", "--treat", "near", "--start", "2016-04-01", "--outcome", "price"]
        out = self.run_on(self.sales(False), args)
        self.assertEqual(self.serious(self.sales(False), args), "")
        self.assertIn("2016Q2 (30)", json.dumps(out))
        self.assertNotIn("staggered", json.dumps(out))
        self.assertIn("built changes by", self.serious(self.sales(True), args))

    def test_units_seen_once_or_twice(self):
        rows = [{**x, "parcel": i // 2} for i, x in enumerate(self.sales(False))]
        with self.assertRaisesRegex(au.DataError, "times on average"):
            self.run_on(rows, ["--design", "did", "--unit", "parcel", "--time", "day", "--treat", "near", "--start", "2016-04-01", "--outcome", "price"])

    def test_fixed_trait_listed_as_a_control_still_drives_trends(self):
        r = random.Random(31)
        mining = {f"c{i}": round((0.6 if i < 24 else 0.3) + r.gauss(0, 0.12), 3) for i in range(60)}
        rows = [{**x, "mining": mining[x["city"]], "y": round(x["y"] + 2.5 * mining[x["city"]] * (x["year"] - 2005), 3)} for x in make_panel(1)]
        self.assertIn("evolve differently by mining", self.serious(rows, [*self.PANEL[:-1], "gdp,mining"]))

    def test_periods_sort_by_date(self):
        for given in (["Q42010", "Q12011", "Q22011"], ["2010-11", "2010-12", "2011-01"], ["Dec 2010", "Jan 2011", "Apr 2011"],
                      ["9/2010", "10/2010", "1/2011"], ["2010年9月", "2010年10月"], ["1998", "1998.5", "2001"], ["2010Q4", "2011Q1"],
                      ["2010m9", "2010m10"], ["2010-1-9", "2010-1-10"]):
            order = pd_.time_order(set(given))
            self.assertEqual(sorted(given, key=order.get), given)

    def test_command_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "d.csv"
            path.write_text("a,b\n1,x\n2,y\n", encoding="utf-8")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
                self.assertEqual(au.main([str(path)]), 0)
                self.assertEqual(au.main([str(path), "--design", "rd"]), 2)
                self.assertEqual(au.main([str(path), "--design", "observables", "--treat", "zzz"]), 2)
            self.assertIn("2 rows", buf.getvalue())
            self.assertIn("not in the file", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
