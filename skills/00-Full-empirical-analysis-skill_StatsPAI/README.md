# statspai-analysis (StatsPAI)

**English** · [中文](#中文)

This folder is the `statspai-analysis` skill: it teaches an agent to run causal
inference and econometrics in Python with
[StatsPAI](https://github.com/brycewang-stanford/StatsPAI) (`import statspai as sp`).
It covers DiD, IV, RD, synthetic control, fixed effects, matching, DML, causal
forests, epidemiology, decomposition, and tables for Word, Excel and LaTeX.

`SKILL.md` holds the routing table and the hard rules. The agent opens a file in
`references/` only when the request needs it.

## Install

| You use | Do this |
|---|---|
| Claude Code, with checks before and after each estimate | `claude plugin marketplace add brycewang-stanford/Auto-Empirical-Research-Skills`, then `claude plugin install statspai@auto-empirical-research-skills` |
| Claude Code, skill only | `pip install -U statspai && statspai skill install` |
| Codex | `pip install -U statspai && statspai skill install --target ~/.agents/skills` |
| Another agent | Copy this folder into its skills directory as `statspai-analysis/` |

The plugin also needs `pip install -U statspai` in your project's Python environment.

## Check that it matches your version

```bash
statspai skill status      # is an installed copy older than the package?
statspai skill validate    # does every call in the skill exist in your StatsPAI?
```

## Where this copy comes from

Everything here except this README is mirrored from
[statspai-plugin](https://github.com/brycewang-stanford/statspai-plugin), which
follows each StatsPAI release. Report problems or send changes to the
[StatsPAI repository](https://github.com/brycewang-stanford/StatsPAI/issues).
Edits made here are overwritten by the next sync. License: MIT.

Earlier versions of this folder held `StatsPAI_skill`, a single 2,263-line file
written for StatsPAI 1.19.0. `statspai-analysis` replaces it. If you installed
the old one, delete it so that the two do not compete.

---

## 中文

本目录是 `statspai-analysis` skill，教智能体用
[StatsPAI](https://github.com/brycewang-stanford/StatsPAI)（`import statspai as sp`）做因果推断与计量分析，
覆盖 DID、IV、RD、合成控制、固定效应、匹配、DML、因果森林、流行病学、分解，以及 Word / Excel / LaTeX 表格导出。

`SKILL.md` 只放路由表和硬性规则，细节在 `references/`，智能体按需读取。

### 安装

| 使用环境 | 做法 |
|---|---|
| Claude Code，并在每次估计前后自动检查 | `claude plugin marketplace add brycewang-stanford/Auto-Empirical-Research-Skills`，再 `claude plugin install statspai@auto-empirical-research-skills` |
| Claude Code，只装 skill | `pip install -U statspai && statspai skill install` |
| Codex | `pip install -U statspai && statspai skill install --target ~/.agents/skills` |
| 其他智能体 | 把本目录复制到它的 skills 目录，命名为 `statspai-analysis/` |

使用插件时，项目的 Python 环境里也要先 `pip install -U statspai`。

### 检查版本是否一致

```bash
statspai skill status      # 已安装的副本是否落后于当前的包
statspai skill validate    # skill 里的每个调用在你的 StatsPAI 里是否都存在
```

### 来源

除本 README 外，内容都镜像自 [statspai-plugin](https://github.com/brycewang-stanford/statspai-plugin)，
它跟随 StatsPAI 的每次发布。问题和修改请提到
[StatsPAI 仓库](https://github.com/brycewang-stanford/StatsPAI/issues)，在这里改会被下次同步覆盖。许可证为 MIT。

本目录以前放的是 `StatsPAI_skill`，一个按 StatsPAI 1.19.0 写的 2,263 行单文件，现已由 `statspai-analysis` 取代。
装过旧版的，请删掉旧目录，以免两者同时触发。
