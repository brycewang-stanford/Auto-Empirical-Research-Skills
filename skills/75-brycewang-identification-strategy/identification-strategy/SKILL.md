---
name: identification-strategy
description: Choose the causal identification strategy for an empirical study, before any estimation. Starts from how treatment was assigned and which units can be compared, screens 15 research designs (experiment, encouragement, RDD, geographic RD, diff-in-disc, kink, DiD / event study, triple difference, exposure (dose) DiD, synthetic control, shift-share, IV, matching / DML, RD in time, interrupted time series), checks the claimed design against the data and the controls against a causal graph, and returns a design card with the estimand, counterfactual, identifying assumption, variables, diagnostics and next skill, or says the effect is not identified. Use when the user asks which method or design fits their data, whether a comparison or control group is credible, what the counterfactual is, which variables to control for (DAG, bad controls), how to date a policy or its pilot batches, or how to write the identification section of a proposal. Chinese triggers - 识别策略, 因果识别, 反事实, 对照组, 处理组, 内生性, 准自然实验, 政策评估, 试点批次, 开题报告, 该用什么方法.
---

# Identification Strategy

Decide what comparison can answer the question, what must be true for it to work, and what
evidence would sink it. Estimation belongs to the next skill.

Reply in the user's language. When replying in Chinese, also read
[references/chinese-proposal.md](references/chinese-proposal.md) for terms and wording.

## Rules

1. **Assignment before method.** Never open with "use DiD". First establish who got treated, who decided, by
   what rule, and when. A method name offered by the user is a claim to check, not an input.
2. **"Not identified" is a valid answer.** If no design survives, say so, then give the closest descriptive
   question the data can answer and the one change (data, variation, comparison) that would unlock a design.
3. **Unknown is not false, and not true.** Leave a fact `null` until the user or the data settles it. Never fill in
   an institutional detail, policy date or pilot list from memory; see [policy-timing.md](references/policy-timing.md).
4. **A passed test is not a proof.** Parallel trends, exclusion, continuity and unconfoundedness are about outcomes
   nobody observes. State what each check can detect, and what it cannot.
5. **Design before results.** Do not compare designs by which gives the larger or more significant estimate. If the user has
   already seen estimates, record that on the card.
6. **One primary design.** Name a runner-up only if it rests on a *different* assumption. Two estimators on the
   same variation are one design, not two confirmations.

## Where to start

| The user has | Do |
|---|---|
| A topic or a policy, no design | The whole workflow |
| A design, and doubts about it | Steps 2 and 3 on the claimed design, then 4 to 7 |
| A design already carried out or agreed, and a codebook | Step 6 only: read [variables.md](references/variables.md) and fill in the columns. No facts file or card unless something looks wrong |

## Workflow

### 1. Fix the question

Write one sentence: *effect of [treatment, versus what alternative] on [outcome] for [whom], over [horizon]*.
"Versus what" is the counterfactual. If the user cannot name the alternative state, stop there and work it out.
Mark which effect they need (everyone, the treated, those at a margin). It decides later whether a design
answers *their* question. If the sample is filtered on something treatment could change (active users, surviving firms), fix that first.

### 2. Collect the facts

Copy [assets/facts_template.json](assets/facts_template.json) to the project and fill in what is known. Each value is `true`,
`false`, a count, or `null`. **Enter the user's own claims first** ("clean 2x2" is `staggered: false`): the next step can only
catch a contradiction with something written down.

If there is a data file, let it speak first. The profiler reads treatment
structure, and at most whether the outcome is missing, never its values:

```bash
python3 scripts/profile_data.py panel.csv --unit firm --time year --treat pilot --assigned-at city \
    --outcome patents --claimed-start 2014 --facts facts.json --write facts.json
python3 scripts/profile_data.py apps.csv --running score --cutoff 60 --treat funded --facts facts.json --write facts.json
```

Exit code 3 means the facts file and the data disagree (for example "one policy date" but three adoption
cohorts). Resolve every conflict with the user before going on. The data are not automatically right: a conflict can also be a coding error.

For a policy, build the timeline from the official documents with [policy-timing.md](references/policy-timing.md).

### 3. Screen

```bash
python3 scripts/screen_designs.py facts.json          # add --json for a machine-readable result
```

Ask the user the top questions under "Ask next", at most three per turn, and rerun. Stop asking when no
remaining answer could change the leading design. Without Python, apply the table below by hand.

Designs listed as "Not explored" can be closed with one sweep question: *"Was there any lottery, written cutoff, formula with a
kink, or outside push (quota, distance, national shock) in who got treated?"* A "no", or a description of assignment that leaves
no room for them, sets those facts to `false`. Silence does not.

If you cannot ask (a one-turn request), answer now: the verdict on current facts, a setup conditional on the open facts
("if cities were not picked for their trend, then ..."), and the three questions that matter most.

