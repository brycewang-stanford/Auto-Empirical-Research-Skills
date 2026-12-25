# Few treated units, or everyone treated at once

## Synthetic control

**Compares** a treated unit with a weighted average of untreated ones that tracked it beforehand (Abadie 2021).
**Recovers** the effect on that unit, period by period.
**Needs** a close pre-treatment fit over a long period, donors that were not affected, and no other shock to the treated unit.

Use it for one or a few aggregate units. With many treated units and moderate pre-periods, synthetic DiD (Arkhangelsky et al. 2021) or DiD uses the data better.
Synthetic DiD does not rescue a short history: it learns its weights from the pre-period too.

- **Donors:** same kind of unit, no similar policy, no spillovers, no large shock of their own. Fix the pool from institutional facts, before fitting.
- **Fit first:** if the synthetic unit does not track the treated unit beforehand, do not read the gap afterwards. Use the augmented version (Ben-Michael, Feller, Rothstein 2021) and show how much it extrapolates, or stop.
- **Extreme unit:** a national capital or the largest city may lie outside any weighted average of others. Work in changes or an index, or accept that no donor exists.

| Check | Supports the design if | If it fails |
|---|---|---|
| Hold out the last part of the pre-period | The gap stays near zero there | Fit was noise |
| Backdated treatment | No effect before the policy | Anticipation or overfitting |
| Same method on every donor | Treated unit's post/pre error ratio is extreme | The gap is ordinary |
| Leave out each important donor | Same path | One donor drives it |

With J donors the smallest possible placebo p-value is 1/(J + 1): 19 donors are needed to reach 0.05 at all.

## One series, no comparison

**Interrupted time series** projects the pre-policy path forward. **RD in time** compares days just before and after a date.
Both assume nothing else changed at that date. That is a strong claim: dates attract seasonality, fiscal years, price changes and other policies (Hausman and Rapson 2018).

Before accepting either, look for a comparison:

- units exposed much less to the same national policy (dose DiD);
- an outcome the policy cannot affect, in the same place;
- the same calendar window in earlier years (difference out the season).

If none exists: model seasonality and autocorrelation, test false dates, show the forecast's own error on a held-out stretch of the pre-period, and list every other event near the date.
RD in time identifies a short-run change; as the window grows, it turns into an ITS and relies on the trend model.

## Choosing between them

| You have | Lean towards |
|---|---|
| One treated unit, 5+ untreated, long history | Synthetic control |
| Several treated, many untreated | Synthetic DiD or DiD |
| Only the treated series, long history | Interrupted time series, limited claims |
| Only the treated series, daily data | RD in time, short-run claims |
| One treated unit, short history, few donors | `not-identified`: a documented case study is the honest product |
