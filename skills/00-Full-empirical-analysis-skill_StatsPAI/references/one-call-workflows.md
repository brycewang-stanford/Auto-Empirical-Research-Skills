# One-call workflows: let the library do the checklist

> Reference file of the `statspai-analysis` skill. Read the section you need; `validate_api_claims.py` checks it against the installed StatsPAI: every `sp.*` name resolves, every `sp.*(...)` call in a code block binds to the real signature (for a function that takes `**kwargs`, to its agent schema or forwarding target), and the result attributes on the gate's smoke-fit list exist.

Each of these replaces several hand-written steps. Try them before assembling a
pipeline yourself, and report what they flag. All blocks below run on one panel
`df` with `worker_id / firm_id / year / first_treat_year / training / wage /
age / edu`.

## Data and environment check

```python
import statspai as sp

env = sp.doctor(probe_path=False)          # versions, optional backends, problems
env["ok"], env["problems"]

pre = sp.preflight(df, "callaway_santanna",
                   y="wage", g="first_treat_year", t="year", i="worker_id")
pre["verdict"]                             # PASS / WARN / FAIL, before any fit
[c["message"] for c in pre["checks"] if c["status"] != "passed"]

rec = sp.recommend(df, y="wage", treatment="training", id="worker_id", time="year")
print(rec.summary())                       # ranked estimators read off the data
```

`preflight` returns `WARN`, not `PASS`, for a method it has no checklist for.

## Difference-in-differences: the nine-step graded run

For any DID request that goes beyond one number, this is the first call. It
declares the target, audits the design, diagnoses TWFE, picks an
heterogeneity-robust estimator, tests pre-trends, runs the sensitivity
analysis and writes the report, grading every step.

```python
wf = sp.did_workflow(df, "wage", id="worker_id", time="year",
                     cohort="first_treat_year", covariates=["age", "edu"],
                     target="overall", control_group="nevertreated",
                     cluster="worker_id")
print(wf.summary())              # each step: PASS / CAUTION / ..., finding, action
wf.verdict                       # overall grade
wf.estimate, wf.se, wf.ci, wf.estimand
wf.step(3).finding               # one step: .status .finding .action .evidence
wf.checklist                     # DataFrame, one row per step (attribute, not a call)
wf.pending                       # list of what is still open
wf.violations(), wf.degradations
print(wf.report())               # prose paragraph for the methods section
wf.to_word("tables/did_workflow.docx")
fig = wf.plot()
```

State `target`, `control_group` and `cluster` explicitly. Step 1 marks a run
`CAUTION` when they are left to defaults, because each of them moves the number.
Use `treat=` (a 0/1 column) instead of `cohort=` when there is no
first-treatment column.

## Coming from Stata or R

```python
t = sp.from_stata("reghdfe wage training, absorb(worker_id year) cluster(firm_id)")
t["ok"], t["complete"], t["python_code"], t["untranslated_options"], t["notes"]

r = sp.from_r("feols(wage ~ training | worker_id + year, cluster = ~firm_id, data = df)")
r["python_code"]

# Or run the Stata text directly against a DataFrame (gen / keep / reg / ...):
fit = sp.stata("gen lw = ln(wage)\nreg lw training age, vce(cluster firm_id)", df)
print(fit.summary())
```

Translate first when the user hands you a do-file or an R script. `ok: False`
or a non-empty `untranslated_options` / `dropped` means the translation is not
the original specification: say so, and do not fill the gap by guessing.
`sp.stata` with several estimation commands returns the last one.

## After the fit: audit, summarise, scope

```python
cs = sp.callaway_santanna(df, y="wage", g="first_treat_year",
                          t="year", i="worker_id")

aud = sp.audit(cs)               # which checks a referee expects, and which are missing
print(aud.summary())             # each missing row names the function to run
sp.brief(cs)                     # one line: estimand, estimate, CI, N
cs.next_steps()                  # the estimator's own checklist
cs.violations()                  # assumption checks that failed
card = sp.result_card(cs)        # estimand, sample, inference, provenance, evidence
sp.validation_scope(cs)          # is THIS configuration covered by a parity test?
```

`audit` reports `missing` for a check nobody ran. Missing is not passed. After
running one, refit nothing: pass the evidence with `sp.audit(cs, evidence=...)`
or read the updated audit over MCP (`audit_result`).

## Whole-project orchestrators

`sp.causal(df, y=, treatment=, design=, ...)` runs diagnose, recommend,
estimate and robustness in one object (see `pipeline-econ.md` §4.6).
`sp.paper(df, question=, ...)` drafts a full write-up. Both record what they
could not do in `.degradations`. Read it before quoting anything they produced.
