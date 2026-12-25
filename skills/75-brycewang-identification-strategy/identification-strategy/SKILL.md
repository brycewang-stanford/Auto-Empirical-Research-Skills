---
name: identification-strategy
description: Choose or vet the causal identification strategy of an empirical study, before estimation. Starts from how treatment was assigned and which units can be compared, screens 15 research designs (experiment, encouragement, RDD, geographic RD, diff-in-disc, kink, DiD / event study, triple difference, dose DiD, synthetic control, shift-share, IV, matching / DML, RD in time, interrupted time series), audits a planned design against the data file, checks controls against a causal graph, and returns a design card (estimand, counterfactual, assumption, variables, diagnostics, next skill) or says the effect is not identified. Use when the user asks which method fits their data, whether a planned regression or comparison group is credible ("can I go ahead?"), which controls to include (DAG, bad controls), how to date a policy or its pilot batches, or how to write the identification section of a proposal. Chinese triggers - 识别策略, 因果识别, 反事实, 对照组, 内生性, 准自然实验, 政策评估, 试点批次, 开题报告, 该用什么方法, 设计能不能用.
---

# Identification Strategy

Decide what comparison can answer the question, what must be true for it to work, and what
evidence would sink it. Estimation belongs to the next skill.

**Is there a data file? Then the first command you run on it is `scripts/audit.py`, before any analysis of your own** (see "Where to start"). Do this for every file, also when you are sure what
to check, and when several questions come at once. It looks for problems that a planned regression, a balance table and flat average leads do not show. Your own checks come after it.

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
5. **Design before results.** Settle the verdict before computing any treatment effect. Afterwards, put the planned estimate next to the repaired one, to show what the problem does to the number. Do not compare designs by which gives the larger or more significant estimate. If the user has
   already seen estimates, record that on the card.
6. **One primary design.** Name a runner-up only if it rests on a *different* assumption. Two estimators on the
   same variation are one design, not two confirmations.

## Where to start

**If there is a data file, audit it before giving any opinion.** One command, no setup files:

```bash
python3 <this skill's folder>/scripts/audit.py data.csv          # lists the columns and what each design needs
python3 .../audit.py data.csv --design did --outcome y --unit city --time year --treat pilot --controls gdp,pop
python3 .../audit.py data.csv --design rd  --outcome y --running score --cutoff 60 --treat funded
python3 .../audit.py data.csv --design iv  --outcome y --treat college --instrument near --controls age --cluster county
```

Designs: `did` (event study, staggered; the outcome in the scale of the plan, so add a log column if the plan uses logs), `ddd`, `sc`, `rd` (sharp or fuzzy), `iv`, `observables`, `experiment`, `its`; `--help` lists the roles.
Enter the design, dates, controls and clustering **as the user states them**, so that the audit can contradict them. It tests every column, also those
the user did not mention: covariates or policies that move with treatment, pre-trends, sorting and jumps at a cutoff, first stage at the right
level, overlap, attrition, donors with their own shock. Give every column its real role and leave `--ignore` alone: the problem often sits in a column that looks irrelevant.
It does not use outcomes of treated observations, so it cannot show the effect. One exception: with an instrument, it reads the outcome in groups where the instrument does not move treatment. Then:

- `FATAL`: say so first, with the number. Do not pass the design as it stands; give the repair or the design that survives.
- `DECIDE`: one fact settles it (usually: was this column fixed before treatment?). Read the user's description first. If it does not say, the design is **not a go as planned** until it is settled: say what follows from each answer. "Go, but check whether something else also jumps there" buries the problem.
- `LIMIT`: goes on the card. Not a reason to reject.
- No FATAL or DECIDE: accept the design plainly. Do not invent a flaw to look careful; list the untestable parts briefly.
- Take the repair from [repairs.md](references/repairs.md): for each finding, what can rescue the study and which popular fix does not.
- A finding is a lead, not a verdict: look at the rows behind it (which units, which dates, how large) before repeating it. Follow up anything the audit does not cover.
- List the factual claims in the request (sample size, balanced, one start date, "no exceptions", "F above 10", "pre-trends are flat", an excellent fit) and check each one in the file.
- Then write the reply as in step 8. Use the user's terms, never the labels `FATAL` or `DECIDE`.

| The user has | Do |
|---|---|
| A data file and a design | The audit, then steps 4 to 7 on what it found |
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

