# Discontinuity family

**Compares** units just on either side of a rule.
**Recovers** the effect at the cutoff only; with imperfect compliance, for compliers at the cutoff.
**Needs** potential outcomes that are continuous at the cutoff. Randomness near the cutoff is a helpful picture, not the usual assumption.

## Settle these first

1. **Is the rule written down, and is it followed?** Get the document. Plot treatment against the score. Discretion makes the design fuzzy; no jump ends it.
2. **Who knows the cutoff, and who controls the score?** Imprecise influence is fine. *Precise* control is fatal (Lee and Lemieux 2010).
   Ask about retakes, appeals, reported size, and officials who grade after seeing the threshold.
3. **What else changes there?** Round numbers and legal thresholds attract rules. If another rule shares the cutoff, a plain RD estimates the bundle.
4. **Is the observed score the one used?** Rounded or later-revised scores blur the assignment.
5. **Are scores held for the units that failed?** Award data often list winners' scores only. Then the limit from below cannot be estimated and neither can
   density or balance: there is no RD. Imputing scores, or pooling all losers as "just below", is a winner-loser comparison. Ask the agency for the losers' scores
   (even a band around the cutoff). Until then, consider DiD of winners against same-round rejected applicants, a much stronger assumption.

**Bundles.** If status brings a tax break *and* a subsidy, the RD recovers the effect of the status as a whole. That is fine when the question is about the status.
It is fatal when the question names one component. Set `other_rules_at_cutoff` relative to the treatment defined in step 1.

## Which version

| Situation | Use |
|---|---|
| Everyone past the cutoff is treated | Sharp RD |
| Treatment probability jumps | Fuzzy RD, i.e. IV at the cutoff: also needs exclusion, monotonicity and a real first stage |
| Another rule at the same cutoff; yours was added later | Difference-in-discontinuities (Grembi, Nannicini, Troiano 2016) |
| Several cutoffs | Estimate each, then pool; averaging hides different populations |
| Few distinct score values | Discrete running variable methods (Kolesár and Rothe 2018). Clustering on the score value is not a fix |
| A border | Geographic RD, below |
| A formula's slope changes | Regression kink (Card, Lee, Pei, Weber 2015); needs far more data |
| Units pile up at the threshold on purpose | Not an RD. The pile itself identifies a behavioural response: bunching (Kleven 2016) |
| The cutoff is a calendar date | See [design-scm-its.md](design-scm-its.md) |

## Defaults

Local linear, triangular kernel, data-driven bandwidth, robust bias-corrected interval (Calonico, Cattaneo, Titiunik 2014).
No global high-order polynomials (Gelman and Imbens 2019). Fix these before looking at the outcome.

| Check | Supports the design if | If it fails |
|---|---|---|
| Density at the cutoff (Cattaneo, Jansson, Ma 2020; McCrary 2008) | No jump in counts | Find the mechanism. A donut is a sensitivity check, not a repair |
| Predetermined covariates as outcomes | No jumps, judged jointly | Sorting, or a second rule |
| Treatment plotted against the score | A clear jump | Stop |
| Placebo cutoffs, one side at a time | No jumps | The functional form is doing the work |
| Bandwidth range around the chosen one | Estimate stable, intervals widening as it narrows | Curvature: shrink the window, accept the noise |

**What the checks miss.** Sorting in both directions can leave the density smooth. Balance on measured covariates says nothing about unmeasured ones.

The effect is for units **at** the cutoff. The bandwidth says which observations were used, not whom the effect is for: never write "firms scoring 52 to 68 gained".
Reviewer panels, offices and score months do not assign treatment, so they are not clusters by default; use them to look for sorting inside one of them.

**Do not** extrapolate to units far from the cutoff, or widen the bandwidth to reach significance.

## Borders

A border is a cutoff in two dimensions, and it usually separates whole governments, not one policy (Keele and Titiunik 2015). Before using one:

- list every policy that differs across it; prefer borders *within* a province or state where only this policy differs;
- show outcomes and covariates were smooth across it *before* the policy, or use difference-in-discontinuities over time;
- compare close points along the same border segment (segment fixed effects), not distance to the nearest border pooled across segments;
- ask who can move, commute or shop across. If comparisons are contaminated, drop a ring next to the border, and report how the estimate changes with its width.
  The ring trades contamination for comparability: state both sides of that trade;
- use standard errors that allow spatial correlation (Conley 1999), and show more than one distance cutoff.

A placebo border shifted into one side should show nothing.
