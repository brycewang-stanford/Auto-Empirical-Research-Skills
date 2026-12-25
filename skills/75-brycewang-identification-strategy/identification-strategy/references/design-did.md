# Difference-in-differences family

**Compares** the change in treated units with the change in units not (yet) treated.
**Recovers** the ATT for treated cohorts, over periods that have a clean comparison.
**Needs** parallel trends in the chosen scale, no anticipation, no spillovers onto comparisons.

## Settle these first

1. **Why these units, why then?** Chosen for past level: usually survivable. Chosen for past *trend*, or for a temporary
   dip or spike: parallel trends fails by construction, or mean reversion masquerades as an effect.
2. **Levels or logs?** Parallel trends in one generally does not imply it in the other unless assignment is close to random
   or the outcome distribution is stable (Roth and Sant'Anna 2023). Pick the scale from the economics, before results.
3. **Who is clean?** Never-treated units, or units not yet treated. Prefer never-treated if they resemble the treated;
   prefer not-yet-treated if the never-treated are a different kind of place. With no never-treated units, nothing is
   identified once the last cohort starts.
4. **At what level was treatment assigned?** Firm data with a city policy is a city-level design. The effective
   sample is the number of cities.

## Which version

| Situation | Use |
|---|---|
| One start date, binary, untreated group exists | Two-way fixed effects is fine: without covariates it averages post-period ATTs even if effects vary. Show the event study |
| Several start dates | Callaway-Sant'Anna, Sun-Abraham, Borusyak-Jaravel-Spiess imputation, or de Chaisemartin-D'Haultfœuille. Static two-way fixed effects uses already-treated units as comparisons, and weights can be negative |
| Treatment switches off or on repeatedly | de Chaisemartin-D'Haultfœuille estimators; state what is assumed about carry-over |
| Dose | Comparing doses needs *strong* parallel trends: units at different doses would have had the same response at each dose. Otherwise report dose-specific effects against the untreated (Callaway, Goodman-Bacon, Sant'Anna 2024) |
| Everyone treated on one date, exposure differs | `dose-did`: exposure fixed *before* the policy, interacted with period. The assumption is equal trends without the policy at every exposure level, not that low-exposure units are unaffected. There is no untreated group, so it recovers the effect of more versus less exposure and never the national total. Multiplying by average exposure is not a total effect |
| Birth cohorts by region intensity | Cohort DiD (Duflo 2001): cohorts too old to be affected are the pre-period; use a placebo between two unaffected cohorts |
| Unaffected group inside treated units | Triple difference: needs only that the *gap* would have moved in parallel (Olden and Møen 2022). Not two separate parallel-trends assumptions |
| Under about 10 treated units | Conley-Taber or randomization inference, or synthetic control |

## Diagnostics

| Check | Supports the design if | If it fails |
|---|---|---|
| Event study from the estimator actually used | Pre-period coefficients small *relative to the effect claimed*, with tight intervals | Rethink the comparison group; do not add trends until it passes |
| Sensitivity to violations (Rambachan-Roth) | The conclusion survives a post-period violation as large as the worst pre-period one | Report the breakdown value and weaken the claim |
| Goodman-Bacon weights, if two-way fixed effects is shown at all | Little weight on already-treated comparisons | Drop that column |
| Placebo outcome or placebo group | No effect where none is possible | A common shock is present |
| Move the start date to the announcement | Same path | Anticipation: reset the reference period |
| Drop neighbours of treated units | Estimate stable | Spillovers: model exposure rings |

**What pre-trend tests miss.** They often have low power, and reporting only designs that pass distorts the estimates that remain
(Roth 2022). Flat pre-trends are not sufficient for parallel trends afterwards. Say "we find no evidence of differential
pre-trends", never "parallel trends holds".

**Inference.** Cluster at the assignment level (Bertrand, Duflo, Mullainathan 2004). With few treated clusters the
usual standard errors, and often the wild bootstrap too, are unreliable (MacKinnon, Nielsen, Webb 2023).

**Common mistakes.** Controlling for post-treatment covariates. Unit-specific trends as a cure (they can absorb a dynamic effect).
Matching on pre-period *outcomes* without considering mean reversion. Calling the last pre-period "zero" when it is the omitted category.
