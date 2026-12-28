# Beyond the three pipelines: other method families

> Reference file of the `statspai-analysis` skill. Read the section you need; `validate_api_claims.py` checks it against the installed StatsPAI: every `sp.*` name resolves, every `sp.*(...)` call in a code block binds to the real signature (for a function that takes `**kwargs`, to its agent schema or forwarding target), and the result attributes on the gate's smoke-fit list exist.

One verified entry call per family. For anything not here, search first:
`sp.search_functions("...")`, then `sp.describe_function(name)`. All blocks
share the data made in the first one.

## Shared toy data

```python
import numpy as np, pandas as pd, statspai as sp

rng = np.random.default_rng(0)
n = 800
d = pd.DataFrame({
    "female": rng.integers(0, 2, n), "edu": rng.normal(12, 2, n),
    "exp": rng.normal(10, 4, n), "treat": rng.integers(0, 2, n),
    "stratum": rng.integers(0, 4, n), "psu": rng.integers(0, 40, n),
    "w": rng.uniform(0.5, 2.0, n),
})
d["occ"] = d.edu + rng.normal(size=n)
d["lwage"] = 1 + 0.08 * d.edu + 0.02 * d.exp - 0.1 * d.female + 0.2 * d.treat + rng.normal(0, 0.4, n)
d["hours"] = 38 + 0.5 * d.treat + rng.normal(0, 3, n)
d["time"] = rng.exponential(5, n) + 0.1
d["event"] = rng.integers(0, 2, n)
t = np.arange(144)
y_ts = 100 + 0.3 * t + 6 * np.sin(2 * np.pi * t / 12) + rng.normal(0, 1, t.size)
```

## Decomposition

```python
ob = sp.oaxaca(d, y="lwage", group="female", x=["edu", "exp"])       # Oaxaca-Blinder
print(ob.summary())
sp.gelbach(d, y="lwage", base_x=["female"], added_x=["edu", "exp", "occ"],
           var_of_interest="female")                                  # what moved the coefficient
sp.dfl_decompose(d, y="lwage", group="female", x=["edu", "exp"])      # reweighting
sp.rifreg("lwage ~ edu + exp", d, statistic="quantile", tau=0.9)      # unconditional quantile
sp.rif_decomposition("lwage ~ edu + exp", d, group="female",
                     statistic="quantile", tau=0.5)
```

`sp.decompose(method, ...)` is the dispatcher over these and the inequality,
Kitagawa and mediation decompositions.

## Time series and forecasting

```python
fit = sp.arima(y_ts, auto=True, seasonal_order=(0, 1, 1, 12))
fit.order, fit.aic
fit.forecast(12)
smooth = sp.ets(y_ts, period=12)                      # exponential smoothing state space
smooth.forecast(12)
sp.tscv(y_ts, "naive", horizon=3, initial=96)         # rolling-origin error: the benchmark to beat
series = pd.DataFrame({"y": rng.normal(size=200), "shock": rng.normal(size=200)})
sp.local_projections(series, outcome="y", shock="shock", horizons=8)
```

Compare a forecasting model against `naive` / seasonal naive with `sp.tscv`
before recommending it. Also: `sp.var` + `sp.irf`, `sp.garch`, `sp.stl`,
`sp.statespace`, `sp.unitroot`.

## Experiments and multiple outcomes

```python
sp.power("rct", effect_size=0.2, power_target=0.8).n
arms = sp.randomize(d[["female", "edu"]], n_arms=2, strata="female", seed=1)
sp.lm_lin(d, y="lwage", treat="treat", covariates=["edu", "exp"])     # Lin's covariate adjustment
sp.ri_test(d, y="lwage", treat="treat", n_perms=500, seed=1)          # randomisation inference
sp.romano_wolf(d, y=["lwage", "hours"], x="treat", n_boot=200, seed=1)  # family-wise error
sp.lee_bounds(d.assign(obs=(rng.uniform(size=n) < 0.9).astype(int)),
              y="lwage", treat="treat", selection="obs", n_bootstrap=100)  # attrition
```

Several outcomes or subgroups need `sp.romano_wolf` / `sp.westfall_young`,
not a row of unadjusted p-values. Design-of-experiments functions (factorials,
optimal and space-filling designs) are under `sp.search_functions("design")`.

## Selection on observables: weights, matching, sensitivity

```python
ps = sp.logit("treat ~ edu + exp", d).predict(d)
w_ato = sp.ps_weights(ps, d["treat"], estimand="ATO")
sp.full_match(d, y="lwage", treat="treat", covariates=["edu", "exp"])
sp.sensemakr(d, y="lwage", treat="treat", controls=["edu", "exp"], benchmark=["edu"])
```

## Survey data

```python
design = sp.svydesign(d, weights="w", strata="stratum", cluster="psu", nest=True)
sp.svymean(["lwage", "hours"], design)
sp.svyglm("lwage ~ edu + female", design)
```

Use the design object for any weighted survey estimate. Passing the weight to
`sp.regress` alone gets the point estimate and the wrong standard error.

## Survival

```python
cox = sp.cox(data=d, duration="time", event="event", x=["treat", "edu"])
cox.ph_test()                                         # proportional hazards, report it
sp.kaplan_meier(d, duration="time", event="event", group="treat")
```

Parametric AFT, g-methods and target-trial emulation are in `pipeline-epi.md`.

## Bayesian

```python
post = sp.bayes_regress("lwage ~ edu + exp + treat", d, draws=2000, burnin=500, seed=1)
print(post.summary())
```

`sp.bayes_regress` and the `statspai.mcmc` samplers need no PyMC. Report
convergence diagnostics with any posterior. Prior settings are part of the
specification, so state them.

## Elsewhere

| Topic | Search for |
| --- | --- |
| spatial regression, Moran's I | `sp.sar`, `sp.sdm`, `sp.moran` (need a weights matrix) |
| demand estimation, production functions, dynamic choice | `sp.blp`, `sp.blp_instruments`; `sp.search_functions("production function")` |
| dynamic panels | `sp.xtabond`; `sp.route("dynamic_panel", ...)` |
| measurement error | `sp.simex`; `sp.search_functions("errors in variables")` |
| quantile effects | `sp.qreg`, `sp.qte` |
| finance event studies | `sp.abnormal_returns` |
