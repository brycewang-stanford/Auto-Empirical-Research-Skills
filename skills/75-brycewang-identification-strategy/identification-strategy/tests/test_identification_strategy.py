"""Tests for the identification-strategy scripts. Stdlib only.

python3 -m unittest discover -s <this folder> -p "test_*.py"
"""

import contextlib
import copy
import csv
import importlib.util
import io
import json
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


sd, pd_, cv = load("screen_designs"), load("profile_data"), load("check_variables")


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


if __name__ == "__main__":
    unittest.main()
