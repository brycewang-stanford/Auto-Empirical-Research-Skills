# Installation & Quick Start

There are several ways to use the skills in this collection, from "let your agent do
it" to "zero install". Pick the one that matches how you work. **If you are not sure,
use method 0.**

> **Requirements for the plugin path:** [Claude Code](https://code.claude.com/docs)
> **v2.1.74 or later**. Run `claude --version` to check and `claude update` to upgrade.

> **Cloning the repo?** `skills/69-Paper-WorkFlow/` is a **git submodule**. Clone with
> `git clone --recurse-submodules`, or run `git submodule update --init` inside an
> existing clone — otherwise that folder is empty and `make validate` fails.

---

## 0. Easiest — hand your agent the local folder path and let it install

No commands to remember, no per-tool skills directories to look up. Give the path of
your local copy to the agent you already use (Claude Code / Codex / WorkBuddy …) and
let it read this `INSTALL.md` and install itself.

**Step 1 — get the folder and copy its path**

```bash
git clone --recurse-submodules https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills.git
```

(GitHub's *Download ZIP* works too, but it leaves the `skills/69-Paper-WorkFlow/`
submodule empty.) Then copy the folder's full path:

| OS | How to copy a path |
|:--|:--|
| macOS | Select the folder in Finder → `Option + Command + C` (or hold `Option` in the right-click menu → "Copy … as Pathname") |
| Windows | `Shift` + right-click the folder → "Copy as path" |
| Any | Drag the folder into the agent's input box / terminal — the path is filled in |

**Step 2 — send the agent this message** (swap in your own path and tool):

```text
帮我安装这个本地 skills 包：/Users/<you>/Downloads/Auto-Empirical-Research-Skills
我用的是 Codex（或 Claude Code / WorkBuddy），装到全局，所有项目都能用。
请先读这个文件夹里的 INSTALL.md，按我这个软件的方式装好；
装完告诉我装到了哪个目录、怎么确认已经生效。
```

(English: "Install the local skills package at <path> for Codex / Claude Code, globally.
Read its INSTALL.md first, then tell me where it went and how to check it works.")

**Step 3 — verify in a new session**

```text
用 auto-empirical-research-skills 帮我找一个做交错 DID 事件研究的 skill
```

If the agent names the skill it picked and the `SKILL.md` it read, the install worked.

> **Install notes for the agent** (follow these when a user hands you this folder):
> - Default to the **whole-repo router** (method 2 / 2C): install the folder as **one**
>   skill named `auto-empirical-research-skills`; the root `SKILL.md` routes on demand
>   to the 1,152 child skills.
> - **Do not** flat-copy every folder under `skills/` into the skills directory — that
>   loads ~68k tokens of descriptions at once and makes matching worse. Only copy
>   individual skills (method 3) when the user names specific ones.
> - Skip `.git`, `.pytest_cache`, `.DS_Store`, `__pycache__`, `*.pyc`. Afterwards, list the
>   target directory and confirm `SKILL.md` sits at its top level.
> - Target directory: Claude Code → `~/.claude/skills/`; Codex → `~/.agents/skills/`
>   (older Codex: `~/.codex/skills/`); WorkBuddy / CodeBuddy and other IDEs → that tool's
>   own skills directory or "import skill" flow — ask the user if unsure.

---

## 1. One-command install — first-party plugins (Claude Code)

This repository ships a **Claude Code plugin marketplace** for its first-party,
install-ready skill stacks. Add the marketplace once, then install any plugin from it.

**From your shell:**

```bash
# Add this repo as a marketplace (one time)
claude plugin marketplace add brycewang-stanford/Auto-Empirical-Research-Skills

# Install whichever stacks you want
claude plugin install statspai@auto-empirical-research-skills                   # StatsPAI engine: checks data before, audits after
claude plugin install aer-skills@auto-empirical-research-skills                 # AER manuscript lifecycle (9 skills)
claude plugin install empirical-analysis-python@auto-empirical-research-skills  # explicit Python pipeline
claude plugin install empirical-analysis-stata@auto-empirical-research-skills   # explicit Stata pipeline
claude plugin install empirical-analysis-r@auto-empirical-research-skills       # tidyverse + Quarto pipeline
```

**Or from inside Claude Code (slash commands):**

```text
/plugin marketplace add brycewang-stanford/Auto-Empirical-Research-Skills
/plugin install aer-skills@auto-empirical-research-skills
```

Then run `/reload-plugins` (or restart) and the skills are live. Verify with:

```bash
claude plugin details aer-skills    # shows the skills + token cost of any installed plugin
```

### Plugins available from this marketplace

| Plugin | Skills | What it does |
|--------|--------|--------------|
| `statspai` | 1 | **StatsPAI**, the causal-inference and econometrics engine behind this library (DiD, IV, RD, synthetic control, fixed effects, DML, matching). A guard checks each estimator call against your data before the fit and audits the result after it; the plugin also bundles the `statspai-analysis` skill and the StatsPAI MCP server. Run `pip install -U statspai` in your project's Python environment first; the MCP server also needs [uv](https://docs.astral.sh/uv/). |
| `aer-skills` | 9 | Full top-5 economics manuscript lifecycle for **AER / AER: Insights / AEJ** — topic selection, modern causal identification (DiD / IV / RDD / SCM / Bartik), referee-anticipating robustness, Keith-Head-style introductions, AER booktabs tables, AEA Data & Code Availability deposits (openICPSR-ready), submission preflight, and R&R rebuttal letters. Ships Stata / R / Python templates. |
| `empirical-analysis-python` | 1 | Explicit 8-step empirical-analysis pipeline in the traditional **Python** econometrics stack (pandas + statsmodels + linearmodels + pyfixest + rdrobust + econml + causalml). Cleaning → variables → Table 1 → diagnostics → estimation (OLS/IV/DID/RDD/PSM/SCM/DML/Causal Forest) → robustness → mechanism/heterogeneity/mediation → publication-ready tables & figures. Includes epidemiology & ML-causal modes. |
| `empirical-analysis-stata` | 1 | The same 8-step pipeline in the traditional **Stata** ecosystem (reghdfe + ivreg2 + csdid + did_imputation + sdid + rdrobust + synth + psmatch2 + teffects + esttab). From `use`/`import` to `.tex`/`.rtf` tables and `.pdf` figures, with the full modern DID toolkit. The first choice for referee-level Stata replication packs. |
| `empirical-analysis-r` | 1 | The same 8-step pipeline in the modern **tidyverse + fixest** R stack (dplyr + haven + fixest + did + synthdid + rdrobust + MatchIt + grf + DoubleML + modelsummary). All eight steps fit in one `.qmd`; `quarto render` produces a unified PDF/HTML/Word reproducibility report. |

> The `empirical-analysis-*` plugins are projected from the browse-canonical sources under
> `skills/00.1` / `skills/00.2` / `skills/00.3` by [`plugins/build_plugins.py`](plugins/build_plugins.py)
> — edit the source skill and re-run the generator to update them.
>
> The `statspai` plugin is fetched from
> [statspai-plugin](https://github.com/brycewang-stanford/statspai-plugin), which follows each
> StatsPAI release, so nothing is copied here. To use the skill without the plugin (Codex and
> other agents too), run `pip install -U statspai && statspai skill install`, or copy `skills/00`
> as in method 3 below.

---

## 2. Whole-repo import — Codex, CodeBuddy, and IDE skill folders

Some IDEs ask you to pick a folder and validate it as one skill. This repo now
supports that path with the root [`SKILL.md`](SKILL.md): importing the repository
root registers **one lightweight AERS catalog router**, not 1,152 separate child
skills. The router chooses the right vendored skill and then reads only that
child skill's `SKILL.md`.

For Codex, see **2C** below for the full steps.

If your IDE has a GitHub import flow, select the repository root and name the
skill `auto-empirical-research-skills`. If it asks for a path, use `.`.

Use this mode when you want a browse-and-route entry point. If you want the IDE
to register one specific skill directly, use method 3 and copy the exact folder
that contains that skill's `SKILL.md`.

### 2C. Codex (OpenAI Codex CLI / Codex app / IDE extension)

Codex discovers skills in these directories ([docs](https://developers.openai.com/codex/skills)):

| Scope | Directory | Notes |
|:--|:--|:--|
| **Global** (every project) | `~/.agents/skills/` | Recommended |
| Global (older Codex) | `~/.codex/skills/` | Older releases only read this; use it if `~/.agents/skills/` has no effect |
| **Project** (this repo only) | `<project root>/.agents/skills/` | Can be committed and shared with a team |

**Whole repo as one router skill (recommended)** — run from the repository root (the
level that holds `SKILL.md`):

```bash
# macOS / Linux: global install
mkdir -p ~/.agents/skills/auto-empirical-research-skills
rsync -a --exclude .git --exclude .pytest_cache --exclude .DS_Store \
  --exclude __pycache__ --exclude '*.pyc' \
  ./ ~/.agents/skills/auto-empirical-research-skills/

# Project-only: swap the target for <project root>/.agents/skills/auto-empirical-research-skills/
```

```powershell
# Windows PowerShell: global install
$dst = "$HOME\.agents\skills\auto-empirical-research-skills"
New-Item -ItemType Directory -Force $dst | Out-Null
robocopy . $dst /E /XD .git .pytest_cache __pycache__ /XF .DS_Store *.pyc
```

**One skill only** — copy the folder that **directly contains** its `SKILL.md`:

```bash
mkdir -p ~/.agents/skills
cp -R skills/50-brycewang-aer-skills/skills/aer-workflow ~/.agents/skills/aer-workflow
```

**Verify:** Codex usually picks up new skills automatically; restart it if not. Type `$`
or `/skills` in Codex and look for `auto-empirical-research-skills`, or just ask:

```text
用 $auto-empirical-research-skills 帮我选一个做断点回归（RDD）的 skill
```

> [`agents/openai.yaml`](agents/openai.yaml) already sets the Codex display name
> ("AERS Catalog Router") and default prompt — no edits needed. To disable a skill without
> deleting it, use a `[[skills.config]]` entry in `~/.codex/config.toml`.

---

## 3. Use any skill in the catalog — copy into a runtime skills folder

Every entry in this catalog is a folder containing a `SKILL.md`. To use one, copy that
folder into your project's (or your global) skills directory — no marketplace needed.

```bash
# Project-scoped (only this repo/project sees it)
mkdir -p .claude/skills
cp -R skills/00.1-Full-empirical-analysis-skill_Python  .claude/skills/empirical-python

# Or global (every project sees it)
cp -R skills/00.1-Full-empirical-analysis-skill_Python  ~/.claude/skills/empirical-python

# Codex global skill folder (older Codex: ~/.codex/skills)
mkdir -p ~/.agents/skills
cp -R skills/00.1-Full-empirical-analysis-skill_Python  ~/.agents/skills/empirical-python
```

The folder you copy must contain a `SKILL.md` at its top level (some catalog skills nest
theirs under `skills/<name>/SKILL.md` — copy the folder that holds the `SKILL.md`). Start
a new Claude Code session and the skill auto-loads; Claude invokes it when your request
matches its `description`.

> **Copy a handful, not the whole catalog.** Every installed skill's `description` is
> loaded into context at the start of every session. All 1,152 would cost about 68k tokens
> up front, and runtimes truncate long skill listings — so Claude would match requests
> *less* reliably, not more. For breadth, use the plugins (method 1) or the one-skill root
> router (method 2), which reads a single child skill on demand. To find the right folder
> to copy: `python3 scripts/find-skill.py "your task"`.

> Tip: keep the `references/` subfolder when present — those are the progressive-disclosure
> deep-dives the skill loads on demand.

### Plugin-shaped skills via `--plugin-dir`

Some vendored skills are already packaged as plugins (they have a `.claude-plugin/plugin.json`
plus a `skills/` directory — e.g. `skills/50-brycewang-aer-skills`, `skills/32-dylantmoore-stata-skill`,
and the generated `plugins/empirical-analysis-*`). Load one for a single session without installing:

```bash
claude --plugin-dir ./plugins/empirical-analysis-python
```

---

## 4. Zero install — let the Stanford methodology team run it

If you'd rather skip assembly entirely, [**CoPaper.AI**](https://copaper.ai) runs the full
empirical pipeline end-to-end (data → causal models → robustness → publication-quality
tables) with the same methodology these skills encode.

## 5. Score your own agent — the `aers-score` CLI

Not installing skills at all, but bringing your own agent and wanting to know
how it does? The repo's numeric benchmark is a shared exam — deterministic
datasets with known truth, and graders that recompute every gold from the
committed CSV so fabricated numbers fail by construction.

```bash
git clone https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills
cd Auto-Empirical-Research-Skills
pip install -e .                      # zero dependencies, Python 3.9+

aers-score tasks                      # what is on the exam
aers-score describe rdd-recovery      # what one task grades, and its trap
aers-score init ./my-run              # scaffold candidates with the right fields
#   ... run your agent over each task's dataset, fill in the numbers ...
aers-score grade ./my-run             # score yourself
```

Publishing the result on the public board takes one more command
(`aers-score submit`). Full guide: [`aers_score/README.md`](aers_score/README.md);
rules and ranking: [`docs/SCOREBOARD_RULES.md`](docs/SCOREBOARD_RULES.md); the
board itself: [`docs/EXTERNAL_SCOREBOARD.md`](docs/EXTERNAL_SCOREBOARD.md).

---

## Which method should I use?

| You want to… | Use |
|--------------|-----|
| Not remember any commands — let your agent (Claude Code / Codex / WorkBuddy) install it | **Method 0** (hand it the local path) |
| Install a maintained, versioned skill stack and get updates | **Method 1** (marketplace) |
| Import the whole repo into Codex, CodeBuddy, or another IDE | **Method 2** (root router skill; Codex → **2C**) |
| Grab one specific skill from the catalog and tweak it | **Method 3** (copy into `.claude/skills/` or `.agents/skills/`) |
| Try a skill for one session without installing | **Method 3** (`--plugin-dir`) |
| Get the result without installing anything | **Method 4** (CoPaper.AI) |
| Benchmark your own agent against this repo's exam | **Method 5** (`aers-score`) |

---

## Troubleshooting

- **`/plugin` command not found** — your Claude Code is too old. Upgrade to v2.1+.
- **Skill doesn't fire** — skills are model-invoked from their `description`. Name the
  method explicitly ("run a Callaway–Sant'Anna event study") or check the skill is loaded
  with `claude plugin list` / `/reload-plugins`.
- **Marketplace add failed** — confirm the repo slug is exact:
  `brycewang-stanford/Auto-Empirical-Research-Skills`. You can also add from a local clone:
  `claude plugin marketplace add /path/to/Auto-Empirical-Research-Skills`.
- **`Invalid schema` when adding or updating the marketplace** — your Claude Code is
  too old to read a plugin that lives in another repository. Run `claude update`
  (2.1.74 works, 2.1.68 does not).
- **`skills/69-Paper-WorkFlow/` is empty / `make validate` fails on it** — the
  clone skipped submodules. Run `git submodule update --init` from the repo root,
  or `make setup` to bootstrap submodules and the scientific stack in one go.
- **`make validate` says `RIGOR.md is STALE` and regenerating does not help** —
  that gate executes a notebook and needs numpy/pandas/matplotlib/statsmodels.
  Run `make doctor` for a one-screen diagnosis, then `make setup`.
- **`aers-score` cannot find the exam** — it needs an AERS checkout. Set
  `export AERS_REPO=/path/to/Auto-Empirical-Research-Skills`, pass `--repo PATH`,
  or run from inside the checkout. `aers-score where` shows what it resolved.
- **Codex doesn't list the skill** — restart Codex first; then check that
  `~/.agents/skills/auto-empirical-research-skills/SKILL.md` exists (an extra nested
  folder level is the most common mistake); on older Codex, install to `~/.codex/skills/`.
- **Whole-repo import failed in Codex / CodeBuddy** — import the repository root
  as `auto-empirical-research-skills` so the root `SKILL.md` is the selected
  skill folder. Do not point a single-skill importer at `skills/` itself.
- **Expected every child skill to appear separately** — most runtimes do not
  recursively register nested skills from a repository root. Copy the specific
  child folder that directly contains the `SKILL.md`, or use the Claude Code
  marketplace plugins in method 1.

For the full plugin/skill model, see the
[Claude Code plugin docs](https://code.claude.com/docs/en/plugins).
