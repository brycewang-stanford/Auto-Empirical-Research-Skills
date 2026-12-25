# Threats, checks, and what the checks miss

Name each threat as an event with an actor: "cities that expected to be picked cut emissions early", not "endogeneity".

| Threat | Ask | Check | The check misses | If present |
|---|---|---|---|---|
| Selection on trend | Who chose, using what information? | Read the selection document; pre-period paths | Trends that would have started later | Drop DiD; synthetic control, triple difference, or a cutoff in the selection rule |
| Mean reversion | Were units picked at a peak or trough? | Longer pre-period; effect on untreated units picked at a similar moment | Persistent shocks | Compare with units at the same turning point |
| Anticipation | When could they first have known? | Restart the clock at the announcement | Private information | Move the reference period; count the early response as part of the effect |
| Simultaneous policy | What else started there, that year? | Search the policy record by place and date; outcome only the other policy affects | Unpublished measures | Triple difference; drop overlapping units; otherwise claim the bundle |
| Spillovers | How would a comparison unit notice? | Estimate by distance, trade or labour links | Economy-wide effects shared by all | Drop exposed units, or estimate exposure (Butts 2021). Displacement can double the apparent effect |
| Composition | Who left, entered or merged? | Treatment as a predictor of being in the sample | Change within units | Balanced panel *and* bounds; not one alone |
| Reverse causality | Could the outcome have caused treatment? | Leads of treatment | Fast feedback | A design with outside timing |
| Measurement change | Did the policy change how the outcome is recorded? | A second source for the same outcome | Both sources affected | Use the other source. Inspections raise *recorded* violations |
| Weak rule | Was the policy enforced on the start date? | Take-up or spending jump | Slow enforcement | Date by implementation, or report ITT |

## Inference is part of the design

1. Cluster where treatment was assigned, not where data were recorded (Abadie, Athey, Imbens, Wooldridge 2023). If people were drawn one by one within lottery strata, the strata go in as fixed effects, not as clusters.
2. Count *treated* clusters. Below about 10, or with very unequal clusters, the asymptotics fail: use randomization inference that mimics the real assignment (MacKinnon, Nielsen, Webb 2023; Conley and Taber 2011).
3. Neighbours are not independent: add spatial standard errors as a second column.
4. State the smallest effect the design could detect. "Insignificant" from an underpowered design is not evidence of no effect.
   With panel data, estimate it without seeing the effect: keep only never-treated units, assign the real cohort pattern to them at random a few hundred times, run the *planned* estimator
   (same reference period, same clustering), and take 2.8 times the standard deviation of the placebo estimates (80% power, 5% test).
5. Count the outcomes, samples and specifications tried. Hand off to the AERS p-hacking collection for a specification audit.

## Phrases to replace

| Do not write | Write |
|---|---|
| "The parallel trends assumption is satisfied" | "Pre-policy coefficients are small, and the result survives violations up to M times the largest of them" |
| "The instrument is exogenous (Hansen p = 0.4)" | "The instruments do not disagree; exclusion rests on the argument above" |
| "PSM solves endogeneity" | "Matching removes differences in the measured covariates listed" |
| "Adding fixed effects controls for unobservables" | "Fixed effects remove what is constant within units / common to a period" |
| "The policy is a quasi-natural experiment" | Who decided, by what rule, and why that is unrelated to the outcome's path |