| What the variation looks like | Design | What kills it |
|---|---|---|
| A lottery assigned treatment | Experiment | Interference, differential attrition |
| A lottery assigned an offer | Encouragement IV | The offer matters by itself |
| A written cutoff on an observed score | RD (sharp / fuzzy) | Precise sorting; another rule at the same cutoff |
| Same, but another rule shares the cutoff and yours came later | Difference-in-discontinuities | The old jump was itself changing |
| An administrative border | Geographic RD | The border bundles other policies |
| A formula changes slope | Regression kink | Sorting; too little data |
| Units start at known dates, others have not yet | DiD / event study | Chosen for their trend; simultaneous shock |
| Same, plus an unaffected group inside treated units | Triple difference | The groups' gap was already moving differently |
| Everyone treated, some far more exposed | Exposure (dose) DiD | Exposed units already on another path; relative effect only |
| One or a few treated units, long history | Synthetic control / synthetic DiD | Poor pre-fit; donors affected |
| Common shocks times local shares | Shift-share | Neither shares nor shocks defensible |
| Something outside shifts treatment | IV | Another channel to the outcome |
| Everyone treated at once, equally | RD in time / interrupted time series | Any other change at that date |
| Only measured covariates separate the groups | Matching / weighting / DML | Any unmeasured common cause |

The order reflects how much is known about assignment. It is a default, not a law: a strong DiD beats an RD with heaping at the cutoff.

### 4. Attack the leading design

Read the design's reference (table below) and [threats.md](references/threats.md). Then write, for this study and not in general:

- the strongest story in which the estimate is wrong, naming a concrete actor or event;
- the direction of the bias under that story;
- the observable that would differ if the story were true.

If the story cannot be answered, move to the next candidate or lower the claim.

### 5. Check the estimand still answers the question

State whose effect the design recovers, then compare with step 1. An RD at a score of 60 says nothing direct about applicants
at 90; an IV speaks for units the instrument moves. If the design answers a different question,
say which one, and let the user choose between changing the question and changing the design.

### 6. Name the variables

Follow [variables.md](references/variables.md) with the codebook open: treatment and outcome columns, what the design itself needs (unit and time,
running variable and cutoff, instrument), and a decision on **every** pre-treatment column, in or out, with the reason. Look for the column that moves treatment from outside before listing controls: it is an instrument or a score, not a control. Never condition on something treatment could have changed.
When controls or an instrument are in dispute, draw the graph, unmeasured causes included.

```bash
python3 scripts/check_variables.py card.json --data panel.csv     # --data is optional
```

It reports open back doors, bad controls, the smallest sufficient control sets, and columns nobody decided on. Without Python, apply the list in the reference by hand.

### 7. Write the design card

Fill in the card and validate it (this repeats the variable check, without the data):

```bash
python3 scripts/screen_designs.py facts.json --card card.json
```

```json
{
  "question": "effect of X (vs. what) on Y for whom, over what horizon",
  "estimand": "ATT for ...",
  "design": "did",
  "verdict": "proceed-with-limits",
  "comparison": "who stands in for the counterfactual, and why them",
  "identifying_assumption": "one sentence, in this study's terms",
  "why_plausible": "institutional facts, with sources",
  "untestable": "what no diagnostic here can show",
  "variables": {
    "treatment": "column", "outcome": "column", "unit": "column", "time": "column",
    "controls": {"size_2010": "before"}, "excluded": {"exports": "treatment may change it"},
    "graph": ["size_2010 -> pilot", "size_2010 -> patents"], "unmeasured": []
  },
  "diagnostics": [{"check": "...", "supports_if": "...", "if_fails": "what we will do, decided now"}],
  "inference": "level of clustering or randomization, and why",
  "claim_limit": "strongest sentence the paper may write",
  "next_step": "skill or data task",
  "open_questions": [],
  "estimates_already_seen": false
}
```

`design` takes an id printed by the screener, or `none` when the verdict is `not-identified`. A diagnostic
without an `if_fails` is decoration: decide the consequence before seeing the result.
A `need-facts` card only needs `question`, `design` (the leading one, or `none`), `verdict`, `open_questions` and `next_step`; a
`not-identified` card needs `question`, `design`, `verdict`, `claim_limit` and `next_step`.
[assets/example_card.json](assets/example_card.json) is a complete example.

Reply in prose: verdict, design, assumption, biggest threat, next step. Save the card as a file and link it. Paste the JSON
into the reply only when a router or the user asks for it, or when files cannot be written.

## Verdicts

| Verdict | Meaning | Then |
|---|---|---|
| `proceed` | No known violation, all listed threats checked | Hand off |
| `proceed-with-limits` | Usable; the limits go in the paper | Hand off with the limits attached |
| `need-facts` | A missing fact decides it | Ask, or profile the data |
| `not-identified` | No design survives | Descriptive question plus what would unlock a design |

## References

| Read | When |
|---|---|
| [design-did.md](references/design-did.md) | DiD, event study, staggered, dose or exposure, cohort DiD, triple difference |
| [design-rd.md](references/design-rd.md) | Cutoffs, borders, kinks, difference-in-discontinuities |
| [design-iv.md](references/design-iv.md) | Instruments, encouragement, judge / examiner designs, shift-share |
| [design-scm-its.md](references/design-scm-its.md) | Few treated units, or everyone treated at once |
| [design-selection.md](references/design-selection.md) | Experiments, observables, DAGs, which controls are bad |
| [variables.md](references/variables.md) | Every finished design: columns, estimand label, controls in and out, causal graph |
| [threats.md](references/threats.md) | Every study: threat, symptom, check, what the check misses; inference |
| [policy-timing.md](references/policy-timing.md) | Any policy: document trail, batches, anticipation, overlapping policies |
| [handoff.md](references/handoff.md) | Which AERS skill runs the chosen design; router contract |
| [chinese-proposal.md](references/chinese-proposal.md) | Any reply in Chinese; 开题报告 / 学位论文 structure |
| [citations.md](references/citations.md) | Sources, each with a DOI. Cite only from here, or verify first |
