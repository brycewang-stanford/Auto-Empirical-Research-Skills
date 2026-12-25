# Experiments, observables, and what to control for

## Experiments

Randomization settles who is comparable on average. It does not settle attrition, non-compliance, or interference.
Report the ITT; compare attrition by arm; analyse at the level that was randomized; correct for several primary outcomes. If the study has not run yet, write the pre-analysis plan first.

## Selection on observables

**Assumes** the measured pre-treatment covariates capture every common cause of treatment and outcome. Accept that only with a *reason*:
the assignment process is documented, and you hold what the decision-maker saw. "We have many controls" is not a reason.

- Matching, weighting, regression and double machine learning (Chernozhukov et al. 2018) share this one assumption. A flexible learner handles functional form, not a missing confounder.
- Matching combined with DiD changes the assumption to *conditional* parallel trends. It does not remove it.
- **Overlap:** plot propensity scores by group. Where they do not overlap, there is no comparison, only extrapolation. Trimming (Crump et al. 2009) changes the population: say to whom the result applies.
- **Sensitivity is mandatory:** how strong would an omitted confounder need to be, compared with your strongest measured one (Cinelli and Hazlett 2020; Oster 2019)?
- Where possible, add an outcome the treatment cannot affect. A non-zero "effect" on it reveals confounding.

## Which variables to control for

Draw the graph: treatment, outcome, their causes, including unmeasured ones. For each candidate ask **"was it fixed before treatment, and why does it matter?"**
(Cinelli, Forney, Pearl 2024).

| Variable | Control? | Why |
|---|---|---|
| Common cause of treatment and outcome | Yes | Closes the back-door path |
| Cause of the outcome only | Optional | Precision, no bias |
| Cause of treatment only | No | Removes clean variation; amplifies bias from what is unmeasured. It may be an instrument |
| Mediator (treatment changes it, it changes the outcome) | No, for a total effect | Removes part of the effect |
| Common effect of treatment and outcome (collider) | Never | Creates a spurious association |
| Post-treatment sample filter (survivors, employed, listed firms) | Avoid | It is a collider in disguise |
| Pre-treatment, but caused by two unmeasured factors | Think | M-bias; usually smaller than confounding bias, so report both |

Classic traps: occupation in a returns-to-schooling regression; current firm size or leverage in a policy regression; wages only for those employed.

A graph records assumptions. The data can contradict it, through conditional independences it implies, but can never confirm it.
Check it with `scripts/check_variables.py` (see [variables.md](variables.md)); `dagitty` in R (Textor et al. 2016) handles larger graphs.

If no adjustment set works because a common cause is unmeasured, go back to the screen for variation in assignment. More controls are not the answer.
(The front-door route needs a measured mediator that carries the *whole* effect and shares no unmeasured cause with treatment or outcome. That is rarely believable.)

## Treatment that changes over time

If past treatment moves a variable that also drives later treatment (test scores and tutoring, health and medication), that variable is a confounder *and* a mediator: neither controlling nor omitting it is right.
Use weighting or the g-formula for treatment histories (Robins, Hernán, Brumback 2000). First write the trial you wish you had run: who is eligible, when the clock starts, which strategies
are compared (Hernán and Robins 2016). Most "immortal time" mistakes show up at that step.

## Mechanisms

Identification of the total effect does not identify the channel. Regressing the outcome on treatment *and* the mediator (the "three-step" mediation test)
needs the mediator itself to be as good as random. Prefer: effect of treatment on the mediator with the same design, heterogeneity the mechanism predicts, and outcomes that rival mechanisms would move differently.
