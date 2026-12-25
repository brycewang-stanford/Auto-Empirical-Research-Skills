# Instrument family

**Compares** units that differ in treatment only because of something outside them.
**Recovers** the effect for compliers, the units the instrument moves (Imbens and Angrist 1994).
**Needs** relevance, as-good-as-random assignment of the instrument, exclusion, and monotonicity. Only relevance is directly testable.

## Settle these first

1. **Tell the first stage as a story.** Who takes treatment because of the instrument? If you cannot describe them, the estimand is unclear.
2. **Separate two arguments** that are often blended. *Independence*: the instrument is unrelated to other causes of the outcome.
   *Exclusion*: it has no other channel. A lottery gives the first, never the second.
3. **List the channels.** Write every path from the instrument to the outcome that skips treatment. One plausible path that cannot be closed is enough to stop.
   Rainfall, distance, historical variables and "average treatment of others in the same city or industry" usually have several.
4. **Whose effect?** If the policy question is about people the instrument does not move, a perfect IV still answers another question.

## Which version

| Situation | Use |
|---|---|
| Randomized offer, voluntary take-up | Report the ITT first; then IV |
| Cases assigned to judges, examiners, caseworkers | Leave-out leniency. Show assignment is random within court-time cells; test exclusion and monotonicity jointly (Frandsen, Lefgren, Leslie 2023). A leave-one-out rate does not contain the person's own decision: that it is slightly lower for the treated within one judge is arithmetic, and works against the first stage. It is not a flaw. Look instead at whether judges rank the same way for each kind of case |
| Covariates needed for independence | 2SLS with linear covariates need not be a proper average of complier effects; control flexibly (Blandhol, Bonney, Mogstad, Torgovitsky 2022) |
| Several instruments | Monotonicity becomes much stronger (Mogstad, Torgovitsky, Walters 2021). Prefer one instrument, or show each alone |
| Shocks times shares | Shift-share, below |

## Diagnostics

| Check | Supports the design if | If it fails |
|---|---|---|
| First stage, with effective F (Montiel Olea and Pflueger 2013) | Strong, with the sign the story predicts | Anderson-Rubin intervals, or stop. Do not search for another instrument in the same data |
| Anderson-Rubin interval, always, in just-identified models | Same conclusion as 2SLS | AR is the one to believe |
| Reduced form | Visible, with a sensible sign | No reduced form, no IV result |
| Effect where the first stage is zero (a group the instrument cannot move) | Zero | Exclusion fails: another channel exists |
| Instrument against predetermined characteristics | Unrelated | Independence is in doubt |
| Allowed exclusion violation (Conley, Hansen, Rossi 2012) | Conclusion survives a plausible direct effect | Report the breaking point |

F > 10 is not a safe harbour. With one instrument, the usual 1.96 needs a first-stage F of about 105 for a true 5% test
(Lee, McCrary, Moreira, Porter 2022); see also Andrews, Stock, Sun (2019).

**What the checks miss.** An overidentification test only asks whether instruments agree. They can share the same bias, or disagree because they move different people.
An IV estimate much larger than OLS is a warning: compliers may be unusual, or a small exclusion failure is being divided by a small first stage.

## Shift-share

Choose the source of identification and defend *that one*:

- **Shares** (Goldsmith-Pinkham, Sorkin, Swift 2020): initial shares are unrelated to outcome *changes*. Show Rotemberg weights; examine the few sectors that carry the estimate; test their pre-trends.
- **Shocks** (Borusyak, Hull, Jaravel 2022): many, independent, as-good-as-random shocks. Test shock balance, count effective shocks, control for the sum of shares if it is not one.

Units with similar shares have correlated errors. Use shift-share standard errors (Adão, Kolesár, Morales 2019), not only regional clusters.
