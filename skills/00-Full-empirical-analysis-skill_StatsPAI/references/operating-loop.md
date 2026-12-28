# Operating loop, pipeline map and domain modes

> Reference file of the `statspai-analysis` skill. Read the section you need; `validate_api_claims.py` checks it against the installed StatsPAI: every `sp.*` name resolves, every `sp.*(...)` call in a code block binds to the real signature (for a function that takes `**kwargs`, to its agent schema or forwarding target), and the result attributes on the gate's smoke-fit list exist.

The loop itself is in `SKILL.md`. This file holds the acceptance gates, the
mode table and the artifact inventory.

## Acceptance gates by request type

Check these before the final answer. A gate you could not meet is reported, not
skipped quietly.

| Request type | Minimum gates |
|---|---|
| Export only (`outreg2` equivalent) | A `RegtableResult` or `Collection` exists; the requested `.docx` / `.xlsx` / `.tex` files are written, or the missing dependency is named |
| DID / event study | `sp.did_workflow` report, or: plan saved, CS / SA result behind the figure, pre-trends tested numerically, main table, one sensitivity artifact |
| IV | First-stage / effective F reported before the 2SLS coefficient; with fixed effects the fit is `sp.feols("y ~ x \| fe \| d ~ z")`, never `sp.ivreg` with `\| fe` |
| RD | Manipulation test and RD plot before the effect table; bandwidth sensitivity |
| Matching / weighting | Balance or love plot before outcomes; estimand named; weights carried into Table 1 |
| Epi / target trial | Protocol written before modelling; positivity / overlap checked; IPTW, g-formula and TMLE compared when the data allow; E-value or equivalent |
| ML causal / CATE | Train / holdout split and nuisance learners stated; CATE from `model_info["cate"]` or `cf.effect(X)`; policy value claimed on holdout only |
| Stata / R migration | Translator first (`sp.from_stata` / `sp.from_r`); untranslated options listed |

When something fails, change one thing (sample rule, estimator, option, export
format), re-run that block and keep the last version that passed. Note in the
answer any specification you tried and rejected.

## The AER-style empirical pipeline

```
Paper section               Step  StatsPAI moves
─────────────────────────── ───── ────────────────────────────────────────────
Pre-analysis plan            −1   sp.power(...) + freeze the IdentificationPlan
§1 Data                       0   data contract + sample-construction log
§1.1 Table 1                  1   sp.sumstats · sp.mean_comparison · sp.balance_table
§2 Empirical strategy         2   equation + assumption + sp.causal_question(...).identify()
   (LLM-DAG addendum)        2.5  sp.llm_dag_propose · validate · constrained
§3 Identification graphics    3   event study · first-stage F · McCrary · love plot
§4 Main results (Table 2)     4   progressive controls + FE (sp.regtable / sp.causal)
§5 Heterogeneity (Table 3)    5   sp.subgroup_analysis · sp.continuous_did · CATE
§6 Mechanisms                 6   sp.mediation · sp.decompose
§7 Robustness gauntlet        7   placebo · Oster · honest_did · E-value · Conley · spec_curve
§8 Replication package        8   sp.collect / sp.paper_tables · reproducibility stamp
```

The code blocks in the pipeline files share one running example
(`training → wage`, with `worker_id / firm_id / year / age / edu / tenure`).
Column names, `population`, `estimand` and `design` values are illustrative.
Only the `sp.*` names and argument shapes are normative.

## Three domain modes (default = AER econ; alternates = epi & ML-causal)

| Mode | Triggered by | Estimators | Reporting | File |
|---|---|---|---|---|
| **Default: applied econ** | DID, IV, RD, event study, "AER table" | DID / IV / RD / SCM / matching / `feols` | multi-column `regtable`, 8-section layout | `pipeline-econ.md` |
| **Mode A: epidemiology** | target trial, g-formula, IPTW, TMLE, Mendelian randomization, STROBE, cohort / case-control, 流行病学 | target-trial emulation, IPTW, g-formula, TMLE, MR, KM / AFT | risk difference / ratio / hazard ratio, E-value | `pipeline-epi.md` |
| **Mode B: ML causal** | DML, causal forest, meta-learner, CATE, policy learning, uplift, 因果机器学习 | DML, meta-learners, GRF, neural, BCF, policy tree, OPE | CATE distribution, policy value, conformal intervals | `pipeline-ml-causal.md` |

A mixed request (DID, then CATE on the heterogeneity) runs the default mode and
then Mode B. All modes share the export stack, the result interface and
`sp.causal_question(...).identify()`; only the estimators change.

## Paper-ready figure & table inventory (what to produce by section)

Write every table as `.tex`, `.docx` and `.xlsx` from the same object.

| § | Artifact | StatsPAI primitive | Filenames |
|---|---|---|---|
| §1 | Figure 1: raw trends / rollout | `sp.parallel_trends_plot` · `sp.treatment_rollout_plot` | `figures/fig1_trends.png` |
| §1 | Table 1: summary statistics | `sp.mean_comparison(...)` or `sp.collect().add_summary().add_balance()` | `tables/table1_summary.*` |
| §3 | Figure 2: identification graphic | `sp.enhanced_event_study_plot` · `sp.binscatter` · `sp.rdplot` · `sp.rdplotdensity` · `sp.synthdid_plot` | `figures/fig2_identification.png` |
| §4 | Table 2: progressive controls | `sp.regtable(M1, ..., M5, template="aer")` | `tables/table2_main.*` |
| §4 | Table 2-bis: design comparison | `sp.regtable(ols, iv, did, dml)` | `tables/table2b_designs.*` |
| §4 | Figure 3 (optional): coefficient plot | `sp.coefplot(M1, M2, M3)` | `figures/fig3_coef.png` |
| §5 | Table 3: heterogeneity | `sp.regtable(...)` per subgroup | `tables/table3_heterogeneity.*` |
| §5 | Figure 4: dose-response / CATE | `sp.dose_response(...).plot()` · `sp.cate_plot` | `figures/fig4_cate.png` |
| §6 | Table 4: mechanisms | `sp.regtable(total, direct, indirect)` | `tables/table4_mechanisms.*` |
| §7 | Table A1: robustness, one column per check | `sp.regtable(...)` or `sp.paper_tables(robustness=[...])` | `tables/tableA1_robustness.*` |
| §7 | Figure 5: specification curve | `sp.spec_curve(...).plot()` | `figures/fig5_spec_curve.png` |
| §7 | Figure 6: honest-DID sensitivity | `sp.sensitivity_plot(sp.honest_did(cs, ...))` | `figures/fig6_sensitivity.png` |
| §8 | Replication bundle | `sp.collect("Paper")...save("paper.docx")` | `replication/paper.*` |

Every estimator result drops into `sp.regtable`, `sp.coefplot` and
`sp.collect`. Do not hand-roll LaTeX or build Word / Excel from pandas: the
export functions apply the borders, stars and standard-error label.