With a data file, the audit above has answered most of the structural facts. To fill a facts file from the data instead of by hand:

```bash
python3 scripts/profile_data.py panel.csv --unit firm --time year --treat pilot --assigned-at city \
    --outcome patents --claimed-start 2014 --facts facts.json --write facts.json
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

Save the card as a file and link it. Paste the JSON into the reply only when a router or the user asks for it, or when files cannot be written.
A question about a data file needs no card unless the user or a router wants one; it needs step 8.

### 8. Write the reply

The reader must be able to act on it without asking back. In this order, using the space the user allows:

1. **Verdict on the plan as written**: go or no-go, in the first line, with the reason in one sentence. A design that needs a different sample, comparison group, base period or claim is a no-go as planned.
2. **The evidence that decides it**: two or three numbers from the file, with units, dates and which units they describe.
3. **What it does to the estimate**: the planned specification and the repaired one side by side, each with its standard error or interval, computed on the file. Recompute every number you quote with the exact specification you name.
4. **Why the user's own check did not show it**: flat pre-trends cannot reveal spillover after the start; an F above 10 with robust errors ignores that the instrument varies by county.
5. **The specification to run**: the equation, the sample, base period or bandwidth, fixed effects, each control in or out with the reason, the level of clustering, and two or three checks with what to do if they fail. If nothing can be repaired, the data or variation that would unlock a design.
6. **What the paper may say**: the sentence the evidence supports, for whom, and what remains untestable.

Read the reply once more against the file. These errors are common and cost the reader's trust:

- An interval that includes zero reported as an effect. Say what it rules out.
- A repair that catches only part of the problem. Remove every unit the cause touches, not just those one column shows, then audit the repaired sample again.
- A base period, bandwidth or window moved because of a bump that is within noise. Change it for a reason known before looking.
- Standard errors clustered above the level that was assigned (by school or lottery round, when pupils were drawn within it). Cluster where treatment was assigned; possible spillovers are no reason to cluster higher, they bias the contrast itself.
- "The effect differs by county", "the instrument shifts only some": claimed without a test of the difference.
- A story told as a finding: who manipulated, why records changed, which channel. Say what the file shows and which explanations it leaves open.
- "Robust" said of an estimate because it barely moves across specifications that share the same comparison group, sample or filled-in data.
- "Parallel trends hold" or "traits are balanced" from an average. Look within the main kinds of unit (coast and inland, men and women, each review channel) before saying so.
- "Those who won and enrolled did better than the others" for an IV result. It is the effect for people whose treatment the instrument changed.
- "One-sided non-compliance", "no one above the line": tabulate treatment against assignment first. Groups formed by treatment received (all who did not enrol) are not comparable, so a gap between them tests nothing.
- A confounder dropped because it was recorded late, though it decided who was treated. Keep the people for whom it was recorded before.
- Advice against something the user never proposed.
- A no-go because provinces or industries were on different paths *from each other*. What matters is treated against comparison units, overall and within each province. If those move together and the estimate barely changes with province trends, the design stands and the trends are a robustness row.
- A repair that brings a new flaw: a control treatment may move, unit or regional trends that absorb an effect that builds up, a control that takes up nearly all the variation in the instrument.
- A joint test of many leads with few clusters (say 20 leads, 30 clusters). It rejects or passes at random; report the slope or a few averaged leads.
- "Upper bound" or "lower bound" without the argument for the sign of the bias.

For a sound design, the same order: the numbers that support it, the specification, what may be said. The paper may then claim an effect, under the named assumption; do not water it down to "is associated with".
Attach no conditions about things the user never proposed. Judge the user's plan, not a different one: do not reject it for a fixed effect or control they did not list. Never mention the script or its labels.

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
| [repairs.md](references/repairs.md) | After every audit finding |
| [variables.md](references/variables.md) | Every finished design: columns, estimand label, controls in and out, causal graph |
| [threats.md](references/threats.md) | Every study: threat, symptom, check, what the check misses; inference |
| [policy-timing.md](references/policy-timing.md) | Any policy: document trail, batches, anticipation, overlapping policies |
| [handoff.md](references/handoff.md) | Which AERS skill runs the chosen design; router contract |
| [chinese-proposal.md](references/chinese-proposal.md) | Any reply in Chinese; 开题报告 / 学位论文 structure |
| [citations.md](references/citations.md) | Sources, each with a DOI. Cite only from here, or verify first |
