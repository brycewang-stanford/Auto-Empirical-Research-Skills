# Dating a policy and defining who was treated

A wrong date or pilot list ruins the design silently. Work from the official document, not from another paper's table, and **not from memory**.
If you cannot open the source, write `unverified` in the row and keep the fact `null`.

## 1. Build the record

One row per document and place:

| Field | Note |
|---|---|
| Title, issuing body, document number | Exact, in the original language |
| Source link and access date | Government site or gazette before news, news before papers |
| Announced / effective / implemented | Three different dates; often in different years |
| Batch and units named | Copy the list; note units added, withdrawn or renamed |
| Selection rule | Applied and approved? Nominated? By score? Quote the clause |
| What changed | The clause that binds: money, tax, quota, inspection |
| Expiry or evaluation | Treatment may switch off |

## 2. Choose the treatment date, and say why

- Default to the **effective** date for behaviour, and treat the gap back to the **announcement** as possible anticipation.
- Annual data: a policy from October hardly treats that year. Fix a rule (for example, treated from the first full year) and show the alternative.
- Application-based programmes: applicants knew before approval. The first public call is the earliest date they could react.
- National law with local rollout: use local implementation rules, and keep the national date as a robustness check.

## 3. Define the groups

- **Treated:** named in the batch. Decide whether a pilot at county or district level treats the whole city; if only part is treated, a city dummy is a dose.
- **Comparison:** not named in *any* batch, or not yet named. Later batches are valid comparisons only until they are treated or can anticipate it.
- **Exclude or flag:** units under an equivalent local policy; units whose borders or codes changed; units that applied and were rejected (often the *best* comparison, so look for that list).
- Give each unit its pre-policy location. Firms move into zones because of the policy.

## 4. Search for overlapping policies

For the treated places, search one or two years either side of the date, same sector and same outcome. Record each in the table. For each: did it also cover the comparison group?
An overlap in the same units at the same time sets `concurrent_policy = true`. Chinese pilots in particular often reuse the same leading cities, so check the overlap between lists instead of assuming it away.

## 5. Read the selection rule for a better design

- Scores or a size threshold in the document: a cutoff design may beat DiD.
- Quotas per province: compare within province.
- "Leading" or "with a good foundation": selected on level or trend. Ask which.
- Rejected applicants published: compare winners with near-winners.
