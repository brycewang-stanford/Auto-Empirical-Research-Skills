# Handoff and router contract

## Contract

**Router sends here** when the design is open or disputed: which method, is this comparison valid, what is the counterfactual, what should I control for.
It goes straight to an estimation skill when the design is settled and the task is to run it.

**Not here:** `skills/50-brycewang-aer-skills/skills/aer-identification/` starts from a chosen design and asks whether its estimator, diagnostics and inference meet a top-journal referee. This skill asks the earlier question, whether any design identifies the effect.
If a request fits both, screen here first, then pass the card there. Neither repeats the other's step.

**This skill returns** the design card (fields in `SKILL.md`), validated by `scripts/screen_designs.py facts.json --card card.json` (exit 0). `scripts/screen_designs.py facts.json --json` gives `verdict`, `candidates[].id`, `needs_facts[].id`, `ask_next[]`.

| `verdict` | Router action |
|---|---|
| `proceed`, `proceed-with-limits` | Load the skill for `design` below. Pass the card and the limits |
| `need-facts` | Return to the user with `ask_next` (three at most) |
| `not-identified` | Do not load an estimation skill. Offer the descriptive question or a data search |

An estimation skill that finds a failed diagnostic follows that diagnostic's `if_fails`. If that means a new design, come back here; do not switch designs silently.

## Where each design runs in AERS

Paths are from the repository root. If this skill was installed alone, name the method and packages instead. StatsPAI, Python, Stata and R users can always use the full-pipeline skills:
`skills/00-Full-empirical-analysis-skill_StatsPAI/`, `skills/00.1-Full-empirical-analysis-skill_Python/`, `skills/00.2-Full-empirical-analysis-skill_Stata/`, `skills/00.3-Full-empirical-analysis-skill_R/`.

| Design id | Focused skill | Packages (R / Stata / Python) |
|---|---|---|
| `did`, `triple-diff`, `dose-did` | `skills/67-econfin-workflow-toolkit/did-analysis/`; audit with `skills/66-zheng-siyao-empirical-research-skills/did-reviewer/` | did, fixest, didimputation, HonestDiD / csdid, did_imputation, did_multiplegt_dyn, honestdid / pyfixest |
| `rd`, `diff-in-disc`, `geographic-rd`, `kink` | `skills/67-econfin-workflow-toolkit/rdd-analysis/` | rdrobust, rddensity / same names / same names |
| `iv`, `encouragement-iv`, `shift-share` | `skills/67-econfin-workflow-toolkit/iv-estimation/` | fixest, ivDiag, ShiftShareSE / ivreg2, weakivtest, ssaggregate / linearmodels |
| `synthetic-control` | `skills/67-econfin-workflow-toolkit/synthetic-control/`; Bayesian: `skills/51-pymc-labs-CausalPy/` | Synth, augsynth, synthdid / synth, sdid / CausalPy |
| `interrupted-time-series`, `rd-in-time` | `skills/51-pymc-labs-CausalPy/` | CausalImpact / itsa / CausalPy |
| `selection-on-observables` | `skills/67-econfin-workflow-toolkit/ml-causal/`, `skills/10-Jill0099-causal-inference-mixtape/` | MatchIt, WeightIt, DoubleML, sensemakr / teffects, ddml / DoubleML, econml |
| `experiment` | `skills/11-James-Traina-compound-science/` | estimatr, ri2 / ritest / statsmodels |

Afterwards: robustness `skills/50-brycewang-aer-skills/skills/aer-robustness/`; journal-level identification section `skills/50-brycewang-aer-skills/skills/aer-identification/`;
specification-search audit `skills/73-brycewang-p-hacking-skills/`.

## In a full-paper run

`skills/69-Paper-WorkFlow/` takes the card at Stage 2.5, before the design lock. Save it as `00_meta/design_card.json` in the workspace, and the facts file as `00_meta/design_facts.json`.
Versions with `scripts/check_design_card.py` refuse to leave Stage 2.5 on `need-facts` or `not-identified`, and refuse a pre-registered design that is not the card's. With older versions, apply that rule yourself.
