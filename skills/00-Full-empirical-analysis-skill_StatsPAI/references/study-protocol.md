# Study protocols: run the declared study and leave a record

> Reference file of the `statspai-analysis` skill. Read it when the folder
> holds a `protocol.yaml` / `protocol.json`, when the user asks for a
> pre-specified, preregistered, auditable or checkable analysis, or before
> you try more than one specification for a result somebody will report.

A protocol names one primary call, the variations reported beside it, the
checks with thresholds, and the questions a person answers. It adds no
estimator.

## If the folder already has a protocol

1. Read it. **Do not edit it.** A change is the user's decision.
2. `statspai protocol run <folder> --data <file> --model <your model id>`.
   Exit code 0 is complete, 3 is waiting for a person, 1 is stopped.
3. Waiting: show the user the question, word for word, and stop. Never run
   `statspai protocol approve` yourself and never answer in their name.
4. Complete: report the primary estimate with SE and interval, **every check
   that was not met**, the declared variations, and the number of estimates
   that were not declared. Take them from `report.md` in the folder.
   Describe the model from the call printed there: name the covariates that
   are in the formula and no others.
5. `statspai protocol verify <folder>` before you say it reproduces.

## If there is none and one is wanted

```python
import statspai as sp

df = sp.datasets.card_1995()
p = sp.analysis_protocol(
    "iv", y="lwage", treat="educ", instruments=["nearc4"],
    covariates=["exper", "expersq", "black", "south", "smsa"],
    checkpoint=True, title="Returns to schooling",
)
print(p)                 # show this to the user before anything runs
```

Templates: `did` (`id=`, `time=`, `cohort=`), `iv`, `rd` (`running=`,
`cutoff=`), `regression`. Adapt with `p.change("main", args={...})`,
`p.with_step(...)`, `p.without(...)`, or edit the saved file. Draft it from
the question and the design, **not from results you have already seen**. If
estimates already exist, say so to the user; the record will show it when
they were made in the same ledger.

```python
import tempfile

folder = tempfile.mkdtemp()
run = sp.run_protocol(p, df, folder=folder)
print(run.status)        # waiting
```

## An analysis the protocol does not declare

Allowed, and recorded with its reason:

```python
import os

ledger = os.path.join(folder, "specification-history.jsonl")
with sp.ledger_record(ledger, reason="user asked for OLS"):
    sp.regress("lwage ~ educ + exper", data=df, robust="robust")
print(sp.ledger_summary(ledger)["n_estimates"])
```

Then run the protocol again so that the report counts it. Never present
such an estimate as the planned one.

## What you may claim

- May: "declared before any estimate in this record", "reproduces from the
  same data", "n further estimates, not declared, listed in the report".
- May not: "no other analysis was run", "free of p-hacking", "the
  identifying assumption holds". The record cannot show any of these.
