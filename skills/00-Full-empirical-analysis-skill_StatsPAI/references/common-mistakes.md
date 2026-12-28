# Common mistakes and the agent integration pattern

> Reference file of the `statspai-analysis` skill. Read the section you need; `validate_api_claims.py` checks it against the installed StatsPAI: every `sp.*` name resolves, every `sp.*(...)` call in a code block binds to the real signature (for a function that takes `**kwargs`, to its agent schema or forwarding target), and the result attributes on the gate's smoke-fit list exist.

## Common Mistakes

Only the traps an error message will not save you from. A misspelt or unknown
argument raises, usually with "did you mean", and most invalid values raise
with a recovery hint, so those are not listed: read the error and apply it.
Rows marked † are re-tested by the gate, which fails when the behaviour changes.

### Silent: no error, wrong answer

| Trap | Do instead |
|---|---|
| `sp.enhanced_event_study_plot(sp.event_study(...))` draws a TWFE event study, contaminated under staggered timing | Plot a `sp.callaway_santanna` / `sp.sun_abraham` result |
| `df.query("first_treat_year > 2008")` to drop early cohorts also drops never-treated units (coded 0) | `df[df["first_treat_year"] != earliest]` |
| `sp.evalue(..., measure="RR")` on a risk difference or a regression coefficient | Ratio scale only (refit TMLE / AIPW with `estimand="RR"`); for a coefficient use `measure="OLS", sd=<outcome SD>` |
| A fixed `fmt="%.0f"` on a table mixing large and small coefficients prints `0` with stars | `fmt="auto"` |
| `keep=[focal]` / `drop=["Intercept"]` by habit hides the specification | Show every coefficient unless the table is deliberately focal, and say why |
| Clustering at the observation level when treatment is assigned to firms or states | Cluster at the level of assignment |
| An empty `violations()` read as "diagnostics passed" | Check `sp.result_card(r)["assumptions"]["checks_summary"]["not_run"]` |

### Result objects

| Trap | Do instead |
|---|---|
| † Treating a regression result like a causal one | `sp.regress` / `feols` / `ivreg` return `.params` and `.conf_int()`; they have no `.estimate` / `.ci` |
| † `causal_result.point_estimate` | `.estimate`, `.ci` (tuple), `.n_obs`, `.estimand`. `.conf_int()` has one row named by `.estimand`, not by the treatment column |
| † `sp.cate_plot(causal_forest_result)` | Forest CATEs come from `cf.effect(X)`. Meta-learner CATEs are `r.model_info["cate"]` (no `.cate_estimates`) |
| † `sp.mr_ivw` / `mr_egger` / `mr_median` passed to `regtable` | They return dicts: `pd.DataFrame({...}).T` |
| `sp.coefplot(...).savefig` | Plotters return `(fig, ax)`; `sp.binscatter` returns `(fig, ax, df)`; `sp.kaplan_meier(...).plot()` returns an `Axes` |
| `plan.population` / `plan.equation` on an `IdentificationPlan` | The plan has `assumptions / estimand / estimator / fallback_estimators / identification_story / warnings`; population and variables are on the `CausalQuestion` |
| `.dag` on an LLM-constrained DAG result | `.final_edges`, `.to_dag()` |
| `.plot()` / `.savefig()` on `sp.unified_sensitivity` / `sp.sensitivity_dashboard` | Text only: `.summary()`. The sensitivity figure is `sp.sensitivity_plot(sp.honest_did(cs, ...))` |
| `sp.robustness_report(result)` | `(data, formula, x, ...)` |

### Call shapes the error does not explain

| Trap | Do instead |
|---|---|
| † `sp.gformula(df)`, `sp.bounds(df)` | Modules. `sp.g_computation(df, y=, treat=, covariates=)`, `sp.gformula.gformula_mc(...)`, `sp.bounds.lee_bounds(...)` |
| † `sp.power_did(..., power_target=)` and the other `power_*` wrappers | Only the dispatcher solves for n: `sp.power("did", power_target=, ...)` |
| Positional columns copied from another function | Pass columns by keyword; the order differs (`sp.match` is `df, y, treat, covariates`) |
| `sp.panel(..., fe=True)` | `method="fe"` |
| `q.identify(strategy=...)` | Put `design=` / `covariates=` on `sp.causal_question`; `identify()` takes nothing |
| `sp.spec_curve(y_transforms=["log"])` | A dict of callables: `{"log": np.log}`; `controls=` is a list of lists, one per specification |
| `sp.dag(["a", "b"])` | An edge string `sp.dag("a -> b; c -> b")`, then `.add_edge(p, c)`, `.adjustment_sets(x, y)` |
| `sp.metalearner(outcome_model="rf")` | Takes sklearn objects; only `sp.dml` takes string aliases (`model_y=`, `model_d=`) |
| `sp.offline_safe_policy(state=[...])` | `state` and `action` are each one discrete column |
| `sp.ope.doubly_robust` with 1-D propensities | `pi_b` / `pi_e` are `(n, K)`; `reward_model(X, a)` is a callable returning length n |
| `llm_annotator_correct(df)` | Keyword arguments, aligned `pd.Series`, NaN where unlabelled |
| `sp.target_trial_emulate(df, ...)` | `(protocol, data, outcome_col, treatment_col)`; `assignment` and `causal_contrast` are fixed vocabularies (prose goes in `notes=`) |
| `sp.bjs_pretrend_joint(cs, ...)` | It re-tests an `sp.did_imputation` fit; `group=` is the unit id, the cohort goes in `first_treat=` |

---

## Agent Integration Pattern

Discover, read the card, then call. Never write an unfamiliar call from memory.

```python
import statspai as sp

sp.search_functions("staggered adoption event study")      # find the name
info   = sp.describe_function("callaway_santanna")         # assumptions, failure modes
schema = sp.function_schema("callaway_santanna")           # required arguments

result = sp.callaway_santanna(df, y="y",
                              g="first_treat_year", t="year", i="firm_id")
print(result.summary())
result.violations()
result.to_latex()
```

On failure, a `StatsPAIError` carries `recovery_hint`, `diagnostics` and
`alternative_functions`. Apply the hint to the one wrong argument and continue
from the last good artifact.
