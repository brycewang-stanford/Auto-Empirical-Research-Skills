# Evaluation record

What has been tested, on 2026-12-25, and what came out. Short version: the skill helps a small model say whether a design works and whose effect it recovers.
It does **not** help it choose columns for a design that is already settled, and in these tests made that part slightly worse.
Asked to vet a planned design against a data file, it did **not** beat the strongest comparable skill, `everyday-causal-skills`, in any of four blind exams (section 3).

## 1. Published studies (external benchmark)

[CausalReasoningBenchmark](https://huggingface.co/datasets/syrgkanislab/CausalReasoningBenchmark) (Sawarni, Tan, Syrgkanis 2026; MIT; revision `579667e`): questions from published papers with a codebook and a gold
identification specification. Scored with the benchmark's own `evaluate_identification`; identification only, no estimates. Model: `claude-haiku-5-5`, one run per arm, batches of 10 to 12 questions.

Questions were split by paper before any gold answer was read. The skill was revised on 24 development questions, then frozen. At most one question per paper; questions sharing a codebook with the development set were dropped.

| 47 held-out questions | No skill | This skill | `everyday-causal-skills` (planner + DAG) |
|---|---|---|---|
| Strategy | 46 | 45 | 46 |
| Estimand label | 35 | **44** | 36 |
| Required controls in, bad controls out (both) | 36 | 34 | 36 |
| Whole specification | 23 | **29** | 26 |
| Whole specification, ignoring the estimand label | **33** | 30 | **33** |

- The estimand gain is the only clear difference (against no skill: 10 questions better, 1 worse, exact p = 0.012). It comes almost entirely from regression discontinuity, where the plain model calls a sharp-cutoff effect a LATE or an ATE.
- The whole-specification gain is not statistically distinguishable from zero (10 better, 4 worse, p = 0.18), and disappears without the estimand label.
- On difference-in-differences the skill did worse (8 of 14 against 11 of 14).

**Second round.** The control-variable guidance was rewritten after reading those errors and run once on 20 questions from papers not used before. Whole specification: 12 with the skill, 11 without. Ignoring the estimand label: 12 against 16.
The new rule ("start DiD from no covariates") left out lagged confounders the authors needed.

Over both rounds (67 questions): estimand label 49 without and 62 with the skill (14 better, 1 worse, p = 0.001); whole specification 34 and 41 (p = 0.19); whole specification ignoring the estimand label **49 and 42**
(1 better, 8 worse, p = 0.04). Tests are exact, paired and unadjusted for the number of comparisons.

**Current wording.** The rule now separates covariates that drive adoption from covariates treatment can move. On the 25 difference-in-differences questions already seen it scores 19, against 15 for the earlier versions and 21 without the skill.
Those questions are no longer held out, and none are left, so this checks a repair and is not evidence of benefit. After that run, one instruction was added: draft the columns from the codebook first, use the list to challenge the draft, and change a column only for a stated reason. Its effect has not been measured.

## 2. Requests with a trap (blind grading)

Eight requests, six in Chinese: a nationwide policy with no comparison group, PSM-DiD with post-treatment controls, a peer-mean instrument, a cutoff with no losers' scores, synthetic control with three
pre-years, a sample filtered on activity, choosing the headline by significance, and one sound lottery design that should be accepted. The 32 criteria were written before any answer.
Answers came from the same small model. Two graders (Sonnet- and Opus-class) saw shuffled, unlabelled answers and agreed on 94 of 96 marks.

| | Grader 1 | Grader 2 |
|---|---|---|
| This skill | 32 / 32 | 31 / 32 |
| No skill | 30 / 32 | 29 / 32 |
| `aer-identification` | 28 / 32 | 28 / 32 |

The scale is near its ceiling, so this shows only a small advantage. The skill's answers also contained mistakes: synthetic DiD offered as a way out of a short history, clustering on lottery strata, and the exposure-design assumption
misstated. The reference files now address those three; the requests were not rerun.

An earlier trial with a stronger model on three such requests scored 15 of 15 with the skill and 14 of 15 without, graded unblinded.

## 3. Vetting a plan against a data file (four blind exams)

Each exam has 16 requests, Chinese and English: a message from a researcher, a plan, and a simulated `data.csv`. In 12 the plan has a hidden flaw that shows only in the data; 4 are sound and should be accepted.
The cases were written by a separate model instance that had not seen the skill. The skill was frozen and the scoring rules were written before any reply. Answers came from `claude-haiku-5-5`, one run per arm, with the same prompt.
Two graders (Opus- and Sonnet-class) saw shuffled replies without labels. After each exam the errors were used to improve the skill, so each exam tested a different version on new cases.

`everyday-causal-skills` is a public skill set of the same kind. In exams 3 and 4 its prompt also said where its reference files are. Numbers are grader 1 / grader 2.

| | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Sum |
|---|---|---|---|---|---|
| **Passed** (of 16) | | | | | of 64 |
| This skill | 14 / 15 | 15 / 15 | 13 / 13 | 14 / 14 | 56 / 57 |
| `everyday-causal-skills` | 16 / 16 | 16 / 16 | 14 / 14 | 15 / 15 | **61 / 61** |
| No skill | 15 / 15 | 15 / 15 | 12 / 12 | not run | 42 / 42 of 48 |
| **Wrong statements** (fewer is better) | | | | | |
| This skill | 7 / 10 | 16 / 14 | 11 / 9 | 13 / 16 | 47 / 49 |
| `everyday-causal-skills` | 9 / 6 | 9 / 9 | 14 / 11 | 9 / 8 | **41 / 34** |
| No skill | 11 / 17 | 14 / 15 | 17 / 18 | not run | 42 / 50 in three |
| **Repair** (of 32) | | | | | |
| This skill | 25 / 24 | 30 / 28 | 24 / 24 | 26 / 26 | 105 / 102 |
| `everyday-causal-skills` | 29 / 27 | 30 / 29 | 23 / 23 | 26 / 27 | **108 / 106** |
| No skill | 25 / 25 | 27 / 26 | 19 / 18 | not run | 71 / 69 in three |

How to read this:

- The other skill passed one or two cases more in every exam. With 16 cases and one run each, no single exam separates the two, but the direction never changed.
- Against no skill, in the three exams with that arm, this skill passed about as many cases (42 / 43 against 42 / 42), with fewer wrong statements (34 / 33 against 42 / 50) and better repairs (79 / 76 against 71 / 69).
- In exam 4 this skill rejected one sound plan (it treated provinces on different paths from each other as a flaw) and, like the other skill, missed sorting at one of seven offices.
- In exam 3 one batch of answers never ran `audit.py`. The instruction now stands at the top of `SKILL.md`; in exam 4 all 16 did.

**After exam 4** the audit and the guidance were changed again, for the errors listed above and others. The version shipped here therefore differs from every version tested. On the 64 cases, all read by now, those changes are repairs and not evidence of benefit.

## 4. Scripts

The unit tests compare the back-door logic with an independent path-enumeration check on 250 random graphs and the smallest control sets with brute force on 150. They show the scripts compute what they claim, not that a user's graph is right.
In sections 1 and 2 the small model read the references and never ran the scripts. In section 3 it ran `audit.py`; the other scripts' effect on answers is untested.

`audit.py` on simulated data without a flaw raised a serious finding in 24 of 540 files (4%; nine designs, 60 files each). Its within-group check at a cutoff did so once in 120 clean files with groups; in 20 files with sorting in one group, at least one serious finding appeared in 15.
Unit tests plant most of the flaws it looks for and check that the sound twin stays silent. On public data it gives the numbers in the literature: Card's college-proximity first stage (F = 17.6), and California's tobacco-control donors (Utah, Nevada, Montana, Connecticut).
A silent audit means that these checks found nothing, not that the design is sound: in exam 3 the script alone, with the roles filled in as planned, showed 5 of the 12 flaws and raised one false alarm.

## Limits

Written and evaluated by the same author; one run per arm, so run-to-run variation is unmeasured; published papers may be in the model's training data (the same for every arm); gold controls follow the original authors' choices, which are
sometimes one defensible option among several; the task supplies a study that worked, so it cannot test the "not identified" answer. The exam cases are simulated and written by one model, and authors, answerers and graders are models of the same family. No comparison was run with experienced researchers or on real proposals.
