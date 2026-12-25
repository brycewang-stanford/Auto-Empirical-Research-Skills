# Naming the variables

A design is not finished until every column has a job. In a benchmark of published studies, a strong model picked the right design family for about four in five questions
but got the whole specification right for fewer than two in five; the misses were left-out controls, a mislabelled estimand, the wrong treatment
column and post-treatment controls (Sawarni, Tan, Syrgkanis 2026). Work through this list with the codebook open.

**Draft first, then check.** Write down the specification you would choose from the codebook alone. Then go through the list to challenge it, and change a column only when a rule below gives a specific reason for this study.
(In tests, a small model that followed the list from scratch named the effect more accurately but chose controls slightly worse than without it.)

## 1. Give every column one role

Read the whole codebook once before choosing anything, and label each column:

| Role | Signs |
|---|---|
| Treatment, outcome | The words of the question |
| Unit, time | The identifier of whatever is observed repeatedly (firm, county), not the treated / comparison flag; the period index |
| Score | A continuous measure that a rule, a margin of victory or a birthday compares with a threshold. Centred scores have their cutoff at 0 |
| **Source of variation** | A column that would be odd to collect unless it moves treatment: a lottery or offer, eligibility, a rule's predicted value, distance, weather, sex or order of children, someone else's assignment, a supply-side or lagged driver of treatment |
| Other treatment | Another policy, occupation, candidate type or programme that switched on in the same units |
| Before treatment | Fixed characteristics and baseline values |
| After treatment | Anything measured, chosen or updated later, including other outcomes |
| Derived | Leads, lags, logs, interactions, components, missing-value flags |

A source of variation is not one more control. If treatment was chosen by the units, or by someone with a stake, and such a column exists, consider it as the **instrument** first,
and check exclusion (step 4 of the skill). Putting it on the control side throws away the clean variation and can amplify the bias.
Use the column that was actually assigned (each randomized arm the question is about, the predicted or eligible status), not a pooled or realized version of it.

## 2. Treatment and outcome columns

- Reread the question and match **its** words: level, change, log, share, lead or lag. `turnout`, `turnout_change` and `log_turnout` answer different questions.
- Treatment is what the question asks about. In an IV or fuzzy design it is the *received* treatment; the offer, rule or eligibility flag is the instrument.
- In a panel, use the column that switches on when treatment starts for that unit, not the ever-treated group flag, unless the regression builds the interaction itself.
- Pick one column. If several fit, take the one whose dates and units match the question, and say what the others would have measured.
- If the column has to be built (a dummy from years of schooling, pay per hour from pay and hours), name the new variable and give its formula.

## 3. Which effect

| Design | Label | Average over |
|---|---|---|
| Experiment, full compliance | ATE | Everyone in the experiment |
| Offer or instrument | LATE | Units whose treatment the instrument moves |
| Sharp cutoff | CATE at the cutoff | Everyone *at the cutoff*. Not ATE: it is conditional on the score. Not LATE: everybody complies |
| Fuzzy cutoff | CLATE at the cutoff | Compliers at the cutoff |
| DiD, synthetic control | ATT | Treated units, in treated periods |
| Observables | ATE, ATT or ATC | Everyone, the treated, or the untreated. Choose from the question, not the software default |

"Among those who did not get it, what would it have done?" asks for the ATC. "Among those who got it" asks for the ATT.

## 4. Controls: decide on every pre-treatment column

Two opposite mistakes: dropping a confounder because the list looks long, and adding a column because it is there.

1. **When was it fixed?** Before treatment: eligible. After: out, unless you can say why treatment cannot move it. Unknown: find out.
2. **What does it do?** Common cause: in. Cause of the outcome only: optional. Cause of treatment only: out. See the table in [design-selection.md](design-selection.md).
3. **What does this design need?**
   - *Observables:* every measured common cause. Leaving one out needs a reason; brevity is not one.
   - *DiD:* unit and period effects already remove fixed differences and common shocks, so what matters is what still changes over time. Go through the codebook for each:
     - **in:** things that drive *both* adoption and the outcome (politics, income, need), at a lagged or pre-treatment value; a change in how the outcome is measured or reported; an **other treatment** (step 1) in the same units;
     - **out:** anything treatment can move, at its current value, even with fixed effects (Caetano, Callaway, Payne, Sant'Anna 2022); parts of the outcome; leads and interactions of treatment.
     - A codebook with lagged covariates is a hint that the authors thought trends depend on them. Leave them out only for a reason.
   - *IV:* choose controls for the **instrument**, not for the treatment. What makes this instrument differ across units, apart from chance? Put that in: randomization strata; unit and period effects in a panel; the total or the variable a rule is written on;
     geography and size when the instrument is built from them. Other baseline variables only add precision.
   - *RD:* none needed; the score enters as the running variable. Covariates only add precision.
4. **Is it the treatment or the outcome in disguise?** Leads, lags, interactions with treatment, numerators, denominators, parallel measures of the outcome: out. A pre-treatment lag of the outcome is a real choice, not an automatic control. Say which assumption it buys.

## 5. The sample

A filter is a control. "Active customers", "firms still listed", "people who opened the email" condition on something treatment may have changed. Define the sample by what was true before treatment.
If everyone had already been exposed before the data begin, the data can speak to continuing or stopping, not to starting.

## 6. Check it

```bash
python3 scripts/check_variables.py card.json --data panel.csv
```

The script reads the `variables` object of the card. It finds roles left empty, columns playing two roles, controls treatment could have changed, controls that are a relabelled treatment, and columns nobody decided on.
Give it a `graph` and it also applies the back-door criterion (Pearl 1995): which path is still open, the smallest measured sets that close it, or that none does. For instruments it looks for a route to the outcome that bypasses treatment.

- Write arrows as `"cause -> effect"`; `"a <-> b"` is an unmeasured common cause. Put unmeasured causes **in**: a graph without them always says yes.
- `absorbed` lists what the design removes by itself, for example fixed city traits under city effects. Do not list time-varying causes there.
- The `testable` notes are independences your graph predicts. One that fails in the data refutes the graph; none failing does not confirm it.
- A graph is required for `selection-on-observables` and worth drawing wherever controls or an instrument are argued about.
