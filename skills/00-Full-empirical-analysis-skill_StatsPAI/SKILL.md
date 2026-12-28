---
name: statspai-analysis
description: Empirical and causal analysis in Python with StatsPAI (import statspai as sp). Covers DID / event study / honest DID, IV, RD, synthetic control, matching, DML, causal forest, meta-learners, policy learning; epidemiology (target trial, IPTW, g-formula, TMLE, Mendelian randomization, survival); decomposition, time series, experiments, survey, Bayesian; Stata / R translation; regression tables to Word / Excel / LaTeX (outreg2 / esttab / modelsummary equivalent) and replication bundles; study protocols (protocol.yaml, statspai protocol) that declare, record and verify an agent-run study. Use when the user names StatsPAI / statspai; asks for an AER / QJE-style pipeline, a pre-specified or checkable analysis, a causal estimate, a spec curve, journal tables or a do-file ported to Python; or asks in Chinese (实证分析 / 因果推断 / 双重差分 / 事件研究 / 工具变量 / 断点回归 / 回归表导出 / 预先声明 / 可复核).
---

# StatsPAI analysis

One `import statspai as sp` covers causal inference and applied econometrics,
with self-describing functions and results that export to LaTeX / Word / Excel.

## Read only what the request needs

| Request | Read |
| --- | --- |
| one estimate, one check or one export | `references/quick-path.md` |
| a `protocol.yaml` in the folder; a pre-specified, auditable or checkable study | `references/study-protocol.md` |
| a whole DID study, pre-flight, Stata / R script, reviewer audit | `references/one-call-workflows.md` |
| a full paper, Table 1 through robustness | `references/pipeline-econ.md` (one step at a time); `references/verified-skeleton.md` to copy |
| target trial, g-formula, TMLE, MR, survival | `references/pipeline-epi.md` |
| DML, meta-learners, causal forest, policy, conformal, fairness | `references/pipeline-ml-causal.md` |
| tables, journal styles, Word / Excel bundles, figures | `references/export.md` |
| robust staggered DID, event-study bands, few treated units, weak IV, forests, dynamic DML | `references/modern-methods.md` |
| decomposition, forecasting, experiments, survey, survival, Bayes | `references/other-methods.md` |
| which function for a method family; alternatives | `references/method-catalog.md` |
| silent traps, result-object attributes | `references/common-mistakes.md` |
| MCP or shell instead of Python | `references/mcp-and-cli.md` |
| acceptance gates, mode table, figure / table inventory | `references/operating-loop.md` |

## Loop

1. **Scope.** Do what was asked. "Make Table 1" is not a paper pipeline.
2. **Contract before estimating.** Name outcome, treatment, unit, time,
   estimand, design and the files to produce. If a needed column or a design
   fact (staggered? never-treated group? cutoff?) is not in the data or the
   request, ask. Do not invent it.
3. **Route.** `sp.route("did", design="staggered", timing_random="no",
   covariates="none")` (also `iv`, `rd`, `matching`, `ml_causal`, `qte`,
   `dynamic_panel`); `sp.recommend(df, ...)` reads the data;
   `sp.preflight(df, method, ...)` checks it before fitting.
4. **Describe, then call.** `sp.search_functions("...")`,
   `sp.describe_function(name)`, `sp.function_schema(name)`. Never write an
   unfamiliar signature from memory.
5. **Inspect, then report.** `r.violations()`, `r.next_steps()`,
   `r.degradations`, `sp.audit(r)`. A check that did not run is not a check
   that passed.
6. **Answer with evidence.** Estimate, SE, CI, N, estimand, identifying
   assumption, files written, and every failed or skipped gate. Never say
   "paper-ready" when an export or a required diagnostic did not run.
7. **On error**, apply the `recovery_hint` / `alternative_functions` of the
   `StatsPAIError` to the one wrong thing and continue.

## Hard rules

**Fixed effects:** `y ~ x | fe` is `sp.feols`; IV with fixed effects is
`sp.feols("y ~ x | fe | d ~ z", df)` or `sp.iv(..., absorb=[...])`.
Estimators that cannot absorb raise on a `|`. Releases up to 1.47.0 could
drop it silently (`sp.regress`, `sp.ivreg`, `sp.poisson`, ...), so on those
check the coefficient list.

**Do not search and report the winner.** When a result will be reported,
fix the primary call first (`sp.analysis_protocol`, `sp.run_protocol`). If a
protocol exists, run it, do not edit it, and leave its checkpoints to the
user. Say how many specifications were tried.

**Design rules:**

- **Estimand first.** Write the identifying assumption before the estimate
  (`sp.causal_question(...).identify()`).
- **Staggered DID**: never a static TWFE coefficient. `sp.did_workflow`, or
  `sp.callaway_santanna` / `sp.sun_abraham` with figures from those results.
  A passed pre-trend test is not evidence for parallel trends: report
  `sp.honest_did` and `sp.pretrends_power`. Whole-path claims need
  `sp.uniform_bands`.
- **Covariates under conditional parallel trends** go in `sp.drdid` or
  `sp.callaway_santanna(..., x=[...], estimator="dr")`, not in a TWFE
  regression.
- **Few treated units**: `sp.did_few_treated` or `sp.wild_cluster_bootstrap`.
- **IV**: first-stage / effective F before the coefficient (`sp.iv_diag`);
  when weak, `sp.anderson_rubin_ci`, not a 2SLS t-ratio.
- **RD**: `sp.rddensity`, `sp.rdplotdensity` and `sp.rdplot` first, then
  bandwidth sensitivity.
- **Matching / weighting**: show balance before outcomes; name the estimand.
- **Treatment that feeds back into later states**: `sp.dynamic_dml`.
- **Panel forests**: test heterogeneity with `sp.rate_split`, not `sp.rate`.
- **Parity claims are per configuration**: quote `sp.validation_scope(r)`.
- **Export** `.to_word`, `.to_excel`, `.to_latex` from one `sp.regtable` /
  `sp.collect` object. Plotters return `(fig, ax)`.
- **Citations only from `result.cite()` / `sp.bibtex(keys=[...])`**, never
  from memory.

## Install and verify

- `pip install "statspai[plotting]"`. `sp.feols` / `fepois` / `feglm` run on
  the native engine; add `fixest` (pyfixest), `neural` (torch), `bayes`
  (PyMC) or `text` only when a call asks for it. `statspai doctor` shows what
  is installed.
- An installed copy of this skill does not follow `pip install -U statspai`.
  `statspai skill status` compares them; if it says `stale`, tell the user and
  suggest `statspai skill install --force`.
- `statspai skill validate` checks every name and call here against the
  installed package; `--run` also executes the example files. If a call here
  fails, trust `sp.describe_function` over this text.

Source: https://github.com/brycewang-stanford/StatsPAI. Paper: Wang & Rozelle
(2026), *Journal of Open Source Software* 11(125), 10604,
<https://doi.org/10.21105/joss.10604>.
