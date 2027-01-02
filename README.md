[![Awesome](https://awesome.re/badge.svg)](https://awesome.re)
[![GitHub stars](https://img.shields.io/github/stars/brycewang-stanford/Auto-Empirical-Research-Skills?style=social)](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills)
[![License: CC BY-SA 4.0](https://img.shields.io/badge/License-CC%20BY--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-sa/4.0/)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
[![Validate catalog](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/actions/workflows/validate-catalog.yml/badge.svg)](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/actions/workflows/validate-catalog.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/brycewang-stanford/Auto-Empirical-Research-Skills/badge)](https://scorecard.dev/viewer/?uri=github.com/brycewang-stanford/Auto-Empirical-Research-Skills)
[![Security audit: baseline 52/52 CLEAN](https://img.shields.io/badge/security%20audit-baseline%2052%2F52%20CLEAN-brightgreen)](SECURITY-SCAN-REPORT.md)
[![Rigor coverage](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fbrycewang-stanford%2FAuto-Empirical-Research-Skills%2Fmain%2Fdocs%2Fbadges%2Frigor-coverage.json)](docs/RIGOR_COVERAGE.md)
[![Powered by StatsPAI](https://img.shields.io/badge/powered%20by-StatsPAI-orange)](https://github.com/brycewang-stanford/StatsPAI)

# Auto-Empirical Research Skills (AERS)

**面向实证社会科学研究的 AI 智能体技能库**

<div align="center">

**语言：** [English](README-en.md) · 简体中文（默认） · [繁體中文](README-zh-TW.md) · [日本語](README-ja.md) · [한국어](README-ko.md)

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
  <sub>由斯坦福大学 REAP 实证研究方法团队开发与维护</sub>

  <br/>
  <br/>

  <img src="images/aers-readme-cover-cn.png" alt="实证研究智能体技能库封面图" width="100%" />

  <br/>
</div>

## 摘要

AERS 是一个面向实证社会科学研究的 AI 智能体技能（agent skills）库，目前收录 79 个合集、共 1,152 个 skill（以 [`catalog/skills.json`](catalog/skills.json) 为准），覆盖选题、文献综述、数据获取、识别策略、估计、稳健性检验、表格与图形、论文写作、同行评审与投稿等研究环节。

本库由两部分构成：其一，由 Stanford REAP × StatsPAI 团队开发的少量自研旗舰 skill，用于执行从数据清洗到投稿初稿的完整实证分析流程；其二，经过安全审计、按研究阶段组织的社区 skill 合集，均以上游快照形式收录，并保留来源与许可证信息。与单纯的数量汇编不同，本库旗舰流程的行为由数值基准与行为评测加以检验：基准任务在每次运行时从原始数据重新计算标准答案，因此无法通过硬编码数值通过检验。

**使用入口。** [Skill 检索页](docs/search.html)支持按方法、研究阶段、编程语言与许可证筛选全部 skill；在终端执行 `make quickstart` 可输出同样的概览。各合集的完整描述见 [`docs/CONTENT_ZH.md`](docs/CONTENT_ZH.md)；英文读者请参阅 [`README-en.md`](README-en.md)。

**配套教材。** 智能体跑得快，不等于做得对。免费在线教材[《用 AI 智能体做因果推断》](https://brycewang-stanford.github.io/statspai-book/zh/)讲怎样[给智能体写任务简报、检查它实际跑了什么](https://brycewang-stanford.github.io/statspai-book/zh/33-directing-agents.html)，并用 40 道已知答案的题[测试了三个模型](https://brycewang-stanford.github.io/statspai-book/zh/34-crews-evaluation.html#sec-zh-crew-agents)。中英双语，方法配有 Python、Stata 和 R 代码。

## 目录

1. [质量保证](#1-质量保证)
2. [计算引擎：StatsPAI](#2-计算引擎statspai)
3. [安装与使用](#3-安装与使用)
4. [端到端研究流程](#4-端到端研究流程)
5. [合集目录](#5-合集目录)
6. [文档结构与维护](#6-文档结构与维护)
7. [项目历程](#7-项目历程)
8. [引用](#8-引用)

---

## 1. 质量保证

本库对旗舰流程设有可复核的检验。下表数字由 `make validate` 中的 readme-stats 检查器对照仓库中的实际文件自动校验。

| 检验类型 | 数量 | 位置 |
|---|---|---|
| 数值基准任务：每次运行时从真实数据重新计算标准答案 | **19** | [`benchmark/`](benchmark/) |
| 行为评测场景 / 评分条目 | **43 / 223** | [`eval-harness/`](eval-harness/) |
| 其中经证实具有区分能力的场景（通过 / 不通过双 fixture 自检） | **10**（含全部 7 个 critical 场景） | [`eval-harness/fixtures/`](eval-harness/fixtures/) |

完整说明见 [`docs/TRUST.md`](docs/TRUST.md) 与 [`docs/RIGOR_COVERAGE.md`](docs/RIGOR_COVERAGE.md)。需要说明的是，上述检验是必要条件而非充分条件：基于规则的评分无法认证文本质量，规模有限的基准也无法覆盖全部研究设计。其目的在于尽早发现已知的高代价错误，例如弱工具变量、交错处理下的 TWFE 偏误以及坏控制变量。

**外部评测。** 研究者可使用同一套试题评测自己的智能体：执行 `pip install -e .` 后，用 [`aers-score`](aers_score/README.md) 评分，结果发布于 [`docs/EXTERNAL_SCOREBOARD.md`](docs/EXTERNAL_SCOREBOARD.md)（规则见 [`docs/SCOREBOARD_RULES.md`](docs/SCOREBOARD_RULES.md)）。榜单数字均由本项目使用同一评分器对提交的原始结果重新计算，而非采用提交者自报的数字。

**安全审计。** 最初收录的 52 个合集（2,940 余个文件）已完成系统性安全审计，结果为 52/52 无风险；此后新增的合集记录于 [`catalog/provenance.json`](catalog/provenance.json) 与 [`docs/SKILL_AUDIT.md`](docs/SKILL_AUDIT.md)。详见 [`SECURITY-SCAN-REPORT.md`](SECURITY-SCAN-REPORT.md)。

---

## 2. 计算引擎：StatsPAI

本库的因果推断与计量分析以 [StatsPAI](https://github.com/brycewang-stanford/StatsPAI) 为主要计算后端。StatsPAI 是由同一团队（Stanford REAP）开发与维护的开源 Python 库（MIT 许可，`pip install statspai`），两者同步迭代。其主要特点如下：

- **覆盖常用 Stata / R 命令的功能。** `reghdfe`、`csdid`、`rdrobust`、`synth`、`fixest`、`did` 等命令的常见用法可通过 `import statspai as sp` 在 Python 中实现，涵盖 DID、RD、IV、SCM、DML 与匹配等方法。
- **与 Stata / R 对照过。** StatsPAI 2.0 的 1,355 个估计量中，1,212 个与 R 或 Stata 实跑对照过，每一处超过百万分之一的差异都有解释，其余 143 个逐个写明原因。见[证据说明](https://brycewang-stanford.github.io/StatsPAI/claims-and-evidence/)。
- **面向智能体的接口设计。** 估计结果以结构化对象返回，并内置 MCP Server，便于 Claude、Codex 等智能体直接调用、诊断、审计并生成表格。
- **无需 Stata / R 运行环境。** 不依赖商业软件许可证，可在纯 Python 流程中端到端运行。

安装后可以直接运行下面的例子（美国 50 个州 2000—2010 年的真实数据，交错 DID）：

```python
import statspai as sp

df = sp.datasets.castle_doctrine(event_time=True)
cs = sp.callaway_santanna(df, y="l_homicide", g="gvar", t="year", i="sid",
                          control_group="nevertreated", base_period="varying")
att = sp.aggte(cs, type="simple")
print(f"ATT {att.estimate:.4f}  SE {att.se:.4f}")     # ATT 0.1104  SE 0.0387，与 R 的 did 包相同
```

其他任务（IV、断点回归、固定效应、合成控制、导出回归表、从 Stata 迁移）各有一页可运行的例子，见[中文任务页](https://brycewang-stanford.github.io/StatsPAI/zh/tasks/)。

---

## 3. 安装与使用

### 3.1 由智能体代为安装

最简便的方式是将项目地址 `https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills` 提供给 Claude Code 或 Codex，并说明安装作用域（目录、项目或全局），其余步骤由智能体完成。例如：

```text
帮我安装 https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills
装到「全局」（~/.claude/skills/），我想在所有项目里都能用
```

将最后一行替换为所需的作用域即可：

| 作用域 | 对智能体的说明 | 安装位置 |
|:--|:--|:--|
| **目录**（仅当前会话使用） | “只在当前目录用，不要全局安装” | 当前工作目录下的 `.claude/skills/` |
| **项目**（团队共享，可提交至 git） | “装到本项目” | 项目根目录 `.claude/skills/` |
| **全局**（所有项目可用） | “装到全局” | `~/.claude/skills/`（Codex 为 `~/.agents/skills/`，旧版本为 `~/.codex/skills/`） |

若已将仓库克隆或下载到本地，可将 `Auto-Empirical-Research-Skills` 文件夹的本地路径提供给智能体，并要求其按照 [`INSTALL.md`](INSTALL.md) 安装：

```text
帮我安装这个本地 skills 包：/Users/你的用户名/Downloads/Auto-Empirical-Research-Skills
我用的是 Codex（或 Claude Code / WorkBuddy），装到全局，所有项目都能用。
请先读这个文件夹里的 INSTALL.md，按我这个软件的方式装好；装完告诉我装到了哪个目录、怎么确认已经生效。
```

> 复制路径的方法：macOS 在访达中选中文件夹后按 `Option + Command + C`；Windows 按住 `Shift` 右键并选择「复制为路径」；也可直接将文件夹拖入智能体输入框。详细步骤见 [`INSTALL.md`](INSTALL.md) 方法 0。

### 3.2 手动安装

**方法 A：插件市场（Claude Code v2.1.74 及以上，推荐，支持升级）**

```bash
claude plugin marketplace add brycewang-stanford/Auto-Empirical-Research-Skills
claude plugin install statspai@auto-empirical-research-skills                   # StatsPAI 计算引擎：估计前检查数据，估计后审计结果
claude plugin install aer-skills@auto-empirical-research-skills                 # 顶刊投稿全流程（9 skills）
claude plugin install empirical-analysis-python@auto-empirical-research-skills  # Python 计量流水线
claude plugin install empirical-analysis-stata@auto-empirical-research-skills   # Stata 计量流水线
claude plugin install empirical-analysis-r@auto-empirical-research-skills       # R + Quarto 流水线
```

`statspai` 插件需要先在项目的 Python 环境里 `pip install -U statspai`，其中的 MCP 服务器还需要 [uv](https://docs.astral.sh/uv/)。添加市场时若提示 `Invalid schema`，请先运行 `claude update`（2.1.74 及以上可用）。

**方法 B：仅复制单个 skill 文件夹**

```bash
git clone --recurse-submodules https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills.git
cd Auto-Empirical-Research-Skills

cp -R skills/00.1-Full-empirical-analysis-skill_Python  .claude/skills/   # 项目级
cp -R skills/00.1-Full-empirical-analysis-skill_Python  ~/.claude/skills/ # 全局
```

复制的文件夹必须直接包含 `SKILL.md`；部分合集的 `SKILL.md` 位于下一层目录，此时应复制该层。

### 3.3 使用方法

在新会话中以自然语言描述研究任务，智能体会根据各 skill 的 `description` 自动选择；若未能正确匹配，可直接指明方法或 skill 名称。例如：

```text
用面板数据跑一个 Callaway–Sant'Anna 事件研究，并出 HonestDiD 稳健性和期刊级表格
```

完整安装说明（包括 Codex 安装方法 2C、Codex / CodeBuddy 整库导入、`--plugin-dir` 单次加载与常见故障排查）见 [`INSTALL.md`](INSTALL.md)。

---

## 4. 端到端研究流程

AERS 中的 skill 可以组合为覆盖一篇论文全过程的研究流程：选题精炼、文献综述、数据获取、识别策略、估计建模、稳健性审计、出版级表格与图形、写作与同行评审，以及降 AIGC 与投稿。该流程既可自动运行，也允许研究者在任一阶段介入：每一阶段的产物均写入磁盘，研究者可手动修改方法、补充变量或增加稳健性检验，再由后续阶段继续执行。

### 4.1 九个阶段及代表性合集

| 阶段 | 内容 | 代表性合集 |
|:--:|:--|:--|
| 1 | **选题精炼**：将初步设想收敛为可证伪、可执行的研究问题 | [25 Diverga](skills/25-HosungYou-Diverga/) · [33 claude-scholar](skills/33-Galaxy-Dawn-claude-scholar/) · [05 research-superpower](skills/05-kthorn-research-superpower/) · [11 compound-science](skills/11-James-Traina-compound-science/) |
| 2 | **文献综述**：检索、筛选、PRISMA 流程、批判性阅读与主题分析 | [36 literature-review-skill](skills/36-taoyunudt-literature-review-skill/) · [24 academic-research-skills](skills/24-Imbad0202-academic-research-skills/) · [59 openalex-skill](skills/59-shiquda-openalex-skill/) · [68 research-productivity-skills](skills/68-research-productivity-skills/) · [53 thematic-analysis](skills/53-keemanxp-thematic-analysis-skill/) |
| 3 | **数据获取**：公开数据库、API、网页抓取与数据清洗 | [33 claude-scholar](skills/33-Galaxy-Dawn-claude-scholar/) · [68 research-productivity-skills](skills/68-research-productivity-skills/) · [32 stata-skill](skills/32-dylantmoore-stata-skill/) · [57 edgartools](skills/57-dgunning-edgartools/) |
| 4 | **识别策略**：DID、RD、IV、SCM、DML 与匹配 | [75 identification-strategy](skills/75-brycewang-identification-strategy/)†（先选设计） · [00 StatsPAI](skills/00-Full-empirical-analysis-skill_StatsPAI/)† · [10 causal-inference-mixtape](skills/10-Jill0099-causal-inference-mixtape/) · [13 MixtapeTools](skills/13-scunning1975-MixtapeTools/) · [51 CausalPy](skills/51-pymc-labs-CausalPy/) · [63 scientific-agent-skills](skills/63-tondevrel-scientific-agent-skills/) |
| 5 | **估计建模**：Python、Stata、R 三种技术栈 | [00.1 Full Empirical · Python](skills/00.1-Full-empirical-analysis-skill_Python/)† · [00.2 Full Empirical · Stata](skills/00.2-Full-empirical-analysis-skill_Stata/)† · [00.3 Full Empirical · R](skills/00.3-Full-empirical-analysis-skill_R/)† · [40 pyfixest](skills/40-py-econometrics-pyfixest/) · [39 marginaleffects](skills/39-vincentarelbundock-marginaleffects/) · [09 awesome-econ-ai](skills/09-meleantonio-awesome-econ-ai-stuff/) · [74 SPSS + AMOS 问卷结构方程](skills/74-brycewang-spss-amos-sem/)† |
| 6 | **稳健性审计**：复现包检查、Honest-DiD 与审稿模拟 | [41 sewage-econometrics-check](skills/41-sticerd-eee-sewage-econometrics-check/) · [50 AER-skills](skills/50-brycewang-aer-skills/)† · [73 p-hacking-skills](skills/73-brycewang-p-hacking-skills/)† · [21 AI-research-feedback](skills/21-claesbackman-AI-research-feedback/) |
| 7 | **表格与图形**：期刊出版级排版与 LaTeX 嵌入 | [00 StatsPAI](skills/00-Full-empirical-analysis-skill_StatsPAI/)† · [07 AI-Research-SKILLs](skills/07-Orchestra-Research-AI-Research-SKILLs/) · [33 claude-scholar](skills/33-Galaxy-Dawn-claude-scholar/) · [08 latex-document-skill](skills/08-ndpvt-web-latex-document-skill/) |
| 8 | **写作与同行评审**：LaTeX / Quarto、审稿人模拟与校对 | [06 stats-paper-writing](skills/06-fuhaoda-stats-paper-writing/) · [04 scientific-writer](skills/04-K-Dense-AI-claude-scientific-writer/) · [22 christopherkenny-skills](skills/22-christopherkenny-skills/) · [38 academic-proofreader](skills/38-peternka-academic-proofreader/) · [56 econ-writing-skill](skills/56-hanlulong-econ-writing-skill/) · [16 clo-author](skills/16-hsantanna88-clo-author/) |
| 9 | **去 AI 腔修订、文件溯源检查与投稿**：英文 30 类、中文 28 类 AI 写作模式；数字与引用保真核对；隐藏字符、形近字、C2PA 与 docx 元数据检查 | [48 de-AIGC-skills](skills/48-de-AIGC-skills/)† · [44 humanizer_academic](skills/44-matsuikentaro1-humanizer_academic/) · [45 deslop](skills/45-stephenturner-skill-deslop/) · [46 stop-slop](skills/46-hardikpandya-stop-slop/) · [47 avoid-ai-writing](skills/47-conorbronsdon-avoid-ai-writing/) · [49 humanize-chinese](skills/49-voidborne-d-humanize-chinese/) |

† 表示 Stanford REAP × StatsPAI 团队自研的合集。

### 4.2 流程编排：Paper-WorkFlow

[Paper-WorkFlow](skills/69-Paper-WorkFlow/)（合集 69）是 AERS 的元编排器，负责将上述九个阶段的 skill 串联为可续跑的端到端流程。以如下自然语言指令为例：

> “开一个新论文项目：空气污染与中国劳动力市场，CS 设计 + 省级面板”

编排器依次调用：

1. [00 StatsPAI](skills/00-Full-empirical-analysis-skill_StatsPAI/)：以 `sp.callaway_santanna(...)` 给出 CS-DID 估计草案，并写出估计方程与识别假设；
2. [33 claude-scholar](skills/33-Galaxy-Dawn-claude-scholar/)：整理变量定义、候选数据源与相关文献；
3. [00 StatsPAI](skills/00-Full-empirical-analysis-skill_StatsPAI/)：运行 `sp.feols(...)` 与 `sp.honest_did(...)`；
4. [41 sewage-econometrics-check](skills/41-sticerd-eee-sewage-econometrics-check/)：执行 10 项复现包审计与稳健性检查；
5. [00 StatsPAI](skills/00-Full-empirical-analysis-skill_StatsPAI/) 与 [07 AI-Research-SKILLs](skills/07-Orchestra-Research-AI-Research-SKILLs/)：生成表 1–5 及期刊级图形；
6. [38 academic-proofreader](skills/38-peternka-academic-proofreader/)：通读全文，并标注审稿人可能质疑之处；
7. [56 econ-writing-skill](skills/56-hanlulong-econ-writing-skill/) 起草初稿，再由 [48 de-AIGC-skills](skills/48-de-AIGC-skills/) 与 [45 deslop](skills/45-stephenturner-skill-deslop/) 进行 AI 写作痕迹检查。

各阶段产物均写入磁盘，流程具有幂等性；研究者可在任一阶段接手修改，再由流程继续执行后续阶段。

### 4.3 自研合集

以下 8 个合集由 Stanford REAP × StatsPAI 团队开发，构成上述流程的主干：

| 合集 | 在流程中的作用 |
|:--|:--|
| [00 StatsPAI](skills/00-Full-empirical-analysis-skill_StatsPAI/) | Agent 原生的因果推断引擎：2,000 余个函数，`sp.causal(...)` 跑 DID、RD、IV、SCM、DML 与匹配；研究协议（`statspai protocol`）记下每个估计，事后能查它做了什么 |
| [00.1 Full Empirical · Python](skills/00.1-Full-empirical-analysis-skill_Python/) | 显式 Python 技术栈（pandas、statsmodels、linearmodels、pyfixest） |
| [00.2 Full Empirical · Stata](skills/00.2-Full-empirical-analysis-skill_Stata/) | 显式 Stata 技术栈（reghdfe、ivreg2、csdid、sdid、rdrobust） |
| [00.3 Full Empirical · R](skills/00.3-Full-empirical-analysis-skill_R/) | 显式 R 技术栈（tidyverse、fixest、did、HonestDiD），以 Quarto 渲染 |
| [48 de-AIGC-skills](skills/48-de-AIGC-skills/) | 中英双语学术写作去 AI 腔修订与文件溯源检查（隐藏字符、C2PA 与 docx 元数据），数字与引用一个不丢。用于改进写作，不用于隐瞒 AI 的使用，请按学校和期刊规定披露。2026 年 10 月参照 GitHub 星数前十的同类 skill 修订：英文 30 类、中文 28 类模式，提供仅诊断、编辑、作者重述三种模式，并以 `aigc_audit.py` 进行保真核对 |
| [50 AER-skills](skills/50-brycewang-aer-skills/) | 经济学 Top-5 期刊投稿套件：识别、稳健性与审稿回复 |
| [69 Paper-WorkFlow](skills/69-Paper-WorkFlow/) | 元编排器，将九个阶段串联为端到端流程 |
| [75 identification-strategy](skills/75-brycewang-identification-strategy/) | 估计之前的识别策略关口：筛选 15 种研究设计，并用一条命令（`audit.py`）检查数据文件是否与计划的设计相矛盾，如前趋势、断点操纵、同期政策、样本流失；每个问题附可行与无效的补救办法。盲评成绩（含不及同类之处）见 [`EVALUATION.md`](skills/75-brycewang-identification-strategy/EVALUATION.md) |

上述合集的行为已由已知答案约束，并经反复运行验证（19 项数值基准与 42 个行为评测场景，详见 [`docs/CONTENT_ZH.md`](docs/CONTENT_ZH.md#你究竟得到什么精确数字)）。关于各 skill 的具体用法，参见该文档中「按用途分组」与「旗舰流水线」两节。

---

## 5. 合集目录

本库共收录 **79 个合集、1,152 个 skill**，编号 `00`–`75` 连续，全部内容均收录于本仓库，并由 [`catalog/skills.json`](catalog/skills.json) 跟踪。

- **标记：** † 表示 Stanford REAP × StatsPAI 团队自研的合集；其余为经筛选与安全审计的社区作品。
- **链接：** 点击编号或合集名打开对应目录；点击「说明」列的 → 跳转至 [`docs/CONTENT_ZH.md`](docs/CONTENT_ZH.md) 中该合集的完整描述。
- **来源与致谢：** 「来源」列链接至上游原始仓库（`owner/repo`）。本仓库中的社区合集均为上游快照，请前往原仓库加星、提交 issue 并查阅其许可证。许可证与来源置信度的完整审计见 [`docs/LICENSE_AUDIT.md`](docs/LICENSE_AUDIT.md)，机器可读版本见 [`catalog/provenance.json`](catalog/provenance.json)。

| 编号 | 合集 | 简介 | 说明 | 来源 |
|--:|:--|:--|:--|:--|
| [00](skills/00-Full-empirical-analysis-skill_StatsPAI/) † | **StatsPAI** | 因果推断引擎：面向智能体的 Python DSL，`sp.causal(...)` 单次调用完成 DID / RD / IV / SCM / DML 分析（2,000 余个函数） | [→](docs/CONTENT_ZH.md#skill-00) | [brycewang-stanford/StatsPAI](https://github.com/brycewang-stanford/StatsPAI) |
| [00.1](skills/00.1-Full-empirical-analysis-skill_Python/) † | **Full Empirical · Python** | 显式栈：`pandas` · `statsmodels` · `linearmodels` · `pyfixest` | [→](docs/CONTENT_ZH.md#skill-00-1) | [本仓库](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| [00.2](skills/00.2-Full-empirical-analysis-skill_Stata/) † | **Full Empirical · Stata** | `reghdfe` · `ivreg2` · `csdid` · `sdid` · `rdrobust` 复现包 | [→](docs/CONTENT_ZH.md#skill-00-2) | [本仓库](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| [00.3](skills/00.3-Full-empirical-analysis-skill_R/) † | **Full Empirical · R** | tidyverse · `fixest` · `did` · `HonestDiD` + Quarto 渲染 | [→](docs/CONTENT_ZH.md#skill-00-3) | [本仓库](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| [01](skills/01-lishix520-academic-paper-skills/) | academic-paper-skills | 大纲 → 手稿写作 + 7 维审稿人模拟 | [→](docs/CONTENT_ZH.md#skill-01) | [lishix520/academic-paper-skills](https://github.com/lishix520/academic-paper-skills) |
| [02](skills/02-luwill-research-skills/) | research-skills | 医学影像综述、提案、论文转幻灯片 | [→](docs/CONTENT_ZH.md#skill-02) | [luwill/research-skills](https://github.com/luwill/research-skills) |
| [03](skills/03-K-Dense-AI-claude-scientific-skills/) | scientific-skills | 假设生成 + 28 个科学数据库 | [→](docs/CONTENT_ZH.md#skill-03) | [K-Dense-AI/claude-scientific-skills](https://github.com/K-Dense-AI/claude-scientific-skills) |
| [04](skills/04-K-Dense-AI-claude-scientific-writer/) | scientific-writer | 引用管理 + 科学写作 | [→](docs/CONTENT_ZH.md#skill-04) | [K-Dense-AI/claude-scientific-writer](https://github.com/K-Dense-AI/claude-scientific-writer) |
| [05](skills/05-kthorn-research-superpower/) | research-superpower | 系统化检索、筛选与引文溯源 | [→](docs/CONTENT_ZH.md#skill-05) | [kthorn/research-superpower](https://github.com/kthorn/research-superpower) |
| [06](skills/06-fuhaoda-stats-paper-writing/) | stats-paper-writing | 端到端 LaTeX 统计论文写作 | [→](docs/CONTENT_ZH.md#skill-06) | [fuhaoda/stats-paper-writing-agent-skills](https://github.com/fuhaoda/stats-paper-writing-agent-skills) |
| [07](skills/07-Orchestra-Research-AI-Research-SKILLs/) | AI-Research-SKILLs | 发表级 ML 图表、LaTeX、引文核验 | [→](docs/CONTENT_ZH.md#skill-07) | [Orchestra-Research/AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-Research-SKILLs) |
| [08](skills/08-ndpvt-web-latex-document-skill/) | latex-document-skill | 创建 / 编译任意 LaTeX 文档为 PDF | [→](docs/CONTENT_ZH.md#skill-08) | [ndpvt-web/latex-document-skill](https://github.com/ndpvt-web/latex-document-skill) |
| [09](skills/09-meleantonio-awesome-econ-ai-stuff/) | awesome-econ-ai | Python 面板数据分析（`linearmodels`） | [→](docs/CONTENT_ZH.md#skill-09) | [meleantonio/awesome-econ-ai-stuff](https://github.com/meleantonio/awesome-econ-ai-stuff) |
| [10](skills/10-Jill0099-causal-inference-mixtape/) | causal-inference-mixtape | DID / IV / RDD / SCM 模板（Cunningham） | [→](docs/CONTENT_ZH.md#skill-10) | [Jill0099/causal-inference-mixtape](https://github.com/Jill0099/causal-inference-mixtape) |
| [11](skills/11-James-Traina-compound-science/) | compound-science | 面向定量社会科学的贝叶斯估计 | [→](docs/CONTENT_ZH.md#skill-11) | [James-Traina/compound-science](https://github.com/James-Traina/compound-science) |
| [12](skills/12-pedrohcgs-claude-code-my-workflow/) | claude-code-my-workflow | 提交 → PR → 合并的研究工作流（Emory） | [→](docs/CONTENT_ZH.md#skill-12) | [pedrohcgs/claude-code-my-workflow](https://github.com/pedrohcgs/claude-code-my-workflow) |
| [13](skills/13-scunning1975-MixtapeTools/) | MixtapeTools | Cunningham 的因果推断工具集与讲义 | [→](docs/CONTENT_ZH.md#skill-13) | [scunning1975/MixtapeTools](https://github.com/scunning1975/MixtapeTools) |
| [14](skills/14-luischanci-claude-code-research-starter/) | research-starter | R 中的 IV / DiD / RDD，含完整诊断 | [→](docs/CONTENT_ZH.md#skill-14) | [luischanci/claude-code-research-starter](https://github.com/luischanci/claude-code-research-starter) |
| [15](skills/15-Felpix-Studios-social-science-research/) | social-science-research | R 或 Python 端到端数据分析 | [→](docs/CONTENT_ZH.md#skill-15) | [Felpix-Studios/social-science-research](https://github.com/Felpix-Studios/social-science-research) |
| [16](skills/16-hsantanna88-clo-author/) | clo-author | 多代理数据分析（R / Stata / Python） | [→](docs/CONTENT_ZH.md#skill-16) | [hsantanna88/clo-author](https://github.com/hsantanna88/clo-author) |
| [17](skills/17-DAAF-Contribution-Community-daaf/) | DAAF | 安全意识代理框架（32 条 deny rule） | [→](docs/CONTENT_ZH.md#skill-17) | [DAAF-Contribution-Community/daaf](https://github.com/DAAF-Contribution-Community/daaf) |
| [18](skills/18-jusi-aalto-stata-accounting-research/) | stata-accounting | 来自 126 篇 *JAR* 论文的实测 Stata 范式 | [→](docs/CONTENT_ZH.md#skill-18) | [jusi-aalto/stata-accounting-research](https://github.com/jusi-aalto/stata-accounting-research) |
| [19](skills/19-CuellarC05-vera-economic-intelligence/) | vera-economic-intelligence | 经济情报 / 政策研究情报工作流 | [→](docs/CONTENT_ZH.md#skill-19) | [CuellarC05/vera-economic-intelligence](https://github.com/CuellarC05/vera-economic-intelligence) |
| [20](skills/20-wenddymacro-python-econ-skill/) | python-econ-skill | DSGE / HANK 与定量经济计算 | [→](docs/CONTENT_ZH.md#skill-20) | [wenddymacro/python-econ-skill](https://github.com/wenddymacro/python-econ-skill) |
| [21](skills/21-claesbackman-AI-research-feedback/) | AI-research-feedback | 用 AI 同行评审生成结构化反馈 | [→](docs/CONTENT_ZH.md#skill-21) | [claesbackman/AI-research-feedback](https://github.com/claesbackman/AI-research-feedback) |
| [22](skills/22-christopherkenny-skills/) | christopherkenny-skills | 面向 Quarto（`.qmd`）的 APSA 风格检查器 | [→](docs/CONTENT_ZH.md#skill-22) | [christopherkenny/skills](https://github.com/christopherkenny/skills) |
| [23](skills/23-Learning-Bayesian-Statistics-baygent-skills/) | baygent | 带护栏的 PyMC / Arviz 贝叶斯工作流 | [→](docs/CONTENT_ZH.md#skill-23) | [Learning-Bayesian-Statistics/baygent-skills](https://github.com/Learning-Bayesian-Statistics/baygent-skills) |
| [24](skills/24-Imbad0202-academic-research-skills/) | academic-research-skills | 5 审稿人多视角论文评审 | [→](docs/CONTENT_ZH.md#skill-24) | [Imbad0202/academic-research-skills](https://github.com/Imbad0202/academic-research-skills) |
| [25](skills/25-HosungYou-Diverga/) | Diverga | 研究问题精炼器（抗模式坍缩） | [→](docs/CONTENT_ZH.md#skill-25) | [HosungYou/Diverga](https://github.com/HosungYou/Diverga) |
| [26](skills/26-Data-Wise-scholar/) | scholar | 统计算法设计与文档 | [→](docs/CONTENT_ZH.md#skill-26) | [Data-Wise/claude-plugins](https://github.com/Data-Wise/claude-plugins) |
| [27](skills/27-dariia-m-my_claude_skills/) | my_claude_skills | 经济学摘要写作指南 | [→](docs/CONTENT_ZH.md#skill-27) | [dariia-m/my_claude_skills](https://github.com/dariia-m/my_claude_skills) |
| [28](skills/28-maxwell2732-paper-replicate-agent-demo/) | paper-replicate-agent | 论文复现代理演示 | [→](docs/CONTENT_ZH.md#skill-28) | [maxwell2732/paper-replicate-agent-demo](https://github.com/maxwell2732/paper-replicate-agent-demo) |
| [29](skills/29-quarcs-lab-project20XXy/) | project20XXy | 可复现手稿 + notebook 项目 | [→](docs/CONTENT_ZH.md#skill-29) | [quarcs-lab/project20XXy](https://github.com/quarcs-lab/project20XXy) |
| [30](skills/30-zirui-song-claude-skills/) | zirui-song-claude-skills | Zirui Song 的研究辅助 Claude 技能集 | [→](docs/CONTENT_ZH.md#skill-30) | [zirui-song/claude-skills](https://github.com/zirui-song/claude-skills) |
| [31](skills/31-thalysandratos-claude-code-skills/) | claude-code-skills | Python 面板数据分析 | [→](docs/CONTENT_ZH.md#skill-31) | [thalysandratos/claude-code-skills](https://github.com/thalysandratos/claude-code-skills) |
| [32](skills/32-dylantmoore-stata-skill/) | stata-skill | 高性能 Stata C/C++ 插件 | [→](docs/CONTENT_ZH.md#skill-32) | [dylantmoore/stata-skill](https://github.com/dylantmoore/stata-skill) |
| [33](skills/33-Galaxy-Dawn-claude-scholar/) | claude-scholar | 研究全生命周期：选题 → 综述 → 实验 → 审稿回复 | [→](docs/CONTENT_ZH.md#skill-33) | [Galaxy-Dawn/claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar) |
| [34](skills/34-andrehuang-research-companion/) | research-companion | 头脑风暴、评估并决策研究方向 | [→](docs/CONTENT_ZH.md#skill-34) | [andrehuang/research-companion](https://github.com/andrehuang/research-companion) |
| [35](skills/35-bahayonghang-academic-writing-skills/) | academic-writing-skills | 面向投稿场所的工业 AI 文献研究 | [→](docs/CONTENT_ZH.md#skill-35) | [bahayonghang/academic-writing-skills](https://github.com/bahayonghang/academic-writing-skills) |
| [36](skills/36-taoyunudt-literature-review-skill/) | literature-review-skill | 完整文献综述工作流（中文） | [→](docs/CONTENT_ZH.md#skill-36) | [taoyunudt/literature-review-skill](https://github.com/taoyunudt/literature-review-skill) |
| [37](skills/37-IlanStrauss-ai-skills/) | IlanStrauss-ai-skills | Ilan Strauss 经济学研究 AI 工作流 | [→](docs/CONTENT_ZH.md#skill-37) | [IlanStrauss/ai-skills](https://github.com/IlanStrauss/ai-skills) |
| [38](skills/38-peternka-academic-proofreader/) | academic-proofreader | 学术校对 | [→](docs/CONTENT_ZH.md#skill-38) | [peternka/academic_proofreader](https://github.com/peternka/academic_proofreader) |
| [39](skills/39-vincentarelbundock-marginaleffects/) | marginaleffects | 预测、斜率与比较（R / Python） | [→](docs/CONTENT_ZH.md#skill-39) | [vincentarelbundock/marginaleffects](https://github.com/vincentarelbundock/marginaleffects) |
| [40](skills/40-py-econometrics-pyfixest/) | pyfixest | Python 中的快速固定效应估计 | [→](docs/CONTENT_ZH.md#skill-40) | [py-econometrics/pyfixest](https://github.com/py-econometrics/pyfixest) |
| [41](skills/41-sticerd-eee-sewage-econometrics-check/) | sewage-econometrics-check | 10 项复现包审计 | [→](docs/CONTENT_ZH.md#skill-41) | [sticerd-eee/sewage](https://github.com/sticerd-eee/sewage) |
| [42](skills/42-wanshuiyin-ARIS/) | ARIS | 自主「research-in-sleep」代理，端到端 | [→](docs/CONTENT_ZH.md#skill-42) | [wanshuiyin/Auto-claude-code-research-in-sleep](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) |
| [43](skills/43-wentorai-research-plugins/) | research-plugins | 478 个研究插件：数据可视化、领域、基础设施 | [→](docs/CONTENT_ZH.md#skill-43) | [wentorai/research-plugins](https://github.com/wentorai/research-plugins) |
| [44](skills/44-matsuikentaro1-humanizer_academic/) | humanizer_academic | 去除医学与学术手稿中的 AI 写作痕迹（34 类模式） | [→](docs/CONTENT_ZH.md#skill-44) | [matsuikentaro1/humanizer_academic](https://github.com/matsuikentaro1/humanizer_academic) |
| [45](skills/45-stephenturner-skill-deslop/) | deslop | 去除 AI 写作痕迹（5 维评分） | [→](docs/CONTENT_ZH.md#skill-45) | [stephenturner/skill-deslop](https://github.com/stephenturner/skill-deslop) |
| [46](skills/46-hardikpandya-stop-slop/) | stop-slop | 三层 AI 痕迹检测与改写 | [→](docs/CONTENT_ZH.md#skill-46) | [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) |
| [47](skills/47-conorbronsdon-avoid-ai-writing/) | avoid-ai-writing | 审计、改写、二次审计 AI 写作痕迹（保留记录） | [→](docs/CONTENT_ZH.md#skill-47) | [conorbronsdon/avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing) |
| [48](skills/48-de-AIGC-skills/) † | **de-AIGC-skills** | 中英双语学术写作去 AI 腔修订与文件溯源检查（隐藏字符、C2PA、docx 元数据） | [→](docs/CONTENT_ZH.md#skill-48) | [本仓库](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| [49](skills/49-voidborne-d-humanize-chinese/) | humanize-chinese | 检测并改写 AI 生成的中文文本 | [→](docs/CONTENT_ZH.md#skill-49) | [swaylq/humanize-chinese](https://github.com/swaylq/humanize-chinese) |
| [50](skills/50-brycewang-aer-skills/) † | **AER-skills** | Top-5 经济学投稿套件：识别 → 稳健性 → R&R | [→](docs/CONTENT_ZH.md#skill-50) | [brycewang-stanford/AER-skills](https://github.com/brycewang-stanford/AER-skills) |
| [51](skills/51-pymc-labs-CausalPy/) | CausalPy | 贝叶斯准实验（PyMC Labs） | [→](docs/CONTENT_ZH.md#skill-51) | [pymc-labs/CausalPy](https://github.com/pymc-labs/CausalPy) |
| [52](skills/52-keemanxp-slr-prisma/) | slr-prisma | 系统文献综述，PRISMA 2020 | [→](docs/CONTENT_ZH.md#skill-52) | [keemanxp/slr-prisma](https://github.com/keemanxp/slr-prisma) |
| [53](skills/53-keemanxp-thematic-analysis-skill/) | thematic-analysis | Braun & Clarke 六阶段定性主题分析 | [→](docs/CONTENT_ZH.md#skill-53) | [keemanxp/thematic-analysis-skill](https://github.com/keemanxp/thematic-analysis-skill) |
| [54](skills/54-scdenney-open-science-skills/) | open-science-skills | 引用一致性、DOI 与论据支撑审计 | [→](docs/CONTENT_ZH.md#skill-54) | [scdenney/open-science-skills](https://github.com/scdenney/open-science-skills) |
| [55](skills/55-ab604-claude-code-r-skills/) | r-skills | R 中用 `brms` 做贝叶斯推断 | [→](docs/CONTENT_ZH.md#skill-55) | [ab604/claude-code-r-skills](https://github.com/ab604/claude-code-r-skills) |
| [56](skills/56-hanlulong-econ-writing-skill/) | econ-writing-skill | 综合 50+ 顶级指南的经济学写作 | [→](docs/CONTENT_ZH.md#skill-56) | [hanlulong/econ-writing-skill](https://github.com/hanlulong/econ-writing-skill) |
| [57](skills/57-dgunning-edgartools/) | edgartools | 查询与分析 SEC 文件 | [→](docs/CONTENT_ZH.md#skill-57) | [dgunning/edgartools](https://github.com/dgunning/edgartools) |
| [58](skills/58-charlescoverdale-econstack/) | econstack | 政策简报（UK GES / AU Treasury） | [→](docs/CONTENT_ZH.md#skill-58) | [charlescoverdale/econstack](https://github.com/charlescoverdale/econstack) |
| [59](skills/59-shiquda-openalex-skill/) | openalex-skill | 通过 OpenAlex 查询 2.4 亿+ 学术作品 | [→](docs/CONTENT_ZH.md#skill-59) | [shiquda/openalex-skill](https://github.com/shiquda/openalex-skill) |
| [60](skills/60-regisely-superpapers/) | superpapers | 综合性实证研究支持套件 | [→](docs/CONTENT_ZH.md#skill-60) | [regisely/superpapers](https://github.com/regisely/superpapers) |
| [61](skills/61-phdemotions-research-methods/) | research-methods | 与预注册匹配的验证性检验 | [→](docs/CONTENT_ZH.md#skill-61) | [phdemotions/research-methods](https://github.com/phdemotions/research-methods) |
| [62](skills/62-PHY041-claude-skill-citation-checker/) | citation-checker | 对照 CrossRef / S2 / OpenAlex 核验引用 | [→](docs/CONTENT_ZH.md#skill-62) | [PHY041/claude-skill-citation-checker](https://github.com/PHY041/claude-skill-citation-checker) |
| [63](skills/63-tondevrel-scientific-agent-skills/) | scientific-agent-skills | DoWhy 识别–估计–反驳框架 | [→](docs/CONTENT_ZH.md#skill-63) | [tondevrel/scientific-agent-skills](https://github.com/tondevrel/scientific-agent-skills) |
| [64](skills/64-tmonk-mcp-stata/) | mcp-stata | 20 个 Stata 因果推断与复现 skill | [→](docs/CONTENT_ZH.md#skill-64) | [tmonk/mcp-stata](https://github.com/tmonk/mcp-stata) |
| [65](skills/65-game-theory-paper-writer/) | game-theory-paper-writer | 生成并压力测试博弈论论文 | [→](docs/CONTENT_ZH.md#skill-65) | [本仓库 PR #17](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/pull/17) |
| [66](skills/66-zheng-siyao-empirical-research-skills/) | empirical-research-skills | 面向大型面板的 R 性能优化 | [→](docs/CONTENT_ZH.md#skill-66) | [SiyaoZheng/ai4ss-skills](https://github.com/SiyaoZheng/ai4ss-skills) |
| [67](skills/67-econfin-workflow-toolkit/) | econfin-workflow-toolkit | 中国公司金融实证工作流，从提案到论文 | [→](docs/CONTENT_ZH.md#skill-67) | [本仓库 PR #22](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/pull/22) |
| [68](skills/68-research-productivity-skills/) | research-productivity-skills | 论文检索、SSRN、DOI 查询、下载 | [→](docs/CONTENT_ZH.md#skill-68) | [本仓库 PR #21](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/pull/21) |
| [69](skills/69-Paper-WorkFlow/) † | **Paper-WorkFlow** | 元编排器，串联社会科学论文的完整研究流程 | [→](docs/CONTENT_ZH.md#skill-69) | [brycewang-stanford/Paper-WorkFlow](https://github.com/brycewang-stanford/Paper-WorkFlow) |
| [70](skills/70-ssci-polish/) | ssci-polish | SSCI / SCI 英文论文语言润色（语法、可读性、学术语气） | [→](docs/CONTENT_ZH.md#skill-70) | [本仓库](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| [71](skills/71-brycewang-lit-review-agent-tools/) † | **lit-review-agent-tools** | 文献综述工具的选型、安装与运行（MinerU / PaperQA2 / ASReview / STORM / MCP 服务器） | [→](docs/CONTENT_ZH.md#skill-71) | [brycewang-stanford/lit-review-agent-tools](https://github.com/brycewang-stanford/lit-review-agent-tools) |
| [72](skills/72-kaggle-research/) † | **Kaggle Research** | 通过官方 CLI 安全检索 Kaggle 资源、限界下载公开数据并保留审计证据 | [→](docs/CONTENT_ZH.md#skill-72) | [本仓库](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| [73](skills/73-brycewang-p-hacking-skills/) † | **p-hacking-skills** | 在真实效应为零的数据上记录规格搜索过程，给出搜索校正后的 p 值、p 曲线检验与预注册防护（用于教学与审计） | [→](docs/CONTENT_ZH.md#skill-73) | [brycewang-stanford/p-hacking-skills](https://github.com/brycewang-stanford/p-hacking-skills) |
| [74](skills/74-brycewang-spss-amos-sem/) † | **spss-amos-sem** | 问卷数据结构方程全流程（SPSS + AMOS）：清洗、信度、EFA、CFA（CR / AVE / HTMT）、结构模型、bootstrap 中介、多群组、PROCESS；自动生成 SPSS 语法、AMOS 程序与中文三线表 | [→](docs/CONTENT_ZH.md#skill-74) | [本仓库](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| [75](skills/75-brycewang-identification-strategy/) † | **identification-strategy** | 估计之前先选定因果识别策略：从处理的分配方式出发筛选 15 种研究设计，用 `audit.py` 逐列检查数据是否与计划的设计相矛盾并给出补救办法，返回设计卡；没有设计成立时明确回答「不可识别」 | [→](docs/CONTENT_ZH.md#skill-75) | [本仓库](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |

> 包含主题分类与统计信息的同一张表见 [`docs/CONTENT_ZH.md`](docs/CONTENT_ZH.md) 中带 `#skill-NN` 锚点的部分。

---

## 6. 文档结构与维护

中文文档分两级维护：

- **本文件（README.md，GitHub 默认入口）**：概述、质量保证、安装、研究流程与 79 个合集的总表。
- **[`docs/CONTENT_ZH.md`](docs/CONTENT_ZH.md)（扩展正文）**：每个合集的完整描述（`#skill-NN` 锚点）、按用途分组、精确数字、2 分钟自行验证、三层信任、旗舰流水线详解，以及贡献与引用说明。
- **其他语言版本**：[`README-en.md`](README-en.md) · [`README-zh-TW.md`](README-zh-TW.md) · [`README-ja.md`](README-ja.md) · [`README-ko.md`](README-ko.md)

> [!NOTE]
> **维护规则：** 修改合集总表时，须同步更新本文件与 CONTENT_ZH.md 中的锚点表；修改合集详情、分组或数字时，只需修改 [`docs/CONTENT_ZH.md`](docs/CONTENT_ZH.md)。统计数字（合集数与 skill 数）以 [`catalog/skills.json`](catalog/skills.json) 为准，由 `make validate` 中的 readme-stats 检查器校验。
>
> **贡献者：** 提交前请在本地运行完整检查 `make check`（catalog 校验、链接检查、单元测试、eval-harness 与 benchmark）。详见 [`CONTRIBUTING.md`](CONTRIBUTING.md)。
>
> **旧版归档：** [`README-zh-CN.md`](README-zh-CN.md) 已弃用，仅作为向后兼容的重定向页面保留。

---

## 7. 项目历程

自 2026 年 4 月首次发布以来的主要里程碑如下（完整记录见 [Commits](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/commits/main) 与 [`CHANGELOG.md`](CHANGELOG.md)）：

```mermaid
---
config:
  gitGraph:
    rotateCommitLabel: false
---
gitGraph TB:
   commit id: "2026-04 首次发布"
   branch community
   commit id: "2026-05 首个社区 PR"
   checkout main
   merge community
   commit id: "2026-05 更名 AERS"
   commit id: "2026-06 插件市场"
   commit id: "2026-06 全库路由器"
   commit id: "2026-07 首个 tag" tag: "v2026.07"
   branch kaggle
   commit id: "2026-07 Kaggle 集成"
   checkout main
   merge kaggle
   commit id: "2026-08 de-AIGC 双语"
   commit id: "2026-08 来源链接全覆盖"
   branch evidence
   commit id: "2026-08 aers-score CLI"
   commit id: "2026-08 外部成绩单"
   checkout main
   merge evidence
   commit id: "2026-08 结构估计 = 方法族 18"
   commit id: "2026-08 NSW 基准从引用变推导"
   commit id: "2026-09 数据 → Word 全稿路线"
   commit id: "2026-09 de-AIGC 溯源检查层"
   commit id: "2026-09 分层检索 + 路由评测"
   commit id: "2026-09 StatsPAI 置顶"
   branch phacking
   commit id: "2026-09 p-hacking 体检室（合集 73）"
   checkout main
   merge phacking
   commit id: "2026-10 de-AIGC 对标前十 humanizer"
   commit id: "2026-12 识别策略与数据审计（合集 75）"
```

<div align="center">

<a href="https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/stargazers">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="images/star-history-dark.svg" />
   <source media="(prefers-color-scheme: light)" srcset="images/star-history.svg" />
   <img alt="Star History Chart" src="images/star-history.svg" width="600" />
 </picture>
</a>

<sub>Star 数量增长曲线（非提交数），由 <a href="scripts/build-star-history.py"><code>scripts/build-star-history.py</code></a> 根据 GitHub API 生成并提交入库</sub>

</div>

---

## 8. 引用

如果 AERS 对您的研究有所帮助，请按 [`CITATION.cff`](CITATION.cff) 引用本项目：

```bibtex
@software{wang_aers_2026,
  author  = {Wang, Bryce},
  title   = {{Auto-Empirical Research Skills (AERS)}},
  year    = {2026},
  url     = {https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills},
  license = {CC-BY-SA-4.0}
}
```

本项目采用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 许可协议。收录的社区合集保留其各自的许可证，详见 [`docs/LICENSE_AUDIT.md`](docs/LICENSE_AUDIT.md)。

---

<div align="center">

AI 是研究的放大器，而非替代品：它承担耗时的重复性工作，核心的研究判断仍由研究者作出。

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
      <a href="https://copaper.ai"><img src="images/copaper-qrcode.png" alt="扫码访问 copaper.ai" width="180" /></a><br/>
      <strong>访问 <a href="https://copaper.ai">copaper.ai</a></strong>
    </td>
    <td align="center">
      <img src="images/copaper-wechat.jpg" alt="CoPaper.AI 公众号" width="180" /><br/>
      <strong>公众号「CoPaper.AI」</strong>
    </td>
  </tr>
</table>

CoPaper.AI 内置 20 个方法论 skill，可从数据生成可复现的实证初稿；其计算引擎为 <a href="https://github.com/brycewang-stanford/StatsPAI"><strong>StatsPAI</strong></a>（2,000 余个函数，MIT 开源）。

</div>

<!-- BEGIN statspai-ecosystem (generated from brycewang-stanford/ecosystem.json) -->

## StatsPAI ecosystem

- **Library.** [StatsPAI](https://github.com/brycewang-stanford/StatsPAI) (causal inference and econometrics in Python, checked against R and Stata)
- **Tools and evidence.** [stata-code](https://github.com/brycewang-stanford/stata-code) (lets coding agents, Jupyter and VS Code drive Stata) · [statspai-book](https://github.com/brycewang-stanford/statspai-book) (Causal Inference with AI Agents, a free online book in English and Chinese) · [awesome-econometric-books-with-code](https://github.com/brycewang-stanford/awesome-econometric-books-with-code) (econometrics textbooks redone in Python and checked against Stata, number by number) · [p-hacking-lab](https://github.com/brycewang-stanford/p-hacking-lab) (measures specification search by coding agents)
- **Skills and workflows.** [Auto-Empirical-Research-Skills](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) (agent skills for empirical research) · [Awesome-Journal-Skills](https://github.com/brycewang-stanford/Awesome-Journal-Skills) (journal-specific skill packs) · [Free-Research-Crew](https://github.com/brycewang-stanford/Free-Research-Crew) (a crew of RA agents, you stay the PI) · [Paper-WorkFlow](https://github.com/brycewang-stanford/Paper-WorkFlow) (staged workflow from idea to draft)

<!-- END statspai-ecosystem -->
