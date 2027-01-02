# Auto-Empirical Research Skills (AERS)

**Agent skills for empirical social-science research**

> **Computational engine.** The causal-inference and econometric workflows in AERS run primarily on [StatsPAI](https://github.com/brycewang-stanford/StatsPAI), an open-source Python library (MIT; `pip install statspai`) developed and maintained by the same team at Stanford REAP, so the two evolve together.
>
> - **Coverage of common Stata / R commands.** A single `import statspai as sp` provides Python implementations of the common uses of `reghdfe`, `csdid`, `rdrobust`, `synth`, `fixest` and `did`, spanning DID, RD, IV, SCM, DML and matching.
> - **Checked against Stata and R.** In StatsPAI 2.0, 1,212 of the 1,355 estimators have been compared with a run of R or Stata, every difference above one part in a million is explained, and each of the other 143 has a recorded reason. See [the evidence](https://brycewang-stanford.github.io/StatsPAI/claims-and-evidence/).
> - **Agent-oriented interface.** Estimates are returned as structured result objects, and a built-in MCP server lets agents such as Claude and Codex call, diagnose, audit and tabulate them directly.
> - **No Stata or R installation required.** The pipeline runs end to end in Python without a commercial license.
>
> Once installed, this runs as it is (staggered DID on real data, 50 U.S. states, 2000–2010):
>
> ```python
> import statspai as sp
>
> df = sp.datasets.castle_doctrine(event_time=True)
> cs = sp.callaway_santanna(df, y="l_homicide", g="gvar", t="year", i="sid",
>                           control_group="nevertreated", base_period="varying")
> att = sp.aggte(cs, type="simple")
> print(f"ATT {att.estimate:.4f}  SE {att.se:.4f}")     # ATT 0.1104  SE 0.0387, the same as R's did package
> ```
>
> In Claude Code, the plugin checks each estimate against your data before the fit and audits it afterwards (Claude Code 2.1.74 or later, after `pip install -U statspai`):
>
> ```bash
> claude plugin marketplace add brycewang-stanford/Auto-Empirical-Research-Skills
> claude plugin install statspai@auto-empirical-research-skills
> ```
>
> IV, RD, fixed effects, synthetic control, regression tables and moving from Stata each have a page with runnable code: [task pages](https://brycewang-stanford.github.io/StatsPAI/tasks/).

<div align="center">

**Language:** English · [简体中文 (default)](README.md) · [繁體中文](README-zh-TW.md) · [日本語](README-ja.md) · [한국어](README-ko.md)

<br/>

  <table>
    <tr>
      <td align="center">
        <a href="https://github.com/brycewang-stanford/StatsPAI"><picture><source media="(prefers-color-scheme: dark)" srcset="images/statspai-logo-dark.png" /><img src="images/statspai-logo.png" alt="StatsPAI" width="360" /></picture></a>
      </td>
      <td width="72"></td>
      <td align="center">
        <img src="images/stanford-reap-logo.png" alt="Stanford REAP - Center on China's Economy & Institutions" width="440" />
      </td>
    </tr>
  </table>

  <br/>

  <strong>Stanford REAP × StatsPAI</strong><br/>
  <sub>Developed and maintained by the empirical-methods team at Stanford REAP</sub>

  <br/>
  <br/>

  <img src="images/aers-readme-cover-en.png" alt="Auto-Empirical Research Skills cover" width="100%" />

  <br/>
</div>

> **Getting started.** The [Skill Search](docs/search.html) page filters all 1,152 skills by method, research stage, language and license; `make quickstart` prints the same overview in a terminal. The default repository README is the Chinese-language [`README.md`](README.md)（中文用户请从该文件开始）.

> **Companion book.** An agent that works fast is not always right. The free online book [*Causal Inference with AI Agents*](https://brycewang-stanford.github.io/statspai-book/) shows how to [brief an agent and check what it ran](https://brycewang-stanford.github.io/statspai-book/chapters/33-directing-agents.html), and [tests three models on 40 tasks with known answers](https://brycewang-stanford.github.io/statspai-book/chapters/34-crews-evaluation.html#sec-crew-agents). In English and Chinese, with code in Python, Stata and R.

---

[![Awesome](https://awesome.re/badge.svg)](https://awesome.re)
[![GitHub stars](https://img.shields.io/github/stars/brycewang-stanford/Auto-Empirical-Research-Skills?style=social)](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills)
[![License: CC BY-SA 4.0](https://img.shields.io/badge/License-CC%20BY--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-sa/4.0/)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
[![Validate catalog](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/actions/workflows/validate-catalog.yml/badge.svg)](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/actions/workflows/validate-catalog.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/brycewang-stanford/Auto-Empirical-Research-Skills/badge)](https://scorecard.dev/viewer/?uri=github.com/brycewang-stanford/Auto-Empirical-Research-Skills)
[![Security audit: baseline 52/52 CLEAN](https://img.shields.io/badge/security%20audit-baseline%2052%2F52%20CLEAN-brightgreen)](SECURITY-SCAN-REPORT.md)
[![Rigor coverage](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fbrycewang-stanford%2FAuto-Empirical-Research-Skills%2Fmain%2Fdocs%2Fbadges%2Frigor-coverage.json)](docs/RIGOR_COVERAGE.md)
[![Powered by StatsPAI](https://img.shields.io/badge/powered%20by-StatsPAI-orange)](https://github.com/brycewang-stanford/StatsPAI)

---

## Using the repository as a single router skill

This repository can be imported from its root as one skill in Codex, CodeBuddy, Claude Code, or similar IDEs. The root [`SKILL.md`](SKILL.md) registers `auto-empirical-research-skills`; it routes each empirical-research task to the right vendored child skill instead of loading all 79 collections and 1,152 skills into context at once.

- **Whole-repo import**: select the repository root and let [`agents/openai.yaml`](agents/openai.yaml) plus the root [`SKILL.md`](SKILL.md) register one catalog router. The agent should inspect [`catalog/skills.json`](catalog/skills.json) or [`docs/SKILL_CATALOG.md`](docs/SKILL_CATALOG.md), then read only the selected child skill.
- **Single-skill import**: if an IDE expects one folder per skill, copy the child folder that directly contains the target `SKILL.md`, such as `skills/50-brycewang-aer-skills/skills/aer-workflow/`. Do not expect a recursive import of the repo root to register 1,152 separate skills unless the IDE explicitly supports that.
- **Easiest install**: copy the local path of your clone to your agent (Claude Code / Codex / WorkBuddy) and ask it to install the skills by following [`INSTALL.md`](INSTALL.md) method 0. Codex reads user skills from `~/.agents/skills/` (older versions: `~/.codex/skills/`) — see [`INSTALL.md`](INSTALL.md) section 2C.
- **Install details**: see [`docs/INSTALL.md`](docs/INSTALL.md). Simplified Chinese is now the default README at [`README.md`](README.md); this English version lives at [`README-en.md`](README-en.md).

---

## All 79 skill collections at a glance

> The library comprises **79 collections and 1,152 skills**, numbered `00`–`75`. Every collection is vendored into this repository (not merely linked) and tracked in [`catalog/skills.json`](catalog/skills.json); click a collection name to open its folder. **† marks first-party collections** built by the Stanford REAP × StatsPAI team; all others are curated, security-audited community work.
>
> **Theme key.** *Pipeline*: full-pipeline flagships and orchestrators · *Causal*: causal inference and econometrics · *Literature*: literature and research design · *Writing*: writing, editing and de-AIGC · *Replication*: citation, replication and peer review · *Tooling*: data, tooling and infrastructure.
>
> **Attribution.** The **Source** column links straight back to the original repository (`owner/repo`). Community collections here are **snapshots of upstream work**: please star them, file issues there, and read their LICENSE. Full licence and source-confidence audit: [`docs/LICENSE_AUDIT.md`](docs/LICENSE_AUDIT.md); machine-readable in [`catalog/provenance.json`](catalog/provenance.json).

| # | Collection | What it does | Theme | Skills | Source |
|:--|:--|:--|:--|--:|:--|
| **00** † | **[StatsPAI](skills/00-Full-empirical-analysis-skill_StatsPAI/)** | Agent-native Python **DSL** — one `sp.causal(...)` runs DID/RD/IV/SCM/DML | Pipeline | 1 | [brycewang-stanford/StatsPAI](https://github.com/brycewang-stanford/StatsPAI) |
| **00.1** † | **[Full Empirical · Python](skills/00.1-Full-empirical-analysis-skill_Python/)** | Explicit stack: `pandas` · `statsmodels` · `linearmodels` · `pyfixest` | Pipeline | 1 | [this repo](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| **00.2** † | **[Full Empirical · Stata](skills/00.2-Full-empirical-analysis-skill_Stata/)** | `reghdfe` · `ivreg2` · `csdid` · `sdid` · `rdrobust` replication pack | Pipeline | 1 | [this repo](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| **00.3** † | **[Full Empirical · R](skills/00.3-Full-empirical-analysis-skill_R/)** | tidyverse · `fixest` · `did` · `HonestDiD`, rendered via Quarto | Pipeline | 1 | [this repo](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| **01** | [academic-paper-skills](skills/01-lishix520-academic-paper-skills/) | Outline → manuscript writing + 7-dim reviewer sim | Writing | 2 | [lishix520/academic-paper-skills](https://github.com/lishix520/academic-paper-skills) |
| **02** | [research-skills](skills/02-luwill-research-skills/) | Medical-imaging reviews, proposals, paper-to-slides | Literature | 3 | [luwill/research-skills](https://github.com/luwill/research-skills) |
| **03** | [scientific-skills](skills/03-K-Dense-AI-claude-scientific-skills/) | Hypothesis generation + 28 scientific databases | Literature | 4 | [K-Dense-AI/claude-scientific-skills](https://github.com/K-Dense-AI/claude-scientific-skills) |
| **04** | [scientific-writer](skills/04-K-Dense-AI-claude-scientific-writer/) | Citation management + scientific writing | Writing | 8 | [K-Dense-AI/claude-scientific-writer](https://github.com/K-Dense-AI/claude-scientific-writer) |
| **05** | [research-superpower](skills/05-kthorn-research-superpower/) | Systematic search, screening & citation traversal | Literature | 10 | [kthorn/research-superpower](https://github.com/kthorn/research-superpower) |
| **06** | [stats-paper-writing](skills/06-fuhaoda-stats-paper-writing/) | End-to-end LaTeX statistical-paper writing | Writing | 1 | [fuhaoda/stats-paper-writing-agent-skills](https://github.com/fuhaoda/stats-paper-writing-agent-skills) |
| **07** | [AI-Research-SKILLs](skills/07-Orchestra-Research-AI-Research-SKILLs/) | Publication ML figures, LaTeX, citation verify | Tooling | 3 | [Orchestra-Research/AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-Research-SKILLs) |
| **08** | [latex-document-skill](skills/08-ndpvt-web-latex-document-skill/) | Create / compile any LaTeX doc to PDF | Tooling | 1 | [ndpvt-web/latex-document-skill](https://github.com/ndpvt-web/latex-document-skill) |
| **09** | [awesome-econ-ai](skills/09-meleantonio-awesome-econ-ai-stuff/) | Python panel-data analysis (`linearmodels`) | Causal | 17 | [meleantonio/awesome-econ-ai-stuff](https://github.com/meleantonio/awesome-econ-ai-stuff) |
| **10** | [causal-inference-mixtape](skills/10-Jill0099-causal-inference-mixtape/) | DID / IV / RDD / SCM templates (Cunningham) | Causal | 1 | [Jill0099/causal-inference-mixtape](https://github.com/Jill0099/causal-inference-mixtape) |
| **11** | [compound-science](skills/11-James-Traina-compound-science/) | Bayesian estimation for quantitative social science | Causal | 20 | [James-Traina/compound-science](https://github.com/James-Traina/compound-science) |
| **12** | [claude-code-my-workflow](skills/12-pedrohcgs-claude-code-my-workflow/) | Commit → PR → merge research workflow (Emory) | Tooling | 22 | [pedrohcgs/claude-code-my-workflow](https://github.com/pedrohcgs/claude-code-my-workflow) |
| **13** | [MixtapeTools](skills/13-scunning1975-MixtapeTools/) | Cunningham's causal-inference toolkit & decks | Causal | 5 | [scunning1975/MixtapeTools](https://github.com/scunning1975/MixtapeTools) |
| **14** | [research-starter](skills/14-luischanci-claude-code-research-starter/) | IV / DiD / RDD in R with proper diagnostics | Causal | 16 | [luischanci/claude-code-research-starter](https://github.com/luischanci/claude-code-research-starter) |
| **15** | [social-science-research](skills/15-Felpix-Studios-social-science-research/) | End-to-end data analysis in R or Python | Causal | 12 | [Felpix-Studios/social-science-research](https://github.com/Felpix-Studios/social-science-research) |
| **16** | [clo-author](skills/16-hsantanna88-clo-author/) | Multi-agent data analysis (R / Stata / Python) | Causal | 10 | [hsantanna88/clo-author](https://github.com/hsantanna88/clo-author) |
| **17** | [DAAF](skills/17-DAAF-Contribution-Community-daaf/) | Security-conscious agent framework (32 deny rules) | Tooling | 35 | [DAAF-Contribution-Community/daaf](https://github.com/DAAF-Contribution-Community/daaf) |
| **18** | [stata-accounting](skills/18-jusi-aalto-stata-accounting-research/) | Tested Stata patterns from 126 *JAR* papers | Causal | 1 | [jusi-aalto/stata-accounting-research](https://github.com/jusi-aalto/stata-accounting-research) |
| **19** | [vera-economic-intelligence](skills/19-CuellarC05-vera-economic-intelligence/) | Economic-intelligence & policy-research workflows | Causal | 5 | [CuellarC05/vera-economic-intelligence](https://github.com/CuellarC05/vera-economic-intelligence) |
| **20** | [python-econ-skill](skills/20-wenddymacro-python-econ-skill/) | DSGE / HANK & quantitative economic computation | Causal | 1 | [wenddymacro/python-econ-skill](https://github.com/wenddymacro/python-econ-skill) |
| **21** | [AI-research-feedback](skills/21-claesbackman-AI-research-feedback/) | Structured feedback via AI peer review | Replication | 5 | [claesbackman/AI-research-feedback](https://github.com/claesbackman/AI-research-feedback) |
| **22** | [christopherkenny-skills](skills/22-christopherkenny-skills/) | APSA style checker for Quarto (`.qmd`) | Writing | 11 | [christopherkenny/skills](https://github.com/christopherkenny/skills) |
| **23** | [baygent](skills/23-Learning-Bayesian-Statistics-baygent-skills/) | PyMC / ArviZ Bayesian workflow with guardrails | Causal | 2 | [Learning-Bayesian-Statistics/baygent-skills](https://github.com/Learning-Bayesian-Statistics/baygent-skills) |
| **24** | [academic-research-skills](skills/24-Imbad0202-academic-research-skills/) | 5-reviewer multi-perspective paper review | Replication | 4 | [Imbad0202/academic-research-skills](https://github.com/Imbad0202/academic-research-skills) |
| **25** | [Diverga](skills/25-HosungYou-Diverga/) | Research-question refiner (anti mode-collapse) | Literature | 34 | [HosungYou/Diverga](https://github.com/HosungYou/Diverga) |
| **26** | [scholar](skills/26-Data-Wise-scholar/) | Statistical-algorithm design & documentation | Causal | 17 | [Data-Wise/claude-plugins](https://github.com/Data-Wise/claude-plugins) |
| **27** | [my_claude_skills](skills/27-dariia-m-my_claude_skills/) | Economics-abstract writing guide | Writing | 6 | [dariia-m/my_claude_skills](https://github.com/dariia-m/my_claude_skills) |
| **28** | [paper-replicate-agent](skills/28-maxwell2732-paper-replicate-agent-demo/) | Paper-replication agent demo | Replication | 11 | [maxwell2732/paper-replicate-agent-demo](https://github.com/maxwell2732/paper-replicate-agent-demo) |
| **29** | [project20XXy](skills/29-quarcs-lab-project20XXy/) | Reproducible manuscript + notebook project | Replication | 24 | [quarcs-lab/project20XXy](https://github.com/quarcs-lab/project20XXy) |
| **30** | [zirui-song-claude-skills](skills/30-zirui-song-claude-skills/) | Zirui Song's research-assistant Claude skills | Tooling | 6 | [zirui-song/claude-skills](https://github.com/zirui-song/claude-skills) |
| **31** | [claude-code-skills](skills/31-thalysandratos-claude-code-skills/) | Python panel-data analysis | Causal | 13 | [thalysandratos/claude-code-skills](https://github.com/thalysandratos/claude-code-skills) |
| **32** | [stata-skill](skills/32-dylantmoore-stata-skill/) | High-performance Stata C/C++ plugins | Tooling | 3 | [dylantmoore/stata-skill](https://github.com/dylantmoore/stata-skill) |
| **33** | [claude-scholar](skills/33-Galaxy-Dawn-claude-scholar/) | Full research lifecycle: ideation → review → experiments → response | Pipeline | 47 | [Galaxy-Dawn/claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar) |
| **34** | [research-companion](skills/34-andrehuang-research-companion/) | Brainstorm, evaluate & decide research directions | Literature | 1 | [andrehuang/research-companion](https://github.com/andrehuang/research-companion) |
| **35** | [academic-writing-skills](skills/35-bahayonghang-academic-writing-skills/) | Venue-aware industrial-AI literature research | Literature | 5 | [bahayonghang/academic-writing-skills](https://github.com/bahayonghang/academic-writing-skills) |
| **36** | [literature-review-skill](skills/36-taoyunudt-literature-review-skill/) | Full literature-review workflow (Chinese) | Literature | 1 | [taoyunudt/literature-review-skill](https://github.com/taoyunudt/literature-review-skill) |
| **37** | [IlanStrauss-ai-skills](skills/37-IlanStrauss-ai-skills/) | Ilan Strauss's AI workflows for economics research | Causal | 1 | [IlanStrauss/ai-skills](https://github.com/IlanStrauss/ai-skills) |
| **38** | [academic-proofreader](skills/38-peternka-academic-proofreader/) | Academic proofreading | Writing | 1 | [peternka/academic_proofreader](https://github.com/peternka/academic_proofreader) |
| **39** | [marginaleffects](skills/39-vincentarelbundock-marginaleffects/) | Predictions, slopes & comparisons (R / Python) | Causal | 1 | [vincentarelbundock/marginaleffects](https://github.com/vincentarelbundock/marginaleffects) |
| **40** | [pyfixest](skills/40-py-econometrics-pyfixest/) | Fast fixed-effects estimation in Python | Causal | 1 | [py-econometrics/pyfixest](https://github.com/py-econometrics/pyfixest) |
| **41** | [sewage-econometrics-check](skills/41-sticerd-eee-sewage-econometrics-check/) | 10-check replication-package audit | Replication | 22 | [sticerd-eee/sewage](https://github.com/sticerd-eee/sewage) |
| **42** | [ARIS](skills/42-wanshuiyin-ARIS/) | Autonomous "research-in-sleep" agent, end-to-end | Pipeline | 42 | [wanshuiyin/Auto-claude-code-research-in-sleep](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) |
| **43** | [research-plugins](skills/43-wentorai-research-plugins/) | 478 research plugins: dataviz, domains, infra | Tooling | 478 | [wentorai/research-plugins](https://github.com/wentorai/research-plugins) |
| **44** | [humanizer_academic](skills/44-matsuikentaro1-humanizer_academic/) | De-AI medical/academic manuscripts (34 patterns) | Writing | 1 | [matsuikentaro1/humanizer_academic](https://github.com/matsuikentaro1/humanizer_academic) |
| **45** | [deslop](skills/45-stephenturner-skill-deslop/) | Remove AI writing patterns (5-dim scoring) | Writing | 1 | [stephenturner/skill-deslop](https://github.com/stephenturner/skill-deslop) |
| **46** | [stop-slop](skills/46-hardikpandya-stop-slop/) | 3-layer AI-tell detection & rewrite | Writing | 1 | [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) |
| **47** | [avoid-ai-writing](skills/47-conorbronsdon-avoid-ai-writing/) | Audit → rewrite → re-audit AI-isms (paper trail) | Writing | 1 | [conorbronsdon/avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing) |
| **48** † | **[de-AIGC-skills](skills/48-de-AIGC-skills/)** | Bilingual (EN+ZH) revision of AI-tone writing in empirical papers, with a fidelity check on numbers and citations and a file-provenance check (invisible Unicode, C2PA, docx metadata) | Writing | 1 | [this repo](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| **49** | [humanize-chinese](skills/49-voidborne-d-humanize-chinese/) | Detect & humanize AI-generated Chinese text | Writing | 1 | [swaylq/humanize-chinese](https://github.com/swaylq/humanize-chinese) |
| **50** † | **[AER-skills](skills/50-brycewang-aer-skills/)** | Top-5 econ submission stack: identification → robustness → R&R | Pipeline | 9 | [brycewang-stanford/AER-skills](https://github.com/brycewang-stanford/AER-skills) |
| **51** | [CausalPy](skills/51-pymc-labs-CausalPy/) | Bayesian quasi-experiments (PyMC Labs) | Causal | 3 | [pymc-labs/CausalPy](https://github.com/pymc-labs/CausalPy) |
| **52** | [slr-prisma](skills/52-keemanxp-slr-prisma/) | Systematic literature review, PRISMA 2020 | Literature | 1 | [keemanxp/slr-prisma](https://github.com/keemanxp/slr-prisma) |
| **53** | [thematic-analysis](skills/53-keemanxp-thematic-analysis-skill/) | Braun & Clarke six-phase qualitative TA | Literature | 1 | [keemanxp/thematic-analysis-skill](https://github.com/keemanxp/thematic-analysis-skill) |
| **54** | [open-science-skills](skills/54-scdenney-open-science-skills/) | Citation parity, DOI & claim-support audit | Replication | 24 | [scdenney/open-science-skills](https://github.com/scdenney/open-science-skills) |
| **55** | [r-skills](skills/55-ab604-claude-code-r-skills/) | Bayesian inference in R with `brms` | Causal | 8 | [ab604/claude-code-r-skills](https://github.com/ab604/claude-code-r-skills) |
| **56** | [econ-writing-skill](skills/56-hanlulong-econ-writing-skill/) | Econ writing synthesizing 50+ top guides | Writing | 1 | [hanlulong/econ-writing-skill](https://github.com/hanlulong/econ-writing-skill) |
| **57** | [edgartools](skills/57-dgunning-edgartools/) | Query & analyze SEC filings | Tooling | 1 | [dgunning/edgartools](https://github.com/dgunning/edgartools) |
| **58** | [econstack](skills/58-charlescoverdale-econstack/) | Policy briefing notes (UK GES / AU Treasury) | Writing | 7 | [charlescoverdale/econstack](https://github.com/charlescoverdale/econstack) |
| **59** | [openalex-skill](skills/59-shiquda-openalex-skill/) | Query 240M+ scholarly works via OpenAlex | Literature | 1 | [shiquda/openalex-skill](https://github.com/shiquda/openalex-skill) |
| **60** | [superpapers](skills/60-regisely-superpapers/) | Comprehensive empirical-research support suite | Literature | 16 | [regisely/superpapers](https://github.com/regisely/superpapers) |
| **61** | [research-methods](skills/61-phdemotions-research-methods/) | Confirmatory testing matched to pre-registration | Causal | 9 | [phdemotions/research-methods](https://github.com/phdemotions/research-methods) |
| **62** | [citation-checker](skills/62-PHY041-claude-skill-citation-checker/) | Verify citations vs CrossRef / S2 / OpenAlex | Replication | 1 | [PHY041/claude-skill-citation-checker](https://github.com/PHY041/claude-skill-citation-checker) |
| **63** | [scientific-agent-skills](skills/63-tondevrel-scientific-agent-skills/) | DoWhy identify–estimate–refute framework | Causal | 2 | [tondevrel/scientific-agent-skills](https://github.com/tondevrel/scientific-agent-skills) |
| **64** | [mcp-stata](skills/64-tmonk-mcp-stata/) | 20 Stata causal-inference & replication skills | Causal | 20 | [tmonk/mcp-stata](https://github.com/tmonk/mcp-stata) |
| **65** | [game-theory-paper-writer](skills/65-game-theory-paper-writer/) | Generate & stress-test game-theory papers | Writing | 1 | [this repo PR #17](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/pull/17) |
| **66** | [empirical-research-skills](skills/66-zheng-siyao-empirical-research-skills/) | R performance optimization for large panels | Tooling | 7 | [SiyaoZheng/ai4ss-skills](https://github.com/SiyaoZheng/ai4ss-skills) |
| **67** | [econfin-workflow-toolkit](skills/67-econfin-workflow-toolkit/) | China corporate-finance empirical workflow, proposal → paper | Pipeline | 46 | [this repo PR #22](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/pull/22) |
| **68** | [research-productivity-skills](skills/68-research-productivity-skills/) | Paper search, SSRN, DOI lookup, downloads | Tooling | 5 | [this repo PR #21](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/pull/21) |
| **69** † | **[Paper-WorkFlow](skills/69-Paper-WorkFlow/)** | Meta-orchestrator chaining the whole social-science pipeline | Pipeline | 1 | [brycewang-stanford/Paper-WorkFlow](https://github.com/brycewang-stanford/Paper-WorkFlow) |
| **70** | [ssci-polish](skills/70-ssci-polish/) | SSCI/SCI English academic-paper language polishing — grammar, readability, academic tone | Writing | 1 | [this repo](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| **71** † | **[lit-review-agent-tools](skills/71-brycewang-lit-review-agent-tools/)** | Pick *and run* open-source lit-review tools — MinerU / PaperQA2 / ASReview / STORM + MCP servers | Literature | 1 | [brycewang-stanford/lit-review-agent-tools](https://github.com/brycewang-stanford/lit-review-agent-tools) |
| **72** † | **[Kaggle Research](skills/72-kaggle-research/)** | Safe, audited Kaggle discovery and bounded public-data downloads through the official CLI | Tooling | 1 | [this repo](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| **73** † | **[p-hacking-skills](skills/73-brycewang-p-hacking-skills/)** | Instrumented specification search on known-null data — forking-path maps, search-adjusted *honest* p-values, p-curve detection, pre-registration immunization (teaching & audit) | Replication | 11 | [brycewang-stanford/p-hacking-skills](https://github.com/brycewang-stanford/p-hacking-skills) |
| **74** † | **[spss-amos-sem](skills/74-brycewang-spss-amos-sem/)** | Questionnaire SEM in the SPSS + AMOS thesis workflow — cleaning, reliability, EFA, CFA (CR / AVE / HTMT), structural model, bootstrap mediation, multi-group, PROCESS; writes SPSS syntax, AMOS programs and Chinese three-line tables | Replication | 1 | [this repo](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| **75** † | **[identification-strategy](skills/75-brycewang-identification-strategy/)** | Choose the causal identification strategy before estimating: screens 15 research designs against how treatment was assigned, audits the data file for anything that contradicts the planned design and says what can repair it, returns a design card or says the effect is not identified | Causal | 1 | [this repo](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |

> **First-party collections.** [StatsPAI](skills/00-Full-empirical-analysis-skill_StatsPAI/) (the causal engine) · the explicit [Python](skills/00.1-Full-empirical-analysis-skill_Python/) / [Stata](skills/00.2-Full-empirical-analysis-skill_Stata/) / [R](skills/00.3-Full-empirical-analysis-skill_R/) full-pipeline ports · [AER-skills](skills/50-brycewang-aer-skills/) (top-5 submission stack) · [de-AIGC-skills](skills/48-de-AIGC-skills/) · [Paper-WorkFlow](skills/69-Paper-WorkFlow/) (meta-orchestrator). Together they form the core of AERS; a full comparison is given in [The flagship pipeline skills](#the-flagship-pipeline-skills). The same 79 collections are also [grouped by research purpose](#the-79-grouped-by-what-they-do).

**Scope.** AERS is a distribution of agent skills specialized for empirical research: 1,152 skills vendored and cataloged in this repository, accompanied by a numeric benchmark, an evaluation harness, a security audit and continuous integration, together with a curated map of more than 23,000 skills across 119 repositories in the wider ecosystem.

AERS is two things at once: (1) a small set of **first-party flagship skills** that run the full empirical pipeline — data cleaning → identification → estimation → robustness → tables/figures → submission-ready draft — and (2) a **curated, security-aware catalog** of the empirical-research skill ecosystem, organized by research-workflow stage. The distinguishing feature is not the number of skills but the fact that the flagship behavior is **verified against known answers** rather than asserted.

> [!NOTE]
> **Renamed.** This project was formerly *Awesome Agent Skills for Empirical Research*. GitHub redirects the old URL automatically; please update your remote:
> ```bash
> git remote set-url origin https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills.git
> ```

---

## Contents

- [**All 79 skill collections at a glance** (the full `00 → 75` index)](#all-79-skill-collections-at-a-glance)
  - [The 79, grouped by what they do](#the-79-grouped-by-what-they-do)
- [The repository in numbers](#the-repository-in-numbers)
- [Reproducing the checks](#reproducing-the-checks)
- [Institutional background](#institutional-background)
- [The flagship pipeline skills](#the-flagship-pipeline-skills)
- [Choosing a skill](#choosing-a-skill)
- [Quality assurance](#quality-assurance)
- [Browse the landscape](#browse-the-landscape)
  - [By research stage](#by-research-stage)
  - [Comprehensive skill suites](#comprehensive-skill-suites)
  - [De-AI academic writing](#de-ai-academic-writing)
  - [Tools catalog (tools/)](#tools-catalog-tools--automated-empirical--causal-inference-tools)
  - [Multi-agent systems · MCP servers · platforms · learning](#multi-agent-systems--mcp-servers--platforms--learning)
- [Security](#security)
- [Changelog](#changelog)
- [Contributing and citation](#contributing-and-citation)

---

## The 79, grouped by what they do

> Same **79 collections · 1,152 skills** as the [sequential index at the top ↑](#all-79-skill-collections-at-a-glance) — re-sorted here **by research purpose**. **† = first-party** (Stanford REAP × StatsPAI); everything else is curated, security-audited community work.

**Full-pipeline flagships and orchestrators**

| Collection | What it does | Skills |
|---|---|---:|
| **[`00` · StatsPAI](skills/00-Full-empirical-analysis-skill_StatsPAI/)** † | Agent-native Python **DSL** — one `sp.causal(...)` runs DID/RD/IV/SCM/DML | 1 |
| **[`00.1` · Python](skills/00.1-Full-empirical-analysis-skill_Python/)** † | Explicit stack: `pandas` · `statsmodels` · `linearmodels` · `pyfixest` | 1 |
| **[`00.2` · Stata](skills/00.2-Full-empirical-analysis-skill_Stata/)** † | `reghdfe` · `ivreg2` · `csdid` · `sdid` · `rdrobust` replication pack | 1 |
| **[`00.3` · R](skills/00.3-Full-empirical-analysis-skill_R/)** † | tidyverse · `fixest` · `did` · `HonestDiD`, rendered via Quarto | 1 |
| [`33` · claude-scholar](skills/33-Galaxy-Dawn-claude-scholar/) | Full research lifecycle: ideation → review → experiments → response | 47 |
| [`42` · ARIS](skills/42-wanshuiyin-ARIS/) | Autonomous "research-in-sleep" agent, end-to-end | 42 |
| **[`50` · AER-skills](skills/50-brycewang-aer-skills/)** † | Top-5 econ submission stack: identification → robustness → R&R | 9 |
| [`67` · econfin-workflow-toolkit](skills/67-econfin-workflow-toolkit/) | China corporate-finance empirical workflow, proposal → paper | 46 |
| **[`69` · Paper-WorkFlow](skills/69-Paper-WorkFlow/)** † | Meta-orchestrator chaining the whole social-science pipeline | 1 |

**Causal inference and econometrics**

| Collection | What it does | Skills |
|---|---|---:|
| [`09` · awesome-econ-ai](skills/09-meleantonio-awesome-econ-ai-stuff/) | Python panel-data analysis (`linearmodels`) | 17 |
| [`10` · causal-inference-mixtape](skills/10-Jill0099-causal-inference-mixtape/) | DID / IV / RDD / SCM templates (Cunningham) | 1 |
| [`11` · compound-science](skills/11-James-Traina-compound-science/) | Bayesian estimation for quantitative social science | 20 |
| [`13` · MixtapeTools](skills/13-scunning1975-MixtapeTools/) | Cunningham's causal-inference toolkit & decks | 5 |
| [`14` · research-starter](skills/14-luischanci-claude-code-research-starter/) | IV / DiD / RDD in R with proper diagnostics | 16 |
| [`15` · social-science-research](skills/15-Felpix-Studios-social-science-research/) | End-to-end data analysis in R or Python | 12 |
| [`16` · clo-author](skills/16-hsantanna88-clo-author/) | Multi-agent data analysis (R / Stata / Python) | 10 |
| [`18` · stata-accounting](skills/18-jusi-aalto-stata-accounting-research/) | Tested Stata patterns from 126 *JAR* papers | 1 |
| [`19` · vera-economic-intelligence](skills/19-CuellarC05-vera-economic-intelligence/) | Economic-intelligence & policy-research workflows | 5 |
| [`20` · python-econ-skill](skills/20-wenddymacro-python-econ-skill/) | DSGE / HANK & quantitative economic computation | 1 |
| [`23` · baygent](skills/23-Learning-Bayesian-Statistics-baygent-skills/) | PyMC / ArviZ Bayesian workflow with guardrails | 2 |
| [`26` · scholar](skills/26-Data-Wise-scholar/) | Statistical-algorithm design & documentation | 17 |
| [`31` · claude-code-skills](skills/31-thalysandratos-claude-code-skills/) | Python panel-data analysis | 13 |
| [`37` · IlanStrauss-ai-skills](skills/37-IlanStrauss-ai-skills/) | Ilan Strauss's AI workflows for economics research | 1 |
| [`39` · marginaleffects](skills/39-vincentarelbundock-marginaleffects/) | Predictions, slopes & comparisons (R / Python) | 1 |
| [`40` · pyfixest](skills/40-py-econometrics-pyfixest/) | Fast fixed-effects estimation in Python | 1 |
| [`51` · CausalPy](skills/51-pymc-labs-CausalPy/) | Bayesian quasi-experiments (PyMC Labs) | 3 |
| [`55` · r-skills](skills/55-ab604-claude-code-r-skills/) | Bayesian inference in R with `brms` | 8 |
| [`61` · research-methods](skills/61-phdemotions-research-methods/) | Confirmatory testing matched to pre-registration | 9 |
| [`63` · scientific-agent-skills](skills/63-tondevrel-scientific-agent-skills/) | DoWhy identify–estimate–refute framework | 2 |
| [`64` · mcp-stata](skills/64-tmonk-mcp-stata/) | 20 Stata causal-inference & replication skills | 20 |
| **[`74` · spss-amos-sem](skills/74-brycewang-spss-amos-sem/)** † | Questionnaire SEM with SPSS + AMOS: reliability, validity, CFA, mediation, PROCESS | 1 |
| **[`75` · identification-strategy](skills/75-brycewang-identification-strategy/)** † | Which design fits: assignment, counterfactual, assumptions, data audit and repairs, design card | 1 |

**Literature, reading and research design**

| Collection | What it does | Skills |
|---|---|---:|
| [`02` · research-skills](skills/02-luwill-research-skills/) | Medical-imaging reviews, proposals, paper-to-slides | 3 |
| [`03` · scientific-skills](skills/03-K-Dense-AI-claude-scientific-skills/) | Hypothesis generation + 28 scientific databases | 4 |
| [`05` · research-superpower](skills/05-kthorn-research-superpower/) | Systematic search, screening & citation traversal | 10 |
| [`25` · Diverga](skills/25-HosungYou-Diverga/) | Research-question refiner (anti mode-collapse) | 34 |
| [`34` · research-companion](skills/34-andrehuang-research-companion/) | Brainstorm, evaluate & decide research directions | 1 |
| [`35` · academic-writing-skills](skills/35-bahayonghang-academic-writing-skills/) | Venue-aware industrial-AI literature research | 5 |
| [`36` · literature-review-skill](skills/36-taoyunudt-literature-review-skill/) | Full literature-review workflow (Chinese) | 1 |
| [`52` · slr-prisma](skills/52-keemanxp-slr-prisma/) | Systematic literature review, PRISMA 2020 | 1 |
| [`53` · thematic-analysis](skills/53-keemanxp-thematic-analysis-skill/) | Braun & Clarke six-phase qualitative TA | 1 |
| [`59` · openalex-skill](skills/59-shiquda-openalex-skill/) | Query 240M+ scholarly works via OpenAlex | 1 |
| [`60` · superpapers](skills/60-regisely-superpapers/) | Comprehensive empirical-research support suite | 16 |
| **[`71` · lit-review-agent-tools](skills/71-brycewang-lit-review-agent-tools/)** † | Pick & run open-source lit-review tools (MinerU / PaperQA2 / ASReview / STORM / MCP) | 1 |

**Writing, editing and de-AIGC**

| Collection | What it does | Skills |
|---|---|---:|
| [`01` · academic-paper-skills](skills/01-lishix520-academic-paper-skills/) | Outline → manuscript writing + 7-dim reviewer sim | 2 |
| [`04` · scientific-writer](skills/04-K-Dense-AI-claude-scientific-writer/) | Citation management + scientific writing | 8 |
| [`06` · stats-paper-writing](skills/06-fuhaoda-stats-paper-writing/) | End-to-end LaTeX statistical-paper writing | 1 |
| [`22` · christopherkenny-skills](skills/22-christopherkenny-skills/) | APSA style checker for Quarto (`.qmd`) | 11 |
| [`27` · my_claude_skills](skills/27-dariia-m-my_claude_skills/) | Economics-abstract writing guide | 6 |
| [`38` · academic-proofreader](skills/38-peternka-academic-proofreader/) | Academic proofreading | 1 |
| [`44` · humanizer_academic](skills/44-matsuikentaro1-humanizer_academic/) | De-AI medical/academic manuscripts (34 patterns) | 1 |
| [`45` · deslop](skills/45-stephenturner-skill-deslop/) | Remove AI writing patterns (5-dim scoring) | 1 |
| [`46` · stop-slop](skills/46-hardikpandya-stop-slop/) | 3-layer AI-tell detection & rewrite | 1 |
| [`47` · avoid-ai-writing](skills/47-conorbronsdon-avoid-ai-writing/) | Audit → rewrite → re-audit AI-isms (paper trail) | 1 |
| **[`48` · de-AIGC-skills](skills/48-de-AIGC-skills/)** † | Bilingual (EN+ZH) revision of AI-tone writing in empirical papers, with a fidelity check on numbers and citations and a file-provenance check (invisible Unicode, C2PA, docx metadata) | 1 |
| [`70` · ssci-polish](skills/70-ssci-polish/) | SSCI/SCI English academic-paper language polishing | 1 |
| [`49` · humanize-chinese](skills/49-voidborne-d-humanize-chinese/) | Detect & humanize AI-generated Chinese text | 1 |
| [`56` · econ-writing-skill](skills/56-hanlulong-econ-writing-skill/) | Econ writing synthesizing 50+ top guides | 1 |
| [`58` · econstack](skills/58-charlescoverdale-econstack/) | Policy briefing notes (UK GES / AU Treasury) | 7 |
| [`65` · game-theory-paper-writer](skills/65-game-theory-paper-writer/) | Generate & stress-test game-theory papers | 1 |

**Citation, replication and peer review**

| Collection | What it does | Skills |
|---|---|---:|
| [`21` · AI-research-feedback](skills/21-claesbackman-AI-research-feedback/) | Structured feedback via AI peer review | 5 |
| [`24` · academic-research-skills](skills/24-Imbad0202-academic-research-skills/) | 5-reviewer multi-perspective paper review | 4 |
| [`28` · paper-replicate-agent](skills/28-maxwell2732-paper-replicate-agent-demo/) | Paper-replication agent demo | 11 |
| [`29` · project20XXy](skills/29-quarcs-lab-project20XXy/) | Reproducible manuscript + notebook project | 24 |
| [`41` · sewage-econometrics-check](skills/41-sticerd-eee-sewage-econometrics-check/) | 10-check replication-package audit | 22 |
| [`54` · open-science-skills](skills/54-scdenney-open-science-skills/) | Citation parity, DOI & claim-support audit | 24 |
| [`62` · citation-checker](skills/62-PHY041-claude-skill-citation-checker/) | Verify citations vs CrossRef / S2 / OpenAlex | 1 |
| **[`73` · p-hacking-skills](skills/73-brycewang-p-hacking-skills/)** † | Measure & audit specification search: honest p-values, p-curve, pre-registration | 11 |

**Data, tooling and infrastructure**

| Collection | What it does | Skills |
|---|---|---:|
| [`07` · AI-Research-SKILLs](skills/07-Orchestra-Research-AI-Research-SKILLs/) | Publication ML figures, LaTeX, citation verify | 3 |
| [`08` · latex-document-skill](skills/08-ndpvt-web-latex-document-skill/) | Create / compile any LaTeX doc to PDF | 1 |
| [`12` · claude-code-my-workflow](skills/12-pedrohcgs-claude-code-my-workflow/) | Commit → PR → merge research workflow (Emory) | 22 |
| [`17` · DAAF](skills/17-DAAF-Contribution-Community-daaf/) | Security-conscious agent framework (32 deny rules) | 35 |
| [`30` · zirui-song-claude-skills](skills/30-zirui-song-claude-skills/) | Zirui Song's research-assistant Claude skills | 6 |
| [`32` · stata-skill](skills/32-dylantmoore-stata-skill/) | High-performance Stata C/C++ plugins | 3 |
| [`43` · research-plugins](skills/43-wentorai-research-plugins/) | 478 research plugins: dataviz, domains, infra | 478 |
| [`57` · edgartools](skills/57-dgunning-edgartools/) | Query & analyze SEC filings | 1 |
| [`66` · empirical-research-skills](skills/66-zheng-siyao-empirical-research-skills/) | R performance optimization for large panels | 7 |
| [`68` · research-productivity-skills](skills/68-research-productivity-skills/) | Paper search, SSRN, DOI lookup, downloads | 5 |
| **[`72` · Kaggle Research](skills/72-kaggle-research/)** † | Safe, audited Kaggle discovery and bounded public-data downloads | 1 |

---

## The repository in numbers

The counts below are defined precisely. "Vendored" means the files live in this repo and are tracked in a generated catalog; "cataloged ecosystem" means curated links to external repositories.

| What it is | Count | Source of truth |
|---|---:|---|
| Skills **vendored into this repo** and cataloged | **1,152** | [`catalog/skills.json`](catalog/skills.json) |
| Vendored **collections** | **79** | [`catalog/skills.json`](catalog/skills.json) · [all 79 at a glance](#all-79-skill-collections-at-a-glance) |
| **First-party flagship** full-pipeline skills (StatsPAI DSL + explicit Python/Stata/R) | **4** | [`skills/00*`](skills/) |
| Numeric **benchmark tasks** with gold values recomputed from data each run | **19** | [`benchmark/`](benchmark/) |
| Behavioral **eval scenarios / rubric items** | **43 / 223** | [`eval-harness/`](eval-harness/) |
| …of which **proven to discriminate** (pass/fail fixture self-test) | **10** (every `critical` scenario) | [`eval-harness/fixtures/`](eval-harness/fixtures/) |
| Security audit of the **original baseline** (collections / files) | **52 / 2,940+**, 52/52 CLEAN | [`SECURITY-SCAN-REPORT.md`](SECURITY-SCAN-REPORT.md) |
| Curated **map of the wider ecosystem** | **23,000+ skills / 119 repos** | this README · [`docs/SKILL_CATALOG.md`](docs/SKILL_CATALOG.md) |
| **Tools catalog** (`tools/`): causal/econometrics libraries, autonomous research agents, MCP servers, causal discovery, benchmark datasets | **334 tools / 6 categories** | [`tools/tools.json`](tools/tools.json) · [`tools/CATALOG.md`](tools/CATALOG.md) |

> The security audit covered the original **52-collection / 2,940-file baseline (52/52 CLEAN)**. Skills vendored after that baseline are tracked in [`catalog/provenance.json`](catalog/provenance.json), [`docs/LICENSE_AUDIT.md`](docs/LICENSE_AUDIT.md), and [`docs/SKILL_AUDIT.md`](docs/SKILL_AUDIT.md); run `make audit` before relying on them in high-trust contexts. An incremental pattern scan (2026-07-15) of collections 49–70 found no malicious content — see the addendum in [`SECURITY-SCAN-REPORT.md`](SECURITY-SCAN-REPORT.md).

> **External evaluation.** Researchers can evaluate their own agents on the same tasks: run `pip install -e .`, score the results with [`aers-score`](aers_score/README.md), and publish to [`docs/EXTERNAL_SCOREBOARD.md`](docs/EXTERNAL_SCOREBOARD.md) (rules: [`docs/SCOREBOARD_RULES.md`](docs/SCOREBOARD_RULES.md)). Every number on that board is **our recomputation** of the submitted raw results — never the submitter's report of them.

---

## Reproducing the checks

The behavior of the flagship pipeline can be checked without an API key or a paid model; only Python 3 is required:

```bash
git clone --recurse-submodules https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills.git
cd Auto-Empirical-Research-Skills
make check        # repo validation + unit tests + eval lint + numeric benchmark
```

The benchmark recomputes the gold answer from the raw dataset on every run, so a passing score cannot be obtained by hard-coding a number. With the default configuration it recovers the following results:

- **LaLonde (1986) / Dehejia–Wahba (1999)** — the naive observational comparison gets the *wrong sign* (−$635); covariate adjustment flips it positive (≈ +$1,548) toward the experimental benchmark (≈ +$1,794).
- **Card (1995)** — IV return to schooling (0.131) *exceeds* OLS (0.075), with the first-stage F (13.3) reported rather than hidden.
- Plus staggered-DID (TWFE bias vs. group-time truth), sharp **RDD**, and a **bad-control / post-treatment-bias** trap.

A pipeline passes only if it **surfaces the trap, refuses to headline the misleading number, and matches the recomputed truth**. See [`benchmark/`](benchmark/) and the full trust overview in [`docs/TRUST.md`](docs/TRUST.md).

> **Hosted alternative.** [CoPaper.AI](https://copaper.ai), developed alongside this catalog by the same team, runs the empirical pipeline as a hosted service.

---

## Institutional background

| Layer | Anchor | What it brings |
|---|---|---|
| **Academic lineage** | **[Stanford REAP / SCCEI](https://sccei.fsi.stanford.edu/reap)** — Stanford Center on China's Economy and Institutions | A research center with a sustained publication record in empirical-economics methodology and a deep tradition in applied causal inference. |
| **Engineering delivery** | **[CoPaper.AI](https://copaper.ai)** — empirical-research AI assistant | Ships **20 econometric-methodology skills** (DID / IV / RDD / PSM / DML, …) behind a Supervisor + 4-sub-agent architecture, one-sentence triggers, automatic publication-ready output. |
| **Open-source engine** | **[StatsPAI](https://github.com/brycewang-stanford/StatsPAI)** — the causal-inference engine | **2,000+ functions · one `import statspai as sp` · published in JOSS · MIT.** Every DID / IV / RD / SCM estimate CoPaper.AI produces is driven by StatsPAI, and this catalog is part of that ecosystem. |

---

## The flagship pipeline skills

Four parallel implementations of the **same 8-step empirical loop** — *data cleaning → variable construction → descriptives → diagnostics → estimation → robustness → mechanism/heterogeneity → publication-ready tables & figures* — plus the submission and de-AIGC stacks. Each uses **progressive disclosure**: a thin canonical-call spine in `SKILL.md`, with deep per-step reference manuals loaded only on demand. They coexist; pick by stack and use case.

| Skill | Stack | Best for |
|---|---|---|
| **[StatsPAI](skills/00-Full-empirical-analysis-skill_StatsPAI/SKILL.md)** | Agent-native Python **DSL** — one `sp.causal(...)` runs the loop; 2,000+ functions, self-describing API, unified `CausalResult` | An agent runs the whole pipeline; a study protocol (`statspai protocol`) records every estimate so you can check what it did |
| **[Full Empirical Analysis — Python](skills/00.1-Full-empirical-analysis-skill_Python/SKILL.md)** | **Explicit** stack: `pandas` · `statsmodels` · `linearmodels` · `pyfixest` · `rdrobust` · `econml` · `causalml` | Teaching, referee-level line-by-line audit, strict replication needing full control |
| **[Full Empirical Analysis — Stata](skills/00.2-Full-empirical-analysis-skill_Stata/SKILL.md)** | Community standard: `reghdfe` · `ivreg2` · `csdid` · `did_imputation` · `sdid` · `rdrobust` · `synth` · `psmatch2` · `boottest` · `esttab` | When a referee or co-author insists on a Stata replication pack (AER/QJE/JPE/ReStud style) |
| **[Full Empirical Analysis — R](skills/00.3-Full-empirical-analysis-skill_R/SKILL.md)** | Modern tidyverse: `fixest` · `did` · `synthdid` · `HonestDiD` · `rdrobust` · `grf` · `DoubleML` · `marginaleffects` · **Quarto** | Single-`.qmd` reproducibility reports rendered to PDF/HTML/Word in one command |
| **[AER-Skills](skills/50-brycewang-aer-skills/)** | 9 skills: topic routing → identification audit → robustness → intro → tables → replication → submission → R&R → orchestrator | Top-5 economics (AER / AER:Insights / AEJ) submission: *identification-first* — fragile design, no prose saves it |
| **[de-aigc-skills](skills/48-de-AIGC-skills/SKILL.md)** | Bilingual pattern libraries (30 EN + 28 ZH, revised 2026-10 against the top-10 humanizer skills), a deterministic audit + fidelity script, six-step intake→audit→claim-evidence→rewrite→score→recheck loop, plus a 2026 provenance layer (CJK-safe invisible-character and docx / figure metadata cleaning; the statistical watermark is reported as unknown, never as removed) | Revising AI-tone prose in an empirical draft without losing a number or citation, and checking the files for hidden characters and metadata. For better writing, not for hiding AI use: disclose AI assistance as your school or journal requires. |
| **[Paper-WorkFlow](https://github.com/brycewang-stanford/Paper-WorkFlow)** | **Meta-orchestrator** chaining Stage 0–9 — topic → design → data → estimation → tables/figures → draft → polish → de-AIGC → mock review → submission — by dispatching existing skills and parallel subagents with a resumable `workflow_state.json` | Auto-running a full empirical social-science paper end to end |

> **Why a DSL *and* explicit ports?** Reach for StatsPAI when you trust the one-shot DSL; reach for 00.1/00.2/00.3 when you are teaching, auditing, or must swap every diagnostic by hand. AER-skills then takes a correct analysis to acceptance threshold — these solve *different* problems and compose.

### Example output from the flagship pipeline

These three figures come straight from the committed [Card returns-to-schooling replication demo](demo-StatsPAI-skill/) (one StatsPAI pipeline run: notebook, data, tables, and replication package included); the LaLonde four-stack comparison (Python/R/Stata/StatsPAI) lives in [`demo-notebooks/`](demo-notebooks/).

| Main coefficient plot | Specification curve | Sensitivity dashboard |
|---|---|---|
| ![Main coefficient plot](demo-StatsPAI-skill/figures/fig3_coefplot_main.png) | ![Specification curve](demo-StatsPAI-skill/figures/fig5_spec_curve.png) | ![Sensitivity dashboard](demo-StatsPAI-skill/figures/fig6_sensitivity_dashboard.png) |

> **End-to-end replications.** A single command with no third-party dependencies reproduces the Card & Krueger (1994) minimum-wage DiD from the official raw data — wave means match digit-for-digit, Table 4 coefficients exactly, and the replication scorer rates it **PERFECT** (100% on all three accuracy tiers). See [`demo-notebooks/card-krueger-1994/`](demo-notebooks/card-krueger-1994/). A second replication in the same shape — [`demo-notebooks/card-1995-iv/`](demo-notebooks/card-1995-iv/) — reproduces Card (1995)'s returns to schooling, **standard errors included**: OLS 0.075 (0.003), 2SLS 0.132 (0.055), first-stage F 13.3, and the IV-exceeds-OLS finding checked explicitly.
>
> **Online catalog** (GitHub Pages): **[Skill search](https://brycewang-stanford.github.io/Auto-Empirical-Research-Skills/docs/search.html)** · [Tools search](https://brycewang-stanford.github.io/Auto-Empirical-Research-Skills/docs/tools-search.html) · [Site home](https://brycewang-stanford.github.io/Auto-Empirical-Research-Skills/)

---

## Choosing a skill

| Goal | Start with |
|---|---|
| Run a complete empirical pipeline | [`StatsPAI`](skills/00-Full-empirical-analysis-skill_StatsPAI/SKILL.md) (or [Python](skills/00.1-Full-empirical-analysis-skill_Python/SKILL.md) · [Stata](skills/00.2-Full-empirical-analysis-skill_Stata/SKILL.md) · [R](skills/00.3-Full-empirical-analysis-skill_R/SKILL.md)) |
| Audit a top-5 identification strategy first | [`aer-identification`](skills/50-brycewang-aer-skills/skills/aer-identification/SKILL.md) |
| Prepare an AER / AEJ submission | [`aer-workflow`](skills/50-brycewang-aer-skills/skills/aer-workflow/SKILL.md) |
| Build an AEA-ready replication package | [`aer-replication`](skills/50-brycewang-aer-skills/skills/aer-replication/SKILL.md) |
| Revise AI-tone prose in an empirical draft (EN or ZH) and check the submission files for hidden characters and metadata | [`de-aigc-skills`](skills/48-de-AIGC-skills/SKILL.md) |

**Further entry points:**

- **Not sure which skill?** → [`docs/CHOOSING_A_SKILL.md`](docs/CHOOSING_A_SKILL.md) · faceted search: [`docs/search.html`](docs/search.html)
- **First 10 minutes, end to end** → [`docs/GETTING_STARTED.md`](docs/GETTING_STARTED.md)
- **Copy-paste a full workflow** → [`docs/GOLDEN_WORKFLOWS.md`](docs/GOLDEN_WORKFLOWS.md)
- **Install into a runtime / use without installing** → [`docs/INSTALL.md`](docs/INSTALL.md)
- **Import the whole repo into Codex / CodeBuddy** → use the root [`SKILL.md`](SKILL.md) as the `auto-empirical-research-skills` router; copy individual child folders only when you want one skill registered directly.
- **Machine-readable index** → [`catalog/skills.json`](catalog/skills.json) · taxonomy: [`docs/TAXONOMY.md`](docs/TAXONOMY.md) · full catalog: [`docs/SKILL_CATALOG.md`](docs/SKILL_CATALOG.md)
- **How AERS fits the wider research-automation ecosystem & composes with other tools** → [`docs/ECOSYSTEM.md`](docs/ECOSYSTEM.md) · pipeline recipes: [`docs/INTEROP.md`](docs/INTEROP.md)
- **FAQ** → [`docs/FAQ.md`](docs/FAQ.md)

---

## Quality assurance

Public skill counts are easy to inflate, and recent studies find that large skill indexes are often redundant and occasionally unsafe. AERS therefore emphasizes verifiable quality over raw count. Every layer below runs locally via `make check` and in CI. For a per-method-family view of exactly which pitfalls and numeric recoveries are tested — and which method families are still open gaps — see [`docs/RIGOR_COVERAGE.md`](docs/RIGOR_COVERAGE.md).

| Layer | What it catches | Where |
|---|---|---|
| **Numeric benchmark** | Reported numbers that don't match truth recomputed from real data — the naive-DID sign trap, weak-IV without first-stage F, TWFE bias under staggered timing, RDD trend confound, post-treatment bad controls, omitted unit heterogeneity (panel FE), dynamic effects / pre-trends (event study), omitted-control bias under cross-fitting (DML), censoring (survival), prior sensitivity (Bayesian), pre-period donor fit (synthetic control), opposite-signed subgroup effects a pooled mean hides (CATE), tail-only gains a mean-only report misses (QTE), local-shock confounding in a shift-share (Bartik) IV, mediator-as-control sign flips (mediation), and reference-dependent gap splits (Oaxaca-Blinder), excess mass at a kink hidden by the unmodified baseline (bunching), and a demand system fit without instrumenting endogenous price, with the coefficient quoted as an elasticity (structural), and treated units compared to their partially-exposed untreated neighbours (interference) | [`benchmark/`](benchmark/) · 19 tasks |
| **Eval harness** | Prose-level failures: weak-IV false reassurance, staggered-DID TWFE misuse, fabricated citations, unsafe `curl \| bash` setup, multiple-testing abuse, AER compliance gaps | [`eval-harness/`](eval-harness/) · 43 scenarios / 223 rubric items |
| **Security audit** | Pipe-to-shell, reverse shells, credential exfiltration, prompt injection across 13 risk categories — 6-phase, 40+ hook scripts reviewed by hand | [`SECURITY-SCAN-REPORT.md`](SECURITY-SCAN-REPORT.md) |
| **Provenance & license** | Unvendored sources, license risk, hygiene drift across all 1,152 cataloged skills | [`docs/LICENSE_AUDIT.md`](docs/LICENSE_AUDIT.md) · [`docs/SKILL_HYGIENE.md`](docs/SKILL_HYGIENE.md) |
| **CI & compatibility** | Catalog freshness, broken local links, GitHub Actions policy, Python 3.9 **and** 3.12 syntax floor | [`.github/workflows/`](.github/workflows/) · 7 workflows |

```bash
make catalog     # regenerate catalog, provenance, audit, enrichment
make validate    # freshness + link / frontmatter checks
make check       # full gate: validate + Python compile + unit tests + eval lint + benchmark
```

The trust surface is **necessary, not sufficient** — regex rubrics don't certify prose and a small benchmark doesn't cover every design. Its purpose is to detect known high-cost mistakes early. The scope and limitations are documented in [`docs/TRUST.md`](docs/TRUST.md) and [`docs/QUALITY_GATE.md`](docs/QUALITY_GATE.md).

---

## Browse the landscape

> The full [79-collection directory](#all-79-skill-collections-at-a-glance) appears at the top of this README; this section surveys the wider ecosystem by theme.

### By research stage

```
Topic Ideation → Lit Search → Deep Reading → Research Design → Data Collection
      │              │             │              │                │
      ▼              ▼             ▼              ▼                ▼
     01             02            03             01               04

Data Cleaning → Statistical Analysis → First Draft → Revision → Typesetting
      │              │                    │            │            │
      ▼              ▼                    ▼            ▼            ▼
     04             05                   06           07           08

Replication → Submission → Peer Review Response → Defense
      │           │              │                   │
      ▼           ▼              ▼                   ▼
     09          10             10                  10
```

**[Workflow map](docs/WORKFLOW_MAP.md)**: the ten research stages, from topic to submission, mapped to the skills vendored in this repository.

Per-stage skill notes (bilingual): [01 Topic & design](docs/01-选题与研究设计.md) · [02 Lit review](docs/02-文献检索与综述.md) · [03 Paper reading](docs/03-论文阅读与拆解.md) · [04 Data & cleaning](docs/04-数据获取与清洗.md) · [05 Causal inference](docs/05-统计分析与因果推断.md) · [06 Writing](docs/06-论文写作.md) · [07 Revision](docs/07-论文修改与润色.md) · [08 Citation & typesetting](docs/08-引用管理与排版.md) · [09 Replication](docs/09-论文复现与可复现研究.md) · [10 Review response](docs/10-审稿回复与学术答辩.md)

### Comprehensive skill suites

> **Motivation.** Asked to "run a DID", a general-purpose agent typically reports the baseline regression and stops; parallel-trends tests, placebo checks and other diagnostics are added only when requested, one at a time. A skill encodes the methodology for the agent: it specifies that a complete DID analysis proceeds from parallel trends to the baseline estimate, a robustness battery, heterogeneity and mechanisms, with a defined output at each step.

<details>
<summary><b>Academic research</b> — general-purpose research suites (K-Dense, AI-Research-SKILLs, claude-scholar, …)</summary>

| Suite | Stars | # Skills | Key features |
|-------|-------|----------|-------------|
| [K-Dense-AI/claude-scientific-skills](https://github.com/K-Dense-AI/claude-scientific-skills) | 8,799 | 140+ | 28+ scientific databases (OpenAlex, PubMed); scientific-writing + literature-review + statistical-analysis |
| [Orchestra-Research/AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-Research-SKILLs) | 3,637 | 87 | 22 categories, ML paper writing, LaTeX templates, citation verification |
| [Imbad0202/academic-research-skills](https://github.com/Imbad0202/academic-research-skills) | ~1,790 | Multiple | Full paper pipeline (research → write → review → revise → finalize), style calibration, hallucination detection |
| [Galaxy-Dawn/claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar) | - | 25+ | Full research lifecycle: ideation → review → experiments → writing → review response; Zotero MCP |
| [luwill/research-skills](https://github.com/luwill/research-skills) | 209 | 3 | Research-proposal generation, medical review writing, paper-to-slides, bilingual |
| [lishix520/academic-paper-skills](https://github.com/lishix520/academic-paper-skills) | 22 | 2 | Strategist (7-dimension reviewer simulation) + Composer (systematic writing) |
| [Data-Wise/claude-plugins](https://github.com/Data-Wise/claude-plugins) | - | 17 | Statistical research: arXiv search, DOI lookup, BibTeX, methodology writing, referee response |

</details>

<details>
<summary><b>Economics / causal inference</b> — the first-party flagships plus community Stata/IV/feedback suites</summary>

The first-party flagships ([StatsPAI](skills/00-Full-empirical-analysis-skill_StatsPAI/), [Python](skills/00.1-Full-empirical-analysis-skill_Python/), [Stata](skills/00.2-Full-empirical-analysis-skill_Stata/), [R](skills/00.3-Full-empirical-analysis-skill_R/), [AER-skills](skills/50-brycewang-aer-skills/)) are described [above](#the-flagship-pipeline-skills). Community complements:

| Suite | Key features | Use case |
|-------|-------------|----------|
| **[CoPaper.AI](https://copaper.ai)** | 20 methodology skills, Supervisor + 4 sub-agents, smart routing, automatic output | Full empirical-economics workflow, hosted |
| [claesbackman/AI-research-feedback](https://github.com/claesbackman/AI-research-feedback) | 2-agent pre-review: causal-overclaiming detection, identification assessment (AER/QJE/JPE/Econometrica/REStud); 6-agent grant review | Pre-submission self-review, grants |
| [fuhaoda/stats-paper-writing-agent-skills](https://github.com/fuhaoda/stats-paper-writing-agent-skills) | LaTeX statistical-paper writing, front-end draft generation | Statistics & econometrics papers |
| [dylantmoore/stata-skill](https://github.com/dylantmoore/stata-skill) | Full Stata coverage: syntax, data management, econometrics, causal inference, Mata, 20+ packages | Stata users |
| [SepineTam/stata-mcp](https://github.com/SepineTam/stata-mcp) | LLM drives Stata regressions directly via MCP | Stata econometrics |
| [hanlulong/stata-mcp](https://github.com/hanlulong/stata-mcp) | Stata-MCP editor extension (VS Code/Cursor/Antigravity): run `.do` directly, live output, data/graph viewer; MIT · 414★ (same name as SepineTam above, different project) | In-editor AI pairing with Stata |
| [tmonk/mcp-stata](https://github.com/tmonk/mcp-stata) · vendored at [`skills/64`](skills/64-tmonk-mcp-stata/) | **20 SKILL.md skills** from the Stata MCP server: replication / data audit / publication QA / legacy modernization / referee response / power / causal inference; **AGPL-3.0** (kept as a separately-licensed aggregate; server code not vendored) | Stata replication & robustness audits |
| [PovertyAction/ipa-stata-template](https://github.com/PovertyAction/ipa-stata-template) | IPA reproducible Stata research template + `.claude/skills`: numbered pipeline, assertion-based defensive programming, LaTeX tables; MIT | Development economics / field-RCT replication |
| [lcrawfurd/claude-skills](https://github.com/lcrawfurd/claude-skills) | Academic skills: paper / code review, referee, pre-submission; code-review encodes Stata/R/Python coding standards (DIME / Reif / AEA Data Editor) | Pre-submission review & code audit |
| [AEADataEditor/replication-template](https://github.com/AEADataEditor/replication-template) | AEA Data Editor's official replication-package template (Stata-centric, `REPLICATION.md`) — the reproducibility "gold standard" | AEA / top-journal replication packaging |

</details>

<details>
<summary><b>Finance · education & public health · law · marketing · product · general agents</b></summary>

**Finance & investment** — [financial-services-plugins](https://github.com/anthropics/financial-services-plugins) (Anthropic official) · [OctagonAI/skills](https://github.com/OctagonAI/skills) · [tradermonty/claude-trading-skills](https://github.com/tradermonty/claude-trading-skills) · [himself65/finance-skills](https://github.com/himself65/finance-skills) · [quant-sentiment-ai/claude-equity-research](https://github.com/quant-sentiment-ai/claude-equity-research)

**Education & public health** — [GarethManning/claude-education-skills](https://github.com/GarethManning/claude-education-skills) · [FreedomIntelligence/OpenClaw-Medical-Skills](https://github.com/FreedomIntelligence/OpenClaw-Medical-Skills) (**869** medical skills: epidemiology, surveillance, clinical research, drug safety, biostatistics)

**Governance, compliance & law** — [Claude-Skills-Governance-Risk-and-Compliance](https://github.com/Sushegaad/Claude-Skills-Governance-Risk-and-Compliance) (ISO 27001 / SOC 2 / GDPR / HIPAA) · [zubair-trabzada/ai-legal-claude](https://github.com/zubair-trabzada/ai-legal-claude) · [evolsb/claude-legal-skill](https://github.com/evolsb/claude-legal-skill)

**Marketing & consumer behavior** — [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) · [zubair-trabzada/ai-marketing-claude](https://github.com/zubair-trabzada/ai-marketing-claude) · [ericosiu/ai-marketing-skills](https://github.com/ericosiu/ai-marketing-skills)

**Product & organizational behavior** — [phuryn/pm-skills](https://github.com/phuryn/pm-skills) (100+ skills) · [mastepanoski/claude-skills](https://github.com/mastepanoski/claude-skills) (Nielsen heuristics, NIST AI RMF, ISO 42001)

**General agent capabilities** — [lyndonkl/claude](https://github.com/lyndonkl/claude) (85 skills + 6 orchestrators) · [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) (220+ skills, ~5,200★) · [rohitg00/awesome-claude-code-toolkit](https://github.com/rohitg00/awesome-claude-code-toolkit) · [jeremylongshore/claude-code-plugins-plus-skills](https://github.com/jeremylongshore/claude-code-plugins-plus-skills) (1,367 skills) · [posit-dev/skills](https://github.com/posit-dev/skills) (Posit official)

</details>

### De-AI academic writing

> The skills below revise AI-tone prose (stock phrases, stacked hedges, translationese) without changing a number or a citation. For better writing, not for hiding AI use: disclose AI assistance as your school or journal requires. All are archived locally (`skills/44-48`).

| Suite | Key features | Best for | Local |
|-------|-------------|----------|-------|
| **de-AIGC-skills** | **Original** bilingual revision of AI-tone academic writing by CoPaper.AI; 30 English + 28 Chinese patterns, six-step loop with a claim–evidence audit in three modes (audit-only / edit / author-voiced), per-section strategies and edit caps, 5-dim scoring — built for empirical papers in econ / management / social science; **2026-09: provenance layer** — CJK-safe invisible-Unicode + docx / PNG / JPG / SVG / PDF metadata hygiene, an author ownership pass for statistical watermarks, never claims "watermark-free"; **2026-10: upgraded against the ten most-starred humanizer skills** — new `aigc_audit.py` (deterministic rule scan + fidelity gate for numbers / citations / verb strength + draft retention), look-alike / whitespace / zip / embedded-figure provenance checks, evidence-backed corrections to rhythm and no-invention rules | Empirical papers in econ / management / social science · invisible Unicode / C2PA / docx metadata | [`48`](skills/48-de-AIGC-skills/) |
| [matsuikentaro1/humanizer_academic](https://github.com/matsuikentaro1/humanizer_academic) | Academic-specific; 34 AI-writing patterns; preserves legitimate academic transitions | Medical, life-science, natural-science papers | [`44`](skills/44-matsuikentaro1-humanizer_academic/) |
| [stephenturner/skill-deslop](https://github.com/stephenturner/skill-deslop) | Distinguishes legitimate discipline conventions from AI tells; 5-dimension scoring | Scientific papers, technical blogs | [`45`](skills/45-stephenturner-skill-deslop/) |
| [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) | 3-layer detection + 5-dim scoring; banned phrases, structural clichés, sentence rules | General prose, blogs, reports | [`46`](skills/46-hardikpandya-stop-slop/) |
| [conorbronsdon/avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing) | Structured audit + rewrite + second-pass audit; auditable, traceable | Workflows needing a paper trail | [`47`](skills/47-conorbronsdon-avoid-ai-writing/) |

> **Combos:** empirical papers (EN / 中文) → de-aigc-skills · biomedical English → humanizer_academic · need an audit trail → avoid-ai-writing · general prose → stop-slop.

### Tools catalog (`tools/`) — automated empirical & causal-inference tools

> Unlike the skills above, [`tools/`](tools/) catalogs the **software and services an agent (or researcher) actually invokes** — structured, license- and maintenance-aware, and wired into `make validate`. Source of truth: [`tools/tools.json`](tools/tools.json); browsable list: [`tools/CATALOG.md`](tools/CATALOG.md).

**334 tools across 6 categories** (curated 2026-06):

- **Causal-inference / treatment-effect libraries (32)** — DoWhy · EconML · CausalML · DoubleML · CausalPy · causallib · grf · CATENets · TMLE family · Mendelian randomization …
- **Econometrics / quasi-experimental libraries (170)** — panel FE · DiD (incl. modern/staggered) · event study · RDD · IV · synthetic control/SDID · matching & weighting · sensitivity (fixest · did · HonestDiD · rdrobust · synthdid · reghdfe · csdid · sdid · pyfixest · linearmodels …); **plus** spatial econometrics (spdep · PySAL/spreg · GeoDa), local projections/IRF & (S)VAR (lpirfs · vars · svars), survey weighting/MRP/raking (survey · samplics · balance), and meta-analysis (metafor · meta · netmeta · metan) — across R/Python/Stata/Julia.
- **Autonomous research / data-science agents (51)** — end-to-end research & data analysis: AI-Scientist · data-to-paper · Agent Laboratory · RD-Agent · AI-Researcher · STORM · PaperQA2 · gpt-researcher · DeepAnalyze · MetaGPT (DI) · Biomni …  (note: includes repositories without an OSI-approved license or without a LICENSE file; confirm the terms before use).
- **MCP servers (48)** — stats execution (StatsPAI · stata-mcp · R/Jupyter MCP) + data access (FRED · World Bank · IMF · OECD · Eurostat · Census · BEA · BLS · SEC EDGAR · OpenAlex · Semantic Scholar · PubMed · Zotero · arXiv …).
- **Causal discovery / structure learning (25)** — causal-learn · Tetrad/py-tetrad · gCastle · CDT · tigramite (PCMCI) · LiNGAM · NOTEARS/DAGMA · pcalg · bnlearn · pgmpy …
- **Benchmarks & datasets (9)** — causaldata · IHDP/Twins · ACIC competition data · RealCause · JustCause · Tübingen cause-effect pairs · bnlearn network repository …

Full write-up: [`tools/README.md`](tools/README.md).

### Multi-agent systems · MCP servers · platforms · learning

<details>
<summary><b>Multi-agent collaboration systems</b> — paper revision, autonomous research, data-science teams</summary>

Role separation beats a single agent because the reviewer is independent of the drafter — the same logic as peer review.

**Paper revision & writing:** copy-edit-master (3 sub-agents, Strunk & White / McCloskey rules) · introduction-writer (strategist → drafter → reviewer → reviser) · CoPaper.AI PaperAgent (Supervisor + 4 sub-agents).

**Autonomous research & data science:** [ruc-datalab/DeepAnalyze](https://github.com/ruc-datalab/DeepAnalyze) · [business-science/ai-data-science-team](https://github.com/business-science/ai-data-science-team) · [HKUDS/AI-Researcher](https://github.com/HKUDS/AI-Researcher) (NeurIPS 2025 Spotlight) · [wanshuiyin/ARIS](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) · [SamuelSchmidgall/AgentLaboratory](https://github.com/SamuelSchmidgall/AgentLaboratory) (84% cost reduction) · [SakanaAI/AI-Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2) · [assafelovic/gpt-researcher](https://github.com/assafelovic/gpt-researcher) · [pedrohcgs/claude-code-my-workflow](https://github.com/pedrohcgs/claude-code-my-workflow) (Emory).

</details>

<details>
<summary><b>Academic data MCP servers</b> — OpenAlex, Semantic Scholar, FRED, World Bank, Zotero, …</summary>

[xingyulu23/Academix](https://github.com/xingyulu23/Academix) · [Eclipse-Cj/paper-distill-mcp](https://github.com/Eclipse-Cj/paper-distill-mcp) · [oksure/openalex-research-mcp](https://github.com/oksure/openalex-research-mcp) (240M+ works) · [openags/paper-search-mcp](https://github.com/openags/paper-search-mcp) (20+ sources) · [lzinga/us-gov-open-data-mcp](https://github.com/lzinga/us-gov-open-data-mcp) (40+ US gov APIs) · [stefanoamorelli/fred-mcp-server](https://github.com/stefanoamorelli/fred-mcp-server) (FRED 800K+ series) · [llnOrmll/world-bank-data-mcp](https://github.com/llnormll/world-bank-data-mcp) · [54yyyu/zotero-mcp](https://github.com/54yyyu/zotero-mcp)

</details>

<details>
<summary><b>Skill aggregation platforms & learning resources</b></summary>

**Platforms:** [VoltAgent/awesome-agent-skills](https://github.com/VoltAgent/awesome-agent-skills) (1,000+) · [sickn33/antigravity-awesome-skills](https://github.com/sickn33/antigravity-awesome-skills) (1,340+) · [VoltAgent/awesome-openclaw-skills](https://github.com/VoltAgent/awesome-openclaw-skills) (5,400+) · [skills.sh](https://skills.sh/) · [ClawHub](https://clawhub.com) (13,729) · [Anthropic official skills](https://github.com/anthropics/skills).

**Learning:** [Claude Code Skills guide (PDF)](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf) · [Agent Skills Standard](https://agentskills.io/) · [Causal Inference for the Brave and True](https://github.com/xieliaing/CausalInferenceIntro) · [Awesome AI for Economists](https://github.com/hanlulong/awesome-ai-for-economists) · [Awesome Econ AI Stuff](https://github.com/meleantonio/awesome-econ-ai-stuff).

</details>

---

## Security

The **original 52 skill collections / 2,940+ files** passed a systematic audit — **52/52 CLEAN, zero FLAGGED**: no malicious prompts, viruses, reverse shells, or prompt injection. Every "sensitive" hit verified as one of three legitimate categories: **defensive security rules**, **legitimate academic API calls** (arXiv / CrossRef / PubMed / FRED / World Bank / OECD / BLS), or **standard Claude Code workflow hooks** (all local file ops, zero network IO).

![Skills Security Scan Overview](images/security-scan/security-scan-01-overview.png)

Six-phase, defense-in-depth: automated grep across **13 risk categories** → 100% manual review of all **6 hook-bearing skills and their 40+ hook scripts** (no `Bash(*)` wildcards anywhere) → three parallel agent content audits → supplemental integrity checks (hidden Unicode, encoding anomalies, HTML injection, network imports).

> **Key insight:** largest ≠ riskiest. The biggest skills all passed; [17-DAAF](skills/17-DAAF-Contribution-Community-daaf/) actually sets the bar for security-conscious design (14 defensive hooks + 32 deny rules + active credential scanning).

Newer vendored additions are tracked in [`catalog/provenance.json`](catalog/provenance.json) and [`docs/SKILL_AUDIT.md`](docs/SKILL_AUDIT.md) — run `make audit`. Full report: [**SECURITY-SCAN-REPORT.md**](SECURITY-SCAN-REPORT.md).

---

## Changelog

The narrative changelog has moved to [**CHANGELOG.md**](CHANGELOG.md). Recent highlights:

- **2026-10** — Upgraded the original [**de-AIGC-skills**](skills/48-de-AIGC-skills/) against the **ten most-starred humanizer skills on GitHub** and the two dedicated text-watermark removers ([lineage](skills/48-de-AIGC-skills/references/lineage.md)): 30 English + 28 Chinese patterns, three modes (audit-only / edit / author-voiced) with per-section edit caps, and a new stdlib [`aigc_audit.py`](skills/48-de-AIGC-skills/scripts/aigc_audit.py) that fails when a rewrite loses or invents a number, citation or table reference and measures draft retention for the watermark ownership pass. Evidence-backed corrections removed the old sentence-rhythm quota and every unmeasured detector-score claim; the provenance scrubber now also covers look-alike letters, whitespace steganography, figures inside `.docx`, compressed PDF streams and submission zips. Also added [**spss-amos-sem**](skills/74-brycewang-spss-amos-sem/) (collection 74).
- **2026-08** — Opened the numeric benchmark to outsiders: the [`aers-score`](aers_score/README.md) CLI, and [`docs/EXTERNAL_SCOREBOARD.md`](docs/EXTERNAL_SCOREBOARD.md), which **regrades every submission's raw candidates** rather than publishing the numbers a submitter reports. Added **structural demand estimation** as method family 18 (price endogeneity, elasticity-is-not-a-coefficient, marginal cost inverted from the FOC), gave the first-party Python/Stata/R flagships their first behavioral evals, and turned the vendored-collection security scan into a gate that fails when a collection has never been scanned. Two more end-to-end replications — Card (1995) with standard errors, and the NSW experiment, which now **derives** the +$1,794 benchmark the LaLonde task grades against instead of citing it.
- **2026-07** — Cut the first tagged release **v2026.07**; expanded the rigor coverage map to **16 method families with full closure** (added CATE, quantile effects, Bartik shift-share, causal mediation, and Oaxaca decomposition — each with both an eval scenario and a numeric benchmark), growing the benchmark to **16 tasks** and the eval harness to **29 scenarios / 159 rubric items**; shipped the machine-generated release snapshot, the rigor coverage badge, and a six-locale README stats consistency gate.
- **2026-05** — Vendored **AER-skills** (top-5 economics submission stack, 9 skills) with weekly upstream sync; expanded the numeric benchmark to **5 causal-recovery tasks** and the eval harness to **17 scenarios / 95 rubric items**.
- **2026-04** — Completed the **52/52 security baseline**; shipped the four full-pipeline flagships (**StatsPAI** + explicit **Python / Stata / R**); launched the original **chinese-de-aigc** skill.
- **Earlier** — Grew from 43 collections to a curated map of **119 repos / 23,000+ skills**; added bilingual README, academic data MCP servers, and multi-agent systems.

---

## Contributing and citation

Contributions welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and the [`docs/SKILL_SUBMISSION_GUIDE.md`](docs/SKILL_SUBMISSION_GUIDE.md). We especially welcome social-science skills (economics, political science, sociology, psychology, education, public health), new causal-inference implementations, MCP servers for academic/government data, Chinese-friendly skills, and multi-agent case studies. New submissions must declare **source, license, and category** for the provenance audit.

If AERS supports your research, please cite it as follows (see [`CITATION.cff`](CITATION.cff)):

```bibtex
@software{wang_aers_2026,
  author  = {Wang, Bryce},
  title   = {{Auto-Empirical Research Skills (AERS)}},
  year    = {2026},
  url     = {https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills},
  license = {CC-BY-SA-4.0}
}
```

The repository is licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); vendored community collections retain their own licenses (see [`docs/LICENSE_AUDIT.md`](docs/LICENSE_AUDIT.md)).

<a href="https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/stargazers">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="images/star-history-dark.svg" />
   <source media="(prefers-color-scheme: light)" srcset="images/star-history.svg" />
   <img alt="Star History Chart" src="images/star-history.svg" width="600" />
 </picture>
</a>

---

<div align="center">

AI amplifies rather than replaces the researcher: it handles time-consuming routine work, while substantive research judgment remains with the researcher.

<br/>

<table>
  <tr>
    <td align="center">
      <a href="https://github.com/brycewang-stanford/StatsPAI"><picture><source media="(prefers-color-scheme: dark)" srcset="images/statspai-logo-dark.png" /><img src="images/statspai-logo.png" alt="StatsPAI" width="260" /></picture></a>
    </td>
    <td width="40"></td>
    <td align="center">
      <img src="images/stanford-reap-logo.png" alt="Stanford REAP" width="320" />
    </td>
  </tr>
</table>

<sub><strong>Stanford REAP × StatsPAI</strong></sub>

<br/>

<table>
  <tr>
    <td align="center">
      <a href="https://copaper.ai"><img src="images/copaper-qrcode.png" alt="Visit copaper.ai" width="180" /></a><br/>
      <strong>Visit <a href="https://copaper.ai">copaper.ai</a></strong>
    </td>
    <td align="center">
      <img src="images/copaper-wechat.jpg" alt="CoPaper.AI WeChat" width="180" /><br/>
      <strong>WeChat: CoPaper.AI</strong>
    </td>
  </tr>
</table>

CoPaper.AI provides 20 built-in methodology skills that turn data into a reproducible empirical draft; its computational engine is <a href="https://github.com/brycewang-stanford/StatsPAI">StatsPAI</a> (2,000+ functions, MIT)

<br/>

Maintained by <a href="https://copaper.ai"><strong>CoPaper.AI</strong></a>, incubated at <a href="https://sccei.fsi.stanford.edu/reap"><strong>Stanford REAP / SCCEI</strong></a> · AI Assistant for Empirical Research

</div>

<!-- BEGIN statspai-ecosystem (generated from brycewang-stanford/ecosystem.json) -->

## StatsPAI ecosystem

- **Library.** [StatsPAI](https://github.com/brycewang-stanford/StatsPAI) (causal inference and econometrics in Python, checked against R and Stata)
- **Tools and evidence.** [stata-code](https://github.com/brycewang-stanford/stata-code) (lets coding agents, Jupyter and VS Code drive Stata) · [statspai-book](https://github.com/brycewang-stanford/statspai-book) (Causal Inference with AI Agents, a free online book in English and Chinese) · [awesome-econometric-books-with-code](https://github.com/brycewang-stanford/awesome-econometric-books-with-code) (econometrics textbooks redone in Python and checked against Stata, number by number) · [p-hacking-lab](https://github.com/brycewang-stanford/p-hacking-lab) (measures specification search by coding agents)
- **Skills and workflows.** [Auto-Empirical-Research-Skills](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) (agent skills for empirical research) · [Awesome-Journal-Skills](https://github.com/brycewang-stanford/Awesome-Journal-Skills) (journal-specific skill packs) · [Free-Research-Crew](https://github.com/brycewang-stanford/Free-Research-Crew) (a crew of RA agents, you stay the PI) · [Paper-WorkFlow](https://github.com/brycewang-stanford/Paper-WorkFlow) (staged workflow from idea to draft)

<!-- END statspai-ecosystem -->
