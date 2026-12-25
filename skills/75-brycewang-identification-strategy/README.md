# identification-strategy

First-party AERS skill that chooses a causal identification strategy *before* estimation. Open
[`identification-strategy/SKILL.md`](identification-strategy/SKILL.md) for agent instructions.

估计之前先回答：能和谁比、凭什么比、这个设计识别的是谁的效应。没有设计成立时，明确回答「不可识别」。

- **Starts from assignment, not a method name.** Fifteen designs are screened against how treatment was assigned, what the data cover, and which threats are live.
- **Audits the data file with one command.** `audit.py` takes the design as the user describes it and looks for what contradicts it: diverging pre-trends, dips before treatment, another policy or a control that moves with treatment, spillover, attrition, sorting and jumps at a cutoff, a weak or wrongly clustered first stage, missing overlap, left-out confounders, donors with their own shock, an identifier that now names another unit, outcomes that were filled in or changed unit of measurement, records that arrive late, unequal assignment odds. It also tests columns nobody mentioned. The outcomes of treated observations are not used, so it cannot show the effect (one exception, for instruments: the outcome is read in groups where the instrument does not move treatment).
- **Says what repairs a finding, and what does not.** [`repairs.md`](identification-strategy/references/repairs.md) pairs each finding with a valid way out and the popular fix that fails.
- **Checks the variables, not only the design.** `check_variables.py` applies the back-door and instrument criteria to a graph you write down, names the open path or the bad control, gives the smallest sufficient control sets (or says none exists), and lists columns nobody decided on.
- **Returns a design card** that a router or another skill can act on, and validates it for completeness and consistency with the facts.

```bash
cd identification-strategy
python3 scripts/audit.py panel.csv                      # lists columns and what each design needs
python3 scripts/audit.py panel.csv --design did --outcome y --unit city --time year --treat pilot --controls gdp,pop
python3 scripts/screen_designs.py --questions
python3 scripts/profile_data.py panel.csv --unit firm --time year --treat pilot --assigned-at city
python3 scripts/screen_designs.py assets/example_facts.json
python3 scripts/screen_designs.py assets/example_facts.json --card assets/example_card.json
python3 scripts/check_variables.py assets/example_card.json
python3 -m unittest discover -s tests -p "test_*.py"
```

What has and has not been shown to work: [EVALUATION.md](EVALUATION.md).

Python 3.9+, standard library only. The screen rules designs out; it cannot show that an identifying
assumption is true. Numeric thresholds in it are rules of thumb and are labelled as such.
