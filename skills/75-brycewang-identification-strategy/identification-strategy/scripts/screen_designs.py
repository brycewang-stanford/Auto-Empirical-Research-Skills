#!/usr/bin/env python3
"""Screen research designs against the facts of a study.

Input is a facts file (see ``assets/facts_template.json``): what is known about
how treatment was assigned, what the data cover, and which threats are live.
``null`` means "not known yet". For each design the screen checks

- ``gate``  conditions: does this kind of variation exist at all?
- ``fatal`` conditions: without this the design does not identify the effect;
- ``limit`` conditions: the design survives, with a cost that must be reported.

It never says an effect *is* identified. It rules designs out, names the facts
that are still missing (most decision-relevant first), and returns a verdict:
``proceed`` | ``proceed-with-limits`` | ``need-facts`` | ``not-identified``.
Numeric thresholds are rules of thumb, and are labelled as such.

    python3 screen_designs.py facts.json              # readable report
    python3 screen_designs.py facts.json --json       # for a router / next skill
    python3 screen_designs.py facts.json --card card.json   # validate a finished card
    python3 screen_designs.py --questions             # every fact and its question

Stdlib only, Python 3.9+. Exit codes: 0 ok, 1 card problems, 2 bad input.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_variables  # noqa: E402  (sibling script)

# fact -> (type, question to ask the researcher)
FACTS: dict[str, tuple[str, str]] = {
    # --- how treatment was assigned
    "randomized": ("bool", "Was treatment itself assigned by a lottery or experiment?"),
    "offer_randomized": ("bool", "Was an offer or encouragement randomized, with take-up left to the unit?"),
    "cutoff_rule": ("bool", "Does crossing a written cutoff on a score, age, size or border (not a calendar date) change who is treated?"),
    "running_variable_observed": ("bool", "Do you observe the exact variable the cutoff applies to, on both sides?"),
    "treatment_jumps_at_cutoff": ("bool", "Does the treatment rate actually jump at the cutoff in your data?"),
    "cutoff_precisely_manipulable": ("bool", "Could units place themselves just on the favourable side of the cutoff?"),
    "other_rules_at_cutoff": ("bool", "Does anything outside the treatment as you defined it (another policy, tax, jurisdiction) also change at that cutoff?"),
    "enough_obs_near_cutoff": ("bool", "Are there enough observations close to the cutoff on both sides?"),
    "running_variable_is_geographic": ("bool", "Is the cutoff a geographic or administrative border?"),
    "kink_rule": ("bool", "Does a formula change slope (not level) at a known point, e.g. a benefit cap?"),
    "known_start_date": ("bool", "Is there a known date on which treatment started, even if it started for everyone?"),
    "dated_policy": ("bool", "After a known date, do some units (or birth cohorts) become treated while others do not, at least for a while?"),
    "exposure_differs": ("bool", "Did the policy bite much harder on some units than others, through something fixed before it started?"),
    "within_unit_unaffected_group": ("bool", "Inside treated units, is there a group the policy could not affect?"),
    "instrument_exists": ("bool", "Is there a variable that shifts treatment for reasons unrelated to the outcome?"),
    "instrument_shifts_treatment": ("bool", "Does that variable (or offer) visibly move treatment in your data?"),
    "instrument_as_good_as_random": ("bool", "Is the instrument unrelated to other determinants of the outcome, by design or argument?"),
    "instrument_exclusion_defensible": ("bool", "Can you argue the instrument affects the outcome only through this treatment?"),
    "shift_share_exposure": ("bool", "Is treatment (or the instrument) built from common shocks times unit-specific shares?"),
    "shift_share_source_exogenous": ("bool", "Can you defend either the initial shares or many independent shocks as exogenous?"),
    "selection_drivers_observed": ("bool", "Do you measure, before treatment, everything that plausibly drives both treatment and outcome?"),
    "overlap": ("bool", "Do treated units have comparable untreated units at every relevant covariate value?"),
    # --- what the data cover
    "outcome_observed_before": ("bool", "Is the outcome observed before treatment for treated and comparison units?"),
    "high_frequency_outcome": ("bool", "Is the outcome measured often (daily or weekly) around that date?"),
    "n_pre_periods": ("number", "How many pre-treatment periods do the treated units have?"),
    "n_treated_units": ("number", "How many units are ever treated (at the level where treatment is assigned)?"),
    "n_comparison_units": ("number", "How many units are available as untreated comparisons?"),
    "clean_comparison_exists": ("bool", "Are there never-treated units, or units still untreated when others start?"),
    "staggered": ("bool", "Do units start treatment at different dates?"),
    "absorbing": ("bool", "Once treated, do units stay treated?"),
    "treatment_binary": ("bool", "Is treatment on/off rather than a dose or intensity?"),
    # --- live threats
    "selected_on_trend": ("bool", "Were units chosen (or more exposed) because their outcome was already rising or falling?"),
    "anticipation": ("bool", "Could units have reacted before the official start (after an announcement or draft)?"),
    "concurrent_policy": ("bool", "Did another policy or shock hit the treated units, and not the comparisons, at the same time?"),
    "spillover_to_comparison": ("bool", "Could the comparison units be affected by the treatment (trade, migration, neighbours)?"),
    "composition_changes": ("bool", "Does who is in the sample change because of treatment (exit, entry, migration, attrition)?"),
}

# Conditions: (kind, fact, op, value, what goes wrong when it does not hold)
_NO_CONCURRENT = ("fatal", "concurrent_policy", "is", False,
                  "a simultaneous shock to treated units cannot be separated from the treatment")
_SPILL = ("limit", "spillover_to_comparison", "is", False,
          "contaminated comparisons bias the effect; drop or model exposed comparison units")
_COMPOSITION = ("limit", "composition_changes", "is", False,
                "the estimate mixes the effect with who remains in the sample; bound it or fix the sample")
_ANTICIPATION = ("limit", "anticipation", "is", False,
                 "move the reference period before the announcement; the last pre-periods are contaminated")
_IV_CORE = [
    ("fatal", "instrument_shifts_treatment", "is", True, "no first stage, nothing to scale by"),
    ("fatal", "instrument_exclusion_defensible", "is", True, "another channel from instrument to outcome breaks the ratio"),
]

# Order is a default credibility order (how much is known about assignment), used
# only to break ties between designs with the same status.
DESIGNS: list[dict[str, Any]] = [
    {"id": "experiment", "name": "Randomized experiment", "zh": "随机实验",
     "estimand": "ATE (ITT if take-up is incomplete)", "reference": "design-selection.md",
     "assumption": "Assignment is independent of potential outcomes; no interference between units.",
     "conditions": [("gate", "randomized", "is", True, "treatment was not randomized"), _SPILL, _COMPOSITION]},
    {"id": "encouragement-iv", "name": "Randomized encouragement (IV)", "zh": "随机鼓励设计",
     "estimand": "ITT of the offer; LATE for units whose take-up responds to it", "reference": "design-iv.md",
     "assumption": "The offer changes the outcome only by changing take-up, and nobody does the opposite of the offer.",
     "conditions": [("gate", "offer_randomized", "is", True, "no offer was randomized"), *_IV_CORE, _COMPOSITION]},
    {"id": "rd", "name": "Regression discontinuity (sharp or fuzzy)", "zh": "断点回归",
     "estimand": "Effect for units at the cutoff (compliers at the cutoff if fuzzy)", "reference": "design-rd.md",
     "assumption": "Average potential outcomes are continuous in the running variable at the cutoff.",
     "conditions": [
         ("gate", "cutoff_rule", "is", True, "there is no cutoff rule"),
         ("gate", "running_variable_is_geographic", "is", False, "a border is a geographic discontinuity, with extra conditions"),
         ("fatal", "running_variable_observed", "is", True, "units cannot be placed relative to the cutoff"),
         ("fatal", "treatment_jumps_at_cutoff", "is", True, "the rule is not enforced, so there is no discontinuity to use"),
         ("fatal", "cutoff_precisely_manipulable", "is", False, "units sort across the cutoff, so the two sides differ"),
         ("fatal", "other_rules_at_cutoff", "is", False, "the jump is the joint effect of every rule that changes there"),
         ("limit", "enough_obs_near_cutoff", "is", True, "low power at the cutoff; do not widen the window to compensate")]},
    {"id": "diff-in-disc", "name": "Difference-in-discontinuities", "zh": "双重差分断点",
     "estimand": "Effect at the cutoff of the rule that was added", "reference": "design-rd.md",
     "assumption": "The confounding jump at the cutoff would have stayed constant over time.",
     "conditions": [
         ("gate", "cutoff_rule", "is", True, "there is no cutoff rule"),
         ("gate", "other_rules_at_cutoff", "is", True, "nothing else changes at the cutoff, so a plain discontinuity design suffices"),
         ("gate", "dated_policy", "is", True, "the rule of interest was not introduced at a known date"),
         ("fatal", "running_variable_observed", "is", True, "units cannot be placed relative to the cutoff"),
         ("fatal", "outcome_observed_before", "is", True, "the pre-existing jump cannot be measured"),
         ("fatal", "cutoff_precisely_manipulable", "is", False, "units sort across the cutoff, so the two sides differ")]},
    {"id": "geographic-rd", "name": "Geographic discontinuity", "zh": "地理断点回归",
     "estimand": "Effect for units near the border", "reference": "design-rd.md",
     "assumption": "Potential outcomes vary smoothly across the border, and only this policy changes there.",
     "conditions": [
         ("gate", "cutoff_rule", "is", True, "there is no cutoff rule"),
         ("gate", "running_variable_is_geographic", "is", True, "the cutoff is not a border"),
         ("fatal", "running_variable_observed", "is", True, "distance and side of the border are not observed"),
         ("fatal", "other_rules_at_cutoff", "is", False, "administrative borders usually bundle many policies; look for a border where only this one differs"),
         ("fatal", "treatment_jumps_at_cutoff", "is", True, "treatment does not change at the border"),
         ("limit", "cutoff_precisely_manipulable", "is", False, "people and firms sort across borders; show balance and pre-policy smoothness"),
         ("limit", "enough_obs_near_cutoff", "is", True, "low power near the border"),
         _SPILL]},
    {"id": "kink", "name": "Regression kink", "zh": "拐点回归",
     "estimand": "Marginal effect of the treatment dose at the kink", "reference": "design-rd.md",
     "assumption": "Absent the formula's kink, the outcome's slope would be continuous at that point.",
     "conditions": [
         ("gate", "kink_rule", "is", True, "no formula changes slope at a known point"),
         ("fatal", "running_variable_observed", "is", True, "units cannot be placed relative to the kink"),
         ("fatal", "cutoff_precisely_manipulable", "is", False, "units sort around the kink"),
         ("limit", "enough_obs_near_cutoff", "is", True, "slope changes need far more data than level jumps")]},
    {"id": "did", "name": "Difference-in-differences / event study", "zh": "双重差分 / 事件研究",
     "estimand": "ATT for the treated cohorts, over the periods with a clean comparison", "reference": "design-did.md",
     "assumption": "Without treatment, treated and comparison outcomes would have changed by the same amount (stated in levels or logs, on purpose).",
     "conditions": [
         ("gate", "dated_policy", "is", True, "nobody becomes treated at a known date while others remain untreated"),
         ("fatal", "outcome_observed_before", "is", True, "without a pre-period this is a cross-sectional comparison"),
         ("fatal", "clean_comparison_exists", "is", True, "every comparison would use already-treated units"),
         ("fatal", "selected_on_trend", "is", False, "units chosen for their trend violate parallel trends by construction"),
         _NO_CONCURRENT,
         ("limit", "n_pre_periods", ">=", 3, "with under three pre-periods (rule of thumb) pre-trends can barely be assessed"),
         ("limit", "n_treated_units", ">=", 10, "with few treated units (rule of thumb: under 10) clustered standard errors are too small; use randomization or few-cluster inference, or synthetic control"),
         ("limit", "treatment_binary", "is", True, "dose comparisons need a stronger parallel-trends assumption across doses"),
         ("limit", "absorbing", "is", True, "treatment that switches off needs estimators built for it and an assumption about carry-over"),
         _ANTICIPATION, _SPILL, _COMPOSITION]},
    {"id": "triple-diff", "name": "Triple differences", "zh": "三重差分",
     "estimand": "ATT for the affected group in treated units", "reference": "design-did.md",
     "assumption": "The affected-minus-unaffected gap would have changed by the same amount in treated and comparison units.",
     "conditions": [
         ("gate", "dated_policy", "is", True, "nobody becomes treated at a known date while others remain untreated"),
         ("gate", "within_unit_unaffected_group", "is", True, "there is no unaffected group inside treated units"),
         ("fatal", "outcome_observed_before", "is", True, "no pre-period"),
         ("fatal", "clean_comparison_exists", "is", True, "every comparison would use already-treated units"),
         ("limit", "concurrent_policy", "is", False, "survives a simultaneous shock only if it moved both groups equally; argue that explicitly"),
         ("limit", "selected_on_trend", "is", False, "survives selection on trends only if both groups shared the trend"),
         _ANTICIPATION, _SPILL, _COMPOSITION]},
    {"id": "dose-did", "name": "Difference-in-differences in exposure (dose)", "zh": "强度双重差分",
     "estimand": "Effect of more versus less exposure; not the total effect of the policy", "reference": "design-did.md",
     "assumption": "Units with different exposure would have followed the same path without the policy, and would respond alike to the same dose.",
     "always_limited": "a common effect on every unit is absorbed by the period effects, so only relative effects are recovered",
     "conditions": [
         ("gate", "known_start_date", "is", True, "no known start date"),
         ("gate", "exposure_differs", "is", True, "exposure does not differ by something fixed beforehand"),
         ("fatal", "outcome_observed_before", "is", True, "no pre-period"),
         ("fatal", "selected_on_trend", "is", False, "more exposed units were already on a different path"),
         ("fatal", "concurrent_policy", "is", False, "another policy aimed at the more exposed units cannot be separated from exposure"),
         ("limit", "n_pre_periods", ">=", 3, "with under three pre-periods (rule of thumb) pre-trends can barely be assessed"),
         _ANTICIPATION, _SPILL, _COMPOSITION]},
    {"id": "synthetic-control", "name": "Synthetic control / synthetic DiD", "zh": "合成控制 / 合成双重差分",
     "estimand": "Effect on the treated unit(s), period by period", "reference": "design-scm-its.md",
     "assumption": "A weighted average of comparison units that tracks the treated unit before treatment would have kept tracking it.",
     "conditions": [
         ("gate", "dated_policy", "is", True, "nobody becomes treated at a known date while others remain untreated"),
         ("gate", "n_treated_units", "<=", 10, "many treated units: difference-in-differences uses them better"),
         ("fatal", "outcome_observed_before", "is", True, "nothing to match on"),
         ("fatal", "n_pre_periods", ">=", 8, "a short pre-period (rule of thumb: under 8) lets weights fit noise"),
         ("fatal", "n_comparison_units", ">=", 5, "too few comparison units (rule of thumb: under 5) to weight or to run placebo inference"),
         _NO_CONCURRENT,
         ("limit", "selected_on_trend", "is", False, "units picked after a temporary spike or dip revert on their own; check the pre-period path"),
         _ANTICIPATION, _SPILL]},
    {"id": "shift-share", "name": "Shift-share (Bartik) design", "zh": "份额移动（Bartik）设计",
     "estimand": "Weighted average effect of the exposure", "reference": "design-iv.md",
     "assumption": "Either the initial shares are exogenous, or the many shocks are as good as random. Pick one.",
     "conditions": [
         ("gate", "shift_share_exposure", "is", True, "exposure is not shocks times shares"),
         ("fatal", "shift_share_source_exogenous", "is", True, "neither shares nor shocks can be defended"),
         *_IV_CORE]},
    {"id": "iv", "name": "Instrumental variables", "zh": "工具变量",
     "estimand": "LATE for units whose treatment responds to the instrument", "reference": "design-iv.md",
     "assumption": "The instrument is as good as random, moves the outcome only through treatment, and pushes nobody the other way.",
     "conditions": [
         ("gate", "instrument_exists", "is", True, "no candidate instrument"),
         ("fatal", "instrument_as_good_as_random", "is", True, "the instrument is itself confounded"),
         *_IV_CORE]},
    {"id": "selection-on-observables", "name": "Matching / weighting / double ML on observables", "zh": "匹配 / 加权 / 双重机器学习",
     "estimand": "ATT or ATE on the overlap population", "reference": "design-selection.md",
     "assumption": "Given the measured pre-treatment covariates, treatment is as good as random.",
     "always_limited": "unconfoundedness cannot be tested; report how strong an omitted confounder would have to be",
     "conditions": [
         ("fatal", "selection_drivers_observed", "is", True, "an unmeasured common cause remains; a flexible learner does not fix that"),
         ("fatal", "overlap", "is", True, "treated units have no comparable untreated units")]},
    {"id": "rd-in-time", "name": "Regression discontinuity in time", "zh": "时间断点",
     "estimand": "Short-run effect at the date", "reference": "design-scm-its.md",
     "assumption": "Nothing else about the outcome changes at that date, and the time trend is modelled correctly.",
     "always_limited": "no cross-sectional comparison; seasonality, autocorrelation and other same-date events are live threats",
     "conditions": [
         ("gate", "known_start_date", "is", True, "no known start date"),
         ("gate", "high_frequency_outcome", "is", True, "low-frequency data have no observations close to the date"),
         ("fatal", "outcome_observed_before", "is", True, "no pre-period"),
         _NO_CONCURRENT, _ANTICIPATION]},
    {"id": "interrupted-time-series", "name": "Interrupted time series", "zh": "中断时间序列",
     "estimand": "Deviation of the treated series from its projected path", "reference": "design-scm-its.md",
     "assumption": "The pre-policy trend and seasonality would have continued unchanged.",
     "always_limited": "the counterfactual is an extrapolation, with no comparison group to discipline it",
     "conditions": [
         ("gate", "known_start_date", "is", True, "no known start date"),
         ("fatal", "outcome_observed_before", "is", True, "no pre-period"),
         ("fatal", "n_pre_periods", ">=", 12, "too short a series (rule of thumb: under 12) to learn trend and seasonality"),
         _NO_CONCURRENT, _ANTICIPATION]},
]
STATUS_ORDER = {"feasible": 0, "feasible-with-limits": 1, "needs-facts": 2, "ruled-out": 3, "not-applicable": 4}
VERDICTS = ("proceed", "proceed-with-limits", "need-facts", "not-identified")
# Facts that decide whether a whole family of designs is on the table, most common first.
GATE_ORDER = ("dated_policy", "known_start_date", "exposure_differs", "cutoff_rule", "instrument_exists", "randomized",
              "offer_randomized", "shift_share_exposure", "kink_rule")
CARD_FIELDS = ("question", "estimand", "design", "verdict", "comparison", "identifying_assumption",
               "why_plausible", "untestable", "diagnostics", "inference", "claim_limit", "next_step")


class FactsError(ValueError):
    pass


def load_facts(raw: dict[str, Any]) -> dict[str, Any]:
    """Validate and flatten a facts document. Unknown keys and wrong types are errors, not guesses."""
    given = raw.get("facts", raw)
    if not isinstance(given, dict):
        raise FactsError("'facts' must be an object")
    problems = []
    for key, val in given.items():
        if key.startswith("_"):
            continue
        if key not in FACTS:
            problems.append(f"unknown fact '{key}'")
        elif val is None:
            continue
        elif FACTS[key][0] == "bool" and not isinstance(val, bool):
            problems.append(f"'{key}' must be true, false or null, got {val!r}")
        elif FACTS[key][0] == "number" and (isinstance(val, bool) or not isinstance(val, (int, float)) or val < 0):
            problems.append(f"'{key}' must be a non-negative number or null, got {val!r}")
    if problems:
        raise FactsError("; ".join(problems))
    return {k: given.get(k) for k in FACTS}


# A card that stops short of a design is not asked to defend one.
CARD_NEEDS = {
    "need-facts": ("question", "design", "verdict", "open_questions", "next_step"),
    "not-identified": ("question", "design", "verdict", "claim_limit", "next_step"),
}


def _holds(value: Any, op: str, target: Any) -> bool | None:
    if value is None:
        return None
    return value is target if op == "is" else (value >= target if op == ">=" else value <= target)


def screen_one(design: dict[str, Any], facts: dict[str, Any]) -> dict[str, Any]:
    failed: dict[str, list[dict[str, str]]] = {"gate": [], "fatal": [], "limit": []}
    unknown: dict[str, list[str]] = {"gate": [], "fatal": [], "limit": []}
    for kind, fact, op, target, why in design["conditions"]:
        ok = _holds(facts[fact], op, target)
        if ok is None:
            unknown[kind].append(fact)
        elif not ok:
            failed[kind].append({"fact": fact, "why": why})
    limits = [f["why"] for f in failed["limit"]] + [f"not checked yet: {f}" for f in unknown["limit"]]
    if design.get("always_limited"):
        limits.append(design["always_limited"])
    if failed["gate"]:
        status = "not-applicable"
    elif failed["fatal"]:
        status = "ruled-out"
    elif unknown["gate"] or unknown["fatal"]:
        status = "needs-facts"
    else:
        status = "feasible-with-limits" if limits else "feasible"
    return {
        "id": design["id"], "name": design["name"], "zh": design["zh"], "status": status,
        "estimand": design["estimand"], "identifying_assumption": design["assumption"],
        "blocked_by": failed["gate"] or failed["fatal"], "limits": limits,
        # "live": the variation this design needs is known to exist, so it is worth asking about.
        "live": not unknown["gate"] and not failed["gate"] and any(c[0] == "gate" for c in design["conditions"]),
        "missing_facts": unknown["gate"] + unknown["fatal"], "unchecked_limits": unknown["limit"],
        "reference": f"references/{design['reference']}",
    }


def did_notes(facts: dict[str, Any]) -> list[str]:
    notes = []
    if facts["staggered"]:
        notes.append("Adoption is staggered: use an estimator that never uses already-treated units as comparisons; "
                     "a single two-way fixed-effects coefficient is not the headline.")
    elif facts["staggered"] is None:
        notes.append("Whether adoption is staggered is unknown; it decides the estimator. Run scripts/profile_data.py.")
    return notes


def screen(facts: dict[str, Any]) -> dict[str, Any]:
    results = [screen_one(d, facts) for d in DESIGNS]
    for r in results:
        r["notes"] = did_notes(facts) if r["id"] in ("did", "triple-diff") else []
    rank = {d["id"]: i for i, d in enumerate(DESIGNS)}
    results.sort(key=lambda r: (STATUS_ORDER[r["status"]], rank[r["id"]]))
    top = results[0]["status"]
    verdict = {"feasible": "proceed", "feasible-with-limits": "proceed-with-limits",
               "needs-facts": "need-facts"}.get(top, "not-identified")

    # What to ask: first whatever blocks the live design closest to usable, then the threats to
    # designs already in play, and only then whether some other kind of variation exists.
    open_ = [r for r in results if r["status"] == "needs-facts"]
    live = sorted((r for r in open_ if r["live"]), key=lambda r: (len(r["missing_facts"]), rank[r["id"]]))
    unexplored = [r for r in open_ if not r["live"]]
    in_play = [r for r in results if r["status"].startswith("feasible")] + live
    unknown_facts = {f for r in unexplored for f in r["missing_facts"]}
    ask = list(dict.fromkeys(
        [f for r in live for f in r["missing_facts"]]
        + [f for r in in_play for f in r["unchecked_limits"]]
        + [f for f in GATE_ORDER if f in unknown_facts]
        + [f for r in unexplored for f in r["missing_facts"]]))
    near = [r for r in results if r["status"] == "ruled-out" and len(r["blocked_by"]) == 1]
    return {
        "verdict": verdict,
        "candidates": [r for r in results if r["status"].startswith("feasible")],
        "needs_facts": live,
        "unexplored": unexplored,
        "ruled_out": [r for r in results if r["status"] == "ruled-out"],
        "not_applicable": [r["id"] for r in results if r["status"] == "not-applicable"],
        "ask_next": [{"fact": f, "question": FACTS[f][1]} for f in ask],
        "one_change_away": [{"id": r["id"], "needs": r["blocked_by"][0]} for r in near],
        "caveat": "The screen rules designs out. It cannot establish that an identifying assumption is true.",
    }


def check_card(card: dict[str, Any], facts: dict[str, Any]) -> list[str]:
    """Problems with a finished design card; empty means it can be handed on."""
    verdict, design = card.get("verdict"), card.get("design")
    needed = CARD_NEEDS.get(verdict, CARD_FIELDS) if isinstance(verdict, str) else CARD_FIELDS
    problems = [f"missing or empty field '{f}'" for f in needed if not card.get(f)]
    if verdict and verdict not in VERDICTS:
        problems.append(f"verdict '{verdict}' is not one of {', '.join(VERDICTS)}")
    known = {d["id"]: d for d in DESIGNS}
    positive = verdict in ("proceed", "proceed-with-limits")
    if verdict == "not-identified":
        if design and design != "none":
            problems.append("a not-identified card must use design 'none'")
    elif design and design not in known and not (verdict == "need-facts" and design == "none"):
        problems.append(f"design '{design}' is not one of {', '.join(known)}")
    elif design and positive:
        r = screen_one(known[design], facts)
        if r["status"] in ("ruled-out", "not-applicable"):
            problems.append(f"the facts rule out '{design}': {r['blocked_by'][0]['why']}")
        elif r["status"] == "needs-facts":
            problems.append(f"'{design}' still rests on unknown facts: {', '.join(r['missing_facts'])}")
        elif r["status"] == "feasible-with-limits" and verdict == "proceed":
            problems.append(f"verdict must be 'proceed-with-limits': {r['limits'][0]}")
    if positive and not isinstance(card.get("estimates_already_seen"), bool):
        problems.append("'estimates_already_seen' must be true or false")
    if positive and not card.get("variables"):
        problems.append("missing 'variables': name treatment, outcome, controls and what was left out (references/variables.md)")
    elif isinstance(card.get("variables"), dict) and design in known:
        try:
            problems += [f"variables: {p}" for p in check_variables.check(card)["problems"]]
        except check_variables.SpecError as exc:
            problems.append(f"variables: {exc}")
    diags = card.get("diagnostics")
    if diags and not isinstance(diags, list):
        problems.append("'diagnostics' must be a list")
    elif diags:
        for i, d in enumerate(diags, 1):
            lacking = [k for k in ("check", "supports_if", "if_fails") if not (isinstance(d, dict) and d.get(k))]
            if lacking:
                problems.append(f"diagnostic {i} lacks {', '.join(lacking)}")
    return problems


def render(out: dict[str, Any], n_questions: int = 5) -> str:
    lines = [f"VERDICT: {out['verdict']}", ""]
    for title, key in (("Candidates (default order: how much is known about assignment)", "candidates"),
                       ("Variation exists, facts missing", "needs_facts"), ("Ruled out", "ruled_out")):
        if not out[key]:
            continue
        lines.append(f"{title}:")
        for r in out[key]:
            lines.append(f"  - {r['name']} / {r['zh']}  [{r['id']}]")
            if key == "candidates":
                lines += [f"      estimand:   {r['estimand']}", f"      rests on:   {r['identifying_assumption']}"]
                lines += [f"      limit:      {x}" for x in r["limits"]]
                lines += [f"      note:       {x}" for x in r["notes"]]
                lines.append(f"      read:       {r['reference']}")
            elif key == "needs_facts":
                lines.append(f"      missing:    {', '.join(r['missing_facts'])}")
                lines += [f"      limit:      {x}" for x in r["limits"] if not x.startswith("not checked")]
            else:
                lines += [f"      because:    {b['why']} ({b['fact']})" for b in r["blocked_by"]]
        lines.append("")
    if out["unexplored"]:
        lines += ["Not explored (nobody has said whether this variation exists; one sweep question can close them):",
                  "  " + ", ".join(r["id"] for r in out["unexplored"]), ""]
    if out["ask_next"]:
        lines.append("Ask next:")
        lines += [f"  {i}. {q['question']}  [{q['fact']}]" for i, q in enumerate(out["ask_next"][:n_questions], 1)]
        lines.append("")
    if out["verdict"] == "not-identified" and out["one_change_away"]:
        lines.append("One change away:")
        lines += [f"  - {n['id']}: {n['needs']['why']}" for n in out["one_change_away"]]
        lines.append("")
    lines.append(out["caveat"])
    return "\n".join(lines)


def _read(path: str) -> dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise FactsError(f"{path}: expected a JSON object")
    return data


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Screen causal research designs against the facts of a study.")
    ap.add_argument("facts", nargs="?", help="facts JSON (see assets/facts_template.json)")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--card", help="validate this design card against the facts instead of screening")
    ap.add_argument("--questions", action="store_true", help="list every fact and its question")
    args = ap.parse_args(argv)
    if args.questions:
        for k, (typ, q) in FACTS.items():
            print(f"{k} ({typ}): {q}")
        return 0
    if not args.facts:
        ap.error("a facts file is required (or --questions)")
    try:
        facts = load_facts(_read(args.facts))
        card = _read(args.card) if args.card else None
    except (OSError, ValueError) as exc:  # JSONDecodeError and FactsError are ValueErrors
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if card is not None:
        problems = check_card(card, facts)
        print("Card OK: complete and consistent with the facts." if not problems
              else "Card problems:\n" + "\n".join(f"  - {p}" for p in problems))
        return 1 if problems else 0
    out = screen(facts)
    print(json.dumps(out, indent=2, ensure_ascii=False) if args.json else render(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
