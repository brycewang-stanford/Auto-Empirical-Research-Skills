# Auto-Empirical Research Skills (AERS)

> ## 🔥 イチオシ · [StatsPAI](https://github.com/brycewang-stanford/StatsPAI) — Stata と R を置き換える Python ライブラリ、AI エージェントのために設計
>
> - 🔁 **Stata / R の代替**：`reghdfe`・`csdid`・`rdrobust`・`synth`・`fixest`・`did` などを `import statspai as sp` ひとつで置き換え（DID / RD / IV / SCM / DML / matching）
> - 🤖 **エージェントネイティブ**：構造化された結果オブジェクトと内蔵 MCP サーバーで、Claude や Codex などのエージェントが直接呼び出し・診断・監査・表作成まで実行
> - ⚡ **より高速**：Stata / R セッションの起動もライセンスも不要、純 Python パイプラインでエンドツーエンドに高速化
> - 🏛️ **同じチームが開発・保守**：StatsPAI は AERS と同じチーム（Stanford REAP）が開発・保守しており、両者は密に統合され、歩調を合わせて進化します
>
> 👉 **[github.com/brycewang-stanford/StatsPAI](https://github.com/brycewang-stanford/StatsPAI)** · `pip install statspai` · MIT ライセンス · ⭐ Star 歓迎

<div align="center">

**🌐 言語: [English](README-en.md) | [简体中文（デフォルト）](README.md) | [繁體中文](README-zh-TW.md) | 日本語 | [한국어](README-ko.md)**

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

  <strong>Stanford REAP × StatsPAI</strong> · 実証研究のための学術×産業 AI ツールキット<br/>
  <sub>スタンフォードの実証方法論チームが構築 — データクリーニングからトップジャーナル投稿までの全パイプライン</sub>

  <br/>
  <br/>

  <img src="images/aers-readme-cover-en.png" alt="Auto-Empirical Research Skills カバー" width="100%" />

  <br/>
</div>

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

## 最初に読む: リポジトリ全体は 1 つの AERS Router Skill

このリポジトリは、ルートディレクトリを Codex、CodeBuddy、Claude Code、または類似 IDE に 1 つの skill として取り込めます。ルートの [`SKILL.md`](SKILL.md) は `auto-empirical-research-skills` を登録し、79 コレクション・1,152 スキルを一度にコンテキストへ読み込むのではなく、実証研究タスクに合う vendored 子 skill へルーティングします。

- **リポジトリ全体を取り込む場合**: リポジトリルートを選び、[`agents/openai.yaml`](agents/openai.yaml) とルート [`SKILL.md`](SKILL.md) で 1 つの catalog router を登録します。agent は [`catalog/skills.json`](catalog/skills.json) または [`docs/SKILL_CATALOG.md`](docs/SKILL_CATALOG.md) を確認してから、選んだ子 skill だけを読みます。
- **単一 skill を取り込む場合**: IDE が「1 フォルダ = 1 skill」を期待するなら、対象の `SKILL.md` を直接含む子フォルダをコピーしてください。例: `skills/50-brycewang-aer-skills/skills/aer-workflow/`。IDE が明示的に再帰 discovery をサポートしない限り、ルート取り込みで 1,152 個の個別 skill が登録されるとは想定しないでください。
- **いちばん簡単なインストール**: クローンしたフォルダのローカルパスを agent（Claude Code / Codex / WorkBuddy）に渡し、[`INSTALL.md`](INSTALL.md) の方法 0 に従ってインストールするよう頼んでください。Codex のユーザー skill ディレクトリは `~/.agents/skills/`（旧バージョンは `~/.codex/skills/`）です。詳細は [`INSTALL.md`](INSTALL.md) の 2C を参照。
- **インストール詳細**: [`docs/INSTALL.md`](docs/INSTALL.md) を参照してください。デフォルト README は簡体中文の [`README.md`](README.md) で、英語版は [`README-en.md`](README-en.md) です。

---

## 全 79 スキルコレクション一覧

> **リポジトリを開けば、ライブラリ全体が見渡せます。** **79 コレクション · 1,152 スキル**のすべてに `00 → 75` の番号が付き、いずれも（外部リンクではなく）**本リポジトリに取り込み（vendored）**、[`catalog/skills.json`](catalog/skills.json) で追跡されています。**どの行をクリックしてもそのフォルダが開きます。** **⭐ = Stanford REAP × StatsPAI チームが構築したファーストパーティスキル**。それ以外はすべて精選・セキュリティ監査済みのコミュニティ成果です。
>
> **テーマ凡例 —** 🚀 全パイプライン & オーケストレーター · 🎯 因果推論 & 計量経済学 · 📚 文献 & 研究設計 · ✍️ 執筆・編集 & 脱 AIGC · 📑 引用・レプリケーション & 査読 · 🛠️ データ・ツール & インフラ
>
> **🙏 原作者へのリスペクト —** **「出典」列は元リポジトリ（`owner/repo`）に直接リンクしています。** ここに収録されたコミュニティコレクションは、いずれも**元リポジトリのスナップショット**です。スターや issue は元リポジトリへ、ライセンスも元リポジトリでご確認ください。ライセンスと出典信頼度の完全な監査は [`docs/LICENSE_AUDIT.md`](docs/LICENSE_AUDIT.md)、機械可読版は [`catalog/provenance.json`](catalog/provenance.json) にあります。

| # | コレクション | 何をするか | テーマ | スキル数 | 出典 |
|:--|:--|:--|:--:|--:|:--|
| ⭐ **00** | **[StatsPAI](skills/00-Full-empirical-analysis-skill_StatsPAI/)** 🔥 | Agent-native Python **DSL** — 一つの `sp.causal(...)` で DID/RD/IV/SCM/DML を実行 | 🚀 | 1 | [brycewang-stanford/StatsPAI](https://github.com/brycewang-stanford/StatsPAI) |
| ⭐ **00.1** | **[Full Empirical · Python](skills/00.1-Full-empirical-analysis-skill_Python/)** 📘 | 明示的スタック: `pandas` · `statsmodels` · `linearmodels` · `pyfixest` | 🚀 | 1 | [⭐ 本リポジトリ](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| ⭐ **00.2** | **[Full Empirical · Stata](skills/00.2-Full-empirical-analysis-skill_Stata/)** 📊 | `reghdfe` · `ivreg2` · `csdid` · `sdid` · `rdrobust` レプリケーションパック | 🚀 | 1 | [⭐ 本リポジトリ](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| ⭐ **00.3** | **[Full Empirical · R](skills/00.3-Full-empirical-analysis-skill_R/)** 📗 | tidyverse · `fixest` · `did` · `HonestDiD`、Quarto でレンダリング | 🚀 | 1 | [⭐ 本リポジトリ](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| **01** | [academic-paper-skills](skills/01-lishix520-academic-paper-skills/) | アウトライン → 原稿執筆 + 7 次元の査読者シミュレーション | ✍️ | 2 | [lishix520/academic-paper-skills](https://github.com/lishix520/academic-paper-skills) |
| **02** | [research-skills](skills/02-luwill-research-skills/) | 医用画像レビュー、研究提案、論文からスライド | 📚 | 3 | [luwill/research-skills](https://github.com/luwill/research-skills) |
| **03** | [scientific-skills](skills/03-K-Dense-AI-claude-scientific-skills/) | 仮説生成 + 28 の科学データベース | 📚 | 4 | [K-Dense-AI/claude-scientific-skills](https://github.com/K-Dense-AI/claude-scientific-skills) |
| **04** | [scientific-writer](skills/04-K-Dense-AI-claude-scientific-writer/) | 引用管理 + 科学的執筆 | ✍️ | 8 | [K-Dense-AI/claude-scientific-writer](https://github.com/K-Dense-AI/claude-scientific-writer) |
| **05** | [research-superpower](skills/05-kthorn-research-superpower/) | 体系的検索、スクリーニング & 引用トラバーサル | 📚 | 10 | [kthorn/research-superpower](https://github.com/kthorn/research-superpower) |
| **06** | [stats-paper-writing](skills/06-fuhaoda-stats-paper-writing/) | エンドツーエンドの LaTeX 統計論文執筆 | ✍️ | 1 | [fuhaoda/stats-paper-writing-agent-skills](https://github.com/fuhaoda/stats-paper-writing-agent-skills) |
| **07** | [AI-Research-SKILLs](skills/07-Orchestra-Research-AI-Research-SKILLs/) | 発表用 ML 図、LaTeX、引用検証 | 🛠️ | 3 | [Orchestra-Research/AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-Research-SKILLs) |
| **08** | [latex-document-skill](skills/08-ndpvt-web-latex-document-skill/) | 任意の LaTeX ドキュメントを作成 / コンパイルして PDF 化 | 🛠️ | 1 | [ndpvt-web/latex-document-skill](https://github.com/ndpvt-web/latex-document-skill) |
| **09** | [awesome-econ-ai](skills/09-meleantonio-awesome-econ-ai-stuff/) | Python のパネルデータ分析（`linearmodels`） | 🎯 | 17 | [meleantonio/awesome-econ-ai-stuff](https://github.com/meleantonio/awesome-econ-ai-stuff) |
| **10** | [causal-inference-mixtape](skills/10-Jill0099-causal-inference-mixtape/) | DID / IV / RDD / SCM テンプレート（Cunningham） | 🎯 | 1 | [Jill0099/causal-inference-mixtape](https://github.com/Jill0099/causal-inference-mixtape) |
| **11** | [compound-science](skills/11-James-Traina-compound-science/) | 定量社会科学のためのベイズ推定 | 🎯 | 20 | [James-Traina/compound-science](https://github.com/James-Traina/compound-science) |
| **12** | [claude-code-my-workflow](skills/12-pedrohcgs-claude-code-my-workflow/) | コミット → PR → マージの研究ワークフロー（Emory） | 🛠️ | 22 | [pedrohcgs/claude-code-my-workflow](https://github.com/pedrohcgs/claude-code-my-workflow) |
| **13** | [MixtapeTools](skills/13-scunning1975-MixtapeTools/) | Cunningham の因果推論ツールキット & スライド | 🎯 | 5 | [scunning1975/MixtapeTools](https://github.com/scunning1975/MixtapeTools) |
| **14** | [research-starter](skills/14-luischanci-claude-code-research-starter/) | R での IV / DiD / RDD（適切な診断付き） | 🎯 | 16 | [luischanci/claude-code-research-starter](https://github.com/luischanci/claude-code-research-starter) |
| **15** | [social-science-research](skills/15-Felpix-Studios-social-science-research/) | R または Python でのエンドツーエンドのデータ分析 | 🎯 | 12 | [Felpix-Studios/social-science-research](https://github.com/Felpix-Studios/social-science-research) |
| **16** | [clo-author](skills/16-hsantanna88-clo-author/) | マルチエージェントのデータ分析（R / Stata / Python） | 🎯 | 10 | [hsantanna88/clo-author](https://github.com/hsantanna88/clo-author) |
| **17** | [DAAF](skills/17-DAAF-Contribution-Community-daaf/) | セキュリティ意識の高いエージェントフレームワーク（32 のディナイルール） | 🛠️ | 35 | [DAAF-Contribution-Community/daaf](https://github.com/DAAF-Contribution-Community/daaf) |
| **18** | [stata-accounting](skills/18-jusi-aalto-stata-accounting-research/) | 126 本の *JAR* 論文から検証済みの Stata パターン | 🎯 | 1 | [jusi-aalto/stata-accounting-research](https://github.com/jusi-aalto/stata-accounting-research) |
| **19** | [vera-economic-intelligence](skills/19-CuellarC05-vera-economic-intelligence/) | 経済インテリジェンス／政策研究ワークフロー | 🎯 | 5 | [CuellarC05/vera-economic-intelligence](https://github.com/CuellarC05/vera-economic-intelligence) |
| **20** | [python-econ-skill](skills/20-wenddymacro-python-econ-skill/) | DSGE / HANK & 定量経済計算 | 🎯 | 1 | [wenddymacro/python-econ-skill](https://github.com/wenddymacro/python-econ-skill) |
| **21** | [AI-research-feedback](skills/21-claesbackman-AI-research-feedback/) | AI 査読で構造化フィードバックを生成 | 📑 | 5 | [claesbackman/AI-research-feedback](https://github.com/claesbackman/AI-research-feedback) |
| **22** | [christopherkenny-skills](skills/22-christopherkenny-skills/) | Quarto（`.qmd`）向けの APSA スタイルチェッカー | ✍️ | 11 | [christopherkenny/skills](https://github.com/christopherkenny/skills) |
| **23** | [baygent](skills/23-Learning-Bayesian-Statistics-baygent-skills/) | ガードレール付きの PyMC / ArviZ ベイズワークフロー | 🎯 | 2 | [Learning-Bayesian-Statistics/baygent-skills](https://github.com/Learning-Bayesian-Statistics/baygent-skills) |
| **24** | [academic-research-skills](skills/24-Imbad0202-academic-research-skills/) | 5 名の査読者による多視点論文レビュー | 📑 | 4 | [Imbad0202/academic-research-skills](https://github.com/Imbad0202/academic-research-skills) |
| **25** | [Diverga](skills/25-HosungYou-Diverga/) | 研究課題のリファイナー（モードコラプス対策） | 📚 | 34 | [HosungYou/Diverga](https://github.com/HosungYou/Diverga) |
| **26** | [scholar](skills/26-Data-Wise-scholar/) | 統計アルゴリズムの設計 & ドキュメント化 | 🎯 | 17 | [Data-Wise/claude-plugins](https://github.com/Data-Wise/claude-plugins) |
| **27** | [my_claude_skills](skills/27-dariia-m-my_claude_skills/) | 経済学アブストラクトの執筆ガイド | ✍️ | 6 | [dariia-m/my_claude_skills](https://github.com/dariia-m/my_claude_skills) |
| **28** | [paper-replicate-agent](skills/28-maxwell2732-paper-replicate-agent-demo/) | 論文レプリケーションエージェントのデモ | 📑 | 11 | [maxwell2732/paper-replicate-agent-demo](https://github.com/maxwell2732/paper-replicate-agent-demo) |
| **29** | [project20XXy](skills/29-quarcs-lab-project20XXy/) | 再現可能な原稿 + ノートブックプロジェクト | 📑 | 24 | [quarcs-lab/project20XXy](https://github.com/quarcs-lab/project20XXy) |
| **30** | [zirui-song-claude-skills](skills/30-zirui-song-claude-skills/) | Zirui Song の研究支援 Claude スキル集 | 🛠️ | 6 | [zirui-song/claude-skills](https://github.com/zirui-song/claude-skills) |
| **31** | [claude-code-skills](skills/31-thalysandratos-claude-code-skills/) | Python のパネルデータ分析 | 🎯 | 13 | [thalysandratos/claude-code-skills](https://github.com/thalysandratos/claude-code-skills) |
| **32** | [stata-skill](skills/32-dylantmoore-stata-skill/) | 高性能な Stata C/C++ プラグイン | 🛠️ | 3 | [dylantmoore/stata-skill](https://github.com/dylantmoore/stata-skill) |
| **33** | [claude-scholar](skills/33-Galaxy-Dawn-claude-scholar/) | 研究のフルライフサイクル: 構想 → レビュー → 実験 → 査読対応 | 🚀 | 47 | [Galaxy-Dawn/claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar) |
| **34** | [research-companion](skills/34-andrehuang-research-companion/) | 研究の方向性をブレインストーム・評価・決定 | 📚 | 1 | [andrehuang/research-companion](https://github.com/andrehuang/research-companion) |
| **35** | [academic-writing-skills](skills/35-bahayonghang-academic-writing-skills/) | ベニュー対応の産業 AI 文献研究 | 📚 | 5 | [bahayonghang/academic-writing-skills](https://github.com/bahayonghang/academic-writing-skills) |
| **36** | [literature-review-skill](skills/36-taoyunudt-literature-review-skill/) | 文献レビューの全ワークフロー（中国語） | 📚 | 1 | [taoyunudt/literature-review-skill](https://github.com/taoyunudt/literature-review-skill) |
| **37** | [IlanStrauss-ai-skills](skills/37-IlanStrauss-ai-skills/) | Ilan Strauss の経済学研究 AI ワークフロー | 🎯 | 1 | [IlanStrauss/ai-skills](https://github.com/IlanStrauss/ai-skills) |
| **38** | [academic-proofreader](skills/38-peternka-academic-proofreader/) | 学術校正 | ✍️ | 1 | [peternka/academic_proofreader](https://github.com/peternka/academic_proofreader) |
| **39** | [marginaleffects](skills/39-vincentarelbundock-marginaleffects/) | 予測、スロープ & 比較（R / Python） | 🎯 | 1 | [vincentarelbundock/marginaleffects](https://github.com/vincentarelbundock/marginaleffects) |
| **40** | [pyfixest](skills/40-py-econometrics-pyfixest/) | Python での高速な固定効果推定 | 🎯 | 1 | [py-econometrics/pyfixest](https://github.com/py-econometrics/pyfixest) |
| **41** | [sewage-econometrics-check](skills/41-sticerd-eee-sewage-econometrics-check/) | 10 項目チェックのレプリケーションパッケージ監査 | 📑 | 22 | [sticerd-eee/sewage](https://github.com/sticerd-eee/sewage) |
| **42** | [ARIS](skills/42-wanshuiyin-ARIS/) | 自律型「研究 in sleep」エージェント、エンドツーエンド | 🚀 | 42 | [wanshuiyin/Auto-claude-code-research-in-sleep](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) |
| **43** | [research-plugins](skills/43-wentorai-research-plugins/) | 478 の研究プラグイン: データ可視化、ドメイン、インフラ | 🛠️ | 478 | [wentorai/research-plugins](https://github.com/wentorai/research-plugins) |
| **44** | [humanizer_academic](skills/44-matsuikentaro1-humanizer_academic/) | 医学/学術原稿の脱 AI 化（34 パターン） | ✍️ | 1 | [matsuikentaro1/humanizer_academic](https://github.com/matsuikentaro1/humanizer_academic) |
| **45** | [deslop](skills/45-stephenturner-skill-deslop/) | AI 文章パターンの除去（5 次元採点） | ✍️ | 1 | [stephenturner/skill-deslop](https://github.com/stephenturner/skill-deslop) |
| **46** | [stop-slop](skills/46-hardikpandya-stop-slop/) | 3 層の AI 痕跡検出 & 書き換え | ✍️ | 1 | [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) |
| **47** | [avoid-ai-writing](skills/47-conorbronsdon-avoid-ai-writing/) | 監査 → 書き換え → 再監査の AI 痕跡対策（証跡付き） | ✍️ | 1 | [conorbronsdon/avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing) |
| ⭐ **48** | **[de-AIGC-skills](skills/48-de-AIGC-skills/)** 🇨🇳🇬🇧 | 中英バイリンガル学術脱 AIGC + 透かし除去レイヤー（Turnitin AI / GPTZero / CNKI / Wanfang · 不可視 Unicode / C2PA / docx メタデータ） | ✍️ | 1 | [⭐ 本リポジトリ](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| **49** | [humanize-chinese](skills/49-voidborne-d-humanize-chinese/) | AI 生成の中国語テキストを検出・人間化 | ✍️ | 1 | [swaylq/humanize-chinese](https://github.com/swaylq/humanize-chinese) |
| ⭐ **50** | **[AER-skills](skills/50-brycewang-aer-skills/)** 📕 | トップ 5 経済学投稿スタック: 識別 → 頑健性 → R&R | 🚀 | 9 | [brycewang-stanford/AER-skills](https://github.com/brycewang-stanford/AER-skills) |
| **51** | [CausalPy](skills/51-pymc-labs-CausalPy/) | ベイズ準実験（PyMC Labs） | 🎯 | 3 | [pymc-labs/CausalPy](https://github.com/pymc-labs/CausalPy) |
| **52** | [slr-prisma](skills/52-keemanxp-slr-prisma/) | 体系的文献レビュー、PRISMA 2020 | 📚 | 1 | [keemanxp/slr-prisma](https://github.com/keemanxp/slr-prisma) |
| **53** | [thematic-analysis](skills/53-keemanxp-thematic-analysis-skill/) | Braun & Clarke の 6 段階質的テーマ分析 | 📚 | 1 | [keemanxp/thematic-analysis-skill](https://github.com/keemanxp/thematic-analysis-skill) |
| **54** | [open-science-skills](skills/54-scdenney-open-science-skills/) | 引用の整合性、DOI & 主張裏付けの監査 | 📑 | 24 | [scdenney/open-science-skills](https://github.com/scdenney/open-science-skills) |
| **55** | [r-skills](skills/55-ab604-claude-code-r-skills/) | `brms` による R でのベイズ推論 | 🎯 | 8 | [ab604/claude-code-r-skills](https://github.com/ab604/claude-code-r-skills) |
| **56** | [econ-writing-skill](skills/56-hanlulong-econ-writing-skill/) | 50+ のトップガイドを統合した経済学執筆 | ✍️ | 1 | [hanlulong/econ-writing-skill](https://github.com/hanlulong/econ-writing-skill) |
| **57** | [edgartools](skills/57-dgunning-edgartools/) | SEC 提出書類のクエリ & 分析 | 🛠️ | 1 | [dgunning/edgartools](https://github.com/dgunning/edgartools) |
| **58** | [econstack](skills/58-charlescoverdale-econstack/) | 政策ブリーフィングノート（UK GES / AU Treasury） | ✍️ | 7 | [charlescoverdale/econstack](https://github.com/charlescoverdale/econstack) |
| **59** | [openalex-skill](skills/59-shiquda-openalex-skill/) | OpenAlex 経由で 2.4 億+ の学術成果をクエリ | 📚 | 1 | [shiquda/openalex-skill](https://github.com/shiquda/openalex-skill) |
| **60** | [superpapers](skills/60-regisely-superpapers/) | 包括的な実証研究サポートスイート | 📚 | 16 | [regisely/superpapers](https://github.com/regisely/superpapers) |
| **61** | [research-methods](skills/61-phdemotions-research-methods/) | 事前登録に対応した確証的検定 | 🎯 | 9 | [phdemotions/research-methods](https://github.com/phdemotions/research-methods) |
| **62** | [citation-checker](skills/62-PHY041-claude-skill-citation-checker/) | CrossRef / S2 / OpenAlex に対して引用を検証 | 📑 | 1 | [PHY041/claude-skill-citation-checker](https://github.com/PHY041/claude-skill-citation-checker) |
| **63** | [scientific-agent-skills](skills/63-tondevrel-scientific-agent-skills/) | DoWhy の identify–estimate–refute フレームワーク | 🎯 | 2 | [tondevrel/scientific-agent-skills](https://github.com/tondevrel/scientific-agent-skills) |
| **64** | [mcp-stata](skills/64-tmonk-mcp-stata/) | 20 個の Stata 因果推論 & レプリケーションスキル | 🎯 | 20 | [tmonk/mcp-stata](https://github.com/tmonk/mcp-stata) |
| **65** | [game-theory-paper-writer](skills/65-game-theory-paper-writer/) | ゲーム理論論文の生成 & ストレステスト | ✍️ | 1 | [本リポジトリ PR #17](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/pull/17) |
| **66** | [empirical-research-skills](skills/66-zheng-siyao-empirical-research-skills/) | 大規模パネル向けの R パフォーマンス最適化 | 🛠️ | 7 | [SiyaoZheng/ai4ss-skills](https://github.com/SiyaoZheng/ai4ss-skills) |
| **67** | [econfin-workflow-toolkit](skills/67-econfin-workflow-toolkit/) | 中国コーポレートファイナンスの実証ワークフロー、提案 → 論文 | 🚀 | 46 | [本リポジトリ PR #22](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/pull/22) |
| **68** | [research-productivity-skills](skills/68-research-productivity-skills/) | 論文検索、SSRN、DOI 照会、ダウンロード | 🛠️ | 5 | [本リポジトリ PR #21](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/pull/21) |
| ⭐ **69** | **[Paper-WorkFlow](skills/69-Paper-WorkFlow/)** 🧭 | 社会科学パイプライン全体を連結するメタオーケストレーター | 🚀 | 1 | [brycewang-stanford/Paper-WorkFlow](https://github.com/brycewang-stanford/Paper-WorkFlow) |
| **70** | [ssci-polish](skills/70-ssci-polish/) | SSCI/SCI 向け英語論文の言語ポリッシュ（文法・可読性・アカデミックトーン） | ✍️ | 1 | [⭐ 本リポジトリ](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| ⭐ **71** | **[lit-review-agent-tools](skills/71-brycewang-lit-review-agent-tools/)** 🔍 | 文献レビューツールの選定と実行（MinerU / PaperQA2 / ASReview / STORM / MCP サーバー） | 📚 | 1 | [brycewang-stanford/lit-review-agent-tools](https://github.com/brycewang-stanford/lit-review-agent-tools) |
| ⭐ **72** | **[Kaggle Research](skills/72-kaggle-research/)** 🧪 | 公式 CLI による安全・監査可能な Kaggle 検索と公開データの制限付き取得 | 🛠️ | 1 | [⭐ 本リポジトリ](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| ⭐ **73** | **[p-hacking-skills](skills/73-brycewang-p-hacking-skills/)** 🔬 | 真の効果がゼロのデータ上で計測付き仕様探索 —— 分岐路マップ、探索を差し引いた「誠実な」p 値、p-curve 検出、事前登録による免疫化（教育・監査用） | 📑 | 11 | [brycewang-stanford/p-hacking-skills](https://github.com/brycewang-stanford/p-hacking-skills) |
| ⭐ **74** | **[spss-amos-sem](skills/74-brycewang-spss-amos-sem/)** 📋 | 質問紙データの構造方程式モデリング（SPSS + AMOS）—— クリーニング、信頼性、EFA、CFA（CR / AVE / HTMT）、構造モデル、bootstrap 媒介分析、多母集団、PROCESS；SPSS シンタックス・AMOS プログラム・中国語の三線表を自動生成 | 📑 | 1 | [⭐ 本リポジトリ](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| ⭐ **75** | **[identification-strategy](skills/75-brycewang-identification-strategy/)** 🧭 | 推定の前に因果識別戦略を選ぶ —— 処置の割当て方から 15 の研究デザインを絞り込み、主張された設計をデータと照合し、設計カードを返す（識別できない場合はそう述べる） | 🎯 | 1 | [⭐ 本リポジトリ](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |

> ⭐ **私たち自身が構築した背骨:** [StatsPAI](skills/00-Full-empirical-analysis-skill_StatsPAI/)（因果エンジン）· 明示的な [Python](skills/00.1-Full-empirical-analysis-skill_Python/) / [Stata](skills/00.2-Full-empirical-analysis-skill_Stata/) / [R](skills/00.3-Full-empirical-analysis-skill_R/) の全パイプライン移植版 · [AER-skills](skills/50-brycewang-aer-skills/)（トップ 5 投稿スタック）· [de-AIGC-skills](skills/48-de-AIGC-skills/) · [Paper-WorkFlow](skills/69-Paper-WorkFlow/)（メタオーケストレーター）。これらが AERS の背骨です —— 完全な比較は [旗艦パイプライン skills ↓](#旗艦パイプライン-skills) を参照。用途別に閲覧したいですか? [同じ 79 を用途別に整理したもの ↓](#79-コレクションを用途別に) をご覧ください。

**実証研究の専門家のための agent-skills ディストリビューション。** マーケティング用のリストではありません —— 本リポジトリには **1,152 個のスキルを取り込み（vendored）、カタログ化**したうえで、**数値ベンチマーク・評価ハーネス・セキュリティ監査・CI** で品質を固定し、さらに広域エコシステムの **119 リポジトリにまたがる 23,000+ スキル**を精選したマップを重ねています。

AERS は同時に二つの性格を持ちます。(1) 完全な実証パイプライン — データクリーニング → 識別 → 推定 → 頑健性 → 表/図 → 投稿可能なドラフト — を回す、少数精鋭の**ファーストパーティ旗艦スキル**。そして (2) 実証研究スキルのエコシステムを、研究ワークフローの段階別に整理した**精選・セキュリティ配慮済みのカタログ**です。差別化の核心は数ではありません。旗艦の挙動が、口先で主張されたものではなく**既知の答えに対して検証されている**という点です。

> [!NOTE]
> **改名しました。** 本プロジェクトの旧称は *Awesome Agent Skills for Empirical Research* でした。GitHub は旧 URL を自動でリダイレクトしますが、リモートを更新してください:
> ```bash
> git remote set-url origin https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills.git
> ```

---

## 目次

- [**全 79 スキルコレクション一覧**（`00 → 75` の完全インデックス）](#全-79-スキルコレクション一覧)
  - [79 コレクションを用途別に](#79-コレクションを用途別に)
- [実際に得られるもの（数字を正確に）](#実際に得られるもの数字を正確に)
- [2 分で自分で検証する](#2-分で自分で検証する)
- [なぜ信頼できるのか — 3 つの層](#なぜ信頼できるのか--3-つの層)
- [旗艦パイプライン skills](#旗艦パイプライン-skills)
- [ここから始める — 30 秒でスキルを選ぶ](#ここから始める--30-秒でスキルを選ぶ)
- [23K スキルの寄せ集めで終わらない理由](#23k-スキルの寄せ集めで終わらない理由)
- [全体像を眺める](#全体像を眺める)
  - [研究段階別](#研究段階別)
  - [総合型スキルスイート](#総合型スキルスイート)
  - [アンチ AIGC 検出 & 学術文章の脱 AI 化](#アンチ-aigc-検出--学術文章の脱-ai-化)
  - [ツールカタログ（tools/）](#ツールカタログtools-自動化された実証因果推論ツール)
  - [マルチエージェントシステム · MCP サーバー · プラットフォーム · 学習](#マルチエージェントシステム--mcp-サーバー--プラットフォーム--学習)
- [セキュリティ](#セキュリティ)
- [変更履歴](#変更履歴)
- [貢献と引用](#貢献と引用)

---

## 79 コレクションを用途別に

> [冒頭の連番インデックス ↑](#全-79-スキルコレクション一覧) と同じ **79 コレクション · 1,152 スキル** を、ここでは**研究目的別**に並べ替えました。取り組んでいる段階までスキャンできます。**⭐ = ファーストパーティ**（Stanford REAP）。それ以外はすべて精選・セキュリティ監査済みのコミュニティ成果です。

**🚀 全パイプライン旗艦 & オーケストレーター** — *一度の呼び出しで、実証ループ全体*

| コレクション | 何をするか | スキル数 |
|---|---|---:|
| ⭐ **[`00` · StatsPAI](skills/00-Full-empirical-analysis-skill_StatsPAI/)** 🔥 | Agent-native Python **DSL** — 一つの `sp.causal(...)` で DID/RD/IV/SCM/DML を実行 | 1 |
| ⭐ **[`00.1` · Python](skills/00.1-Full-empirical-analysis-skill_Python/)** 📘 | 明示的スタック: `pandas` · `statsmodels` · `linearmodels` · `pyfixest` | 1 |
| ⭐ **[`00.2` · Stata](skills/00.2-Full-empirical-analysis-skill_Stata/)** 📊 | `reghdfe` · `ivreg2` · `csdid` · `sdid` · `rdrobust` レプリケーションパック | 1 |
| ⭐ **[`00.3` · R](skills/00.3-Full-empirical-analysis-skill_R/)** 📗 | tidyverse · `fixest` · `did` · `HonestDiD`、Quarto でレンダリング | 1 |
| [`33` · claude-scholar](skills/33-Galaxy-Dawn-claude-scholar/) | 研究のフルライフサイクル: 構想 → レビュー → 実験 → 査読対応 | 47 |
| [`42` · ARIS](skills/42-wanshuiyin-ARIS/) | 自律型「研究 in sleep」エージェント、エンドツーエンド | 42 |
| ⭐ **[`50` · AER-skills](skills/50-brycewang-aer-skills/)** 📕 | トップ 5 経済学投稿スタック: 識別 → 頑健性 → R&R | 9 |
| [`67` · econfin-workflow-toolkit](skills/67-econfin-workflow-toolkit/) | 中国コーポレートファイナンスの実証ワークフロー、提案 → 論文 | 46 |
| ⭐ **[`69` · Paper-WorkFlow](skills/69-Paper-WorkFlow/)** | 社会科学パイプライン全体を連結するメタオーケストレーター | 1 |

**🎯 因果推論 & 計量経済学** — *AERS の方法論的中核*

| コレクション | 何をするか | スキル数 |
|---|---|---:|
| [`09` · awesome-econ-ai](skills/09-meleantonio-awesome-econ-ai-stuff/) | Python のパネルデータ分析（`linearmodels`） | 17 |
| [`10` · causal-inference-mixtape](skills/10-Jill0099-causal-inference-mixtape/) | DID / IV / RDD / SCM テンプレート（Cunningham） | 1 |
| [`11` · compound-science](skills/11-James-Traina-compound-science/) | 定量社会科学のためのベイズ推定 | 20 |
| [`13` · MixtapeTools](skills/13-scunning1975-MixtapeTools/) | Cunningham の因果推論ツールキット & スライド | 5 |
| [`14` · research-starter](skills/14-luischanci-claude-code-research-starter/) | R での IV / DiD / RDD（適切な診断付き） | 16 |
| [`15` · social-science-research](skills/15-Felpix-Studios-social-science-research/) | R または Python でのエンドツーエンドのデータ分析 | 12 |
| [`16` · clo-author](skills/16-hsantanna88-clo-author/) | マルチエージェントのデータ分析（R / Stata / Python） | 10 |
| [`18` · stata-accounting](skills/18-jusi-aalto-stata-accounting-research/) | 126 本の *JAR* 論文から検証済みの Stata パターン | 1 |
| [`19` · vera-economic-intelligence](skills/19-CuellarC05-vera-economic-intelligence/) | 経済インテリジェンス／政策研究ワークフロー | 5 |
| [`20` · python-econ-skill](skills/20-wenddymacro-python-econ-skill/) | DSGE / HANK & 定量経済計算 | 1 |
| [`23` · baygent](skills/23-Learning-Bayesian-Statistics-baygent-skills/) | ガードレール付きの PyMC / ArviZ ベイズワークフロー | 2 |
| [`26` · scholar](skills/26-Data-Wise-scholar/) | 統計アルゴリズムの設計 & ドキュメント化 | 17 |
| [`31` · claude-code-skills](skills/31-thalysandratos-claude-code-skills/) | Python のパネルデータ分析 | 13 |
| [`37` · IlanStrauss-ai-skills](skills/37-IlanStrauss-ai-skills/) | Ilan Strauss の経済学研究 AI ワークフロー | 1 |
| [`39` · marginaleffects](skills/39-vincentarelbundock-marginaleffects/) | 予測、スロープ & 比較（R / Python） | 1 |
| [`40` · pyfixest](skills/40-py-econometrics-pyfixest/) | Python での高速な固定効果推定 | 1 |
| [`51` · CausalPy](skills/51-pymc-labs-CausalPy/) | ベイズ準実験（PyMC Labs） | 3 |
| [`55` · r-skills](skills/55-ab604-claude-code-r-skills/) | `brms` による R でのベイズ推論 | 8 |
| [`61` · research-methods](skills/61-phdemotions-research-methods/) | 事前登録に対応した確証的検定 | 9 |
| [`63` · scientific-agent-skills](skills/63-tondevrel-scientific-agent-skills/) | DoWhy の identify–estimate–refute フレームワーク | 2 |
| [`64` · mcp-stata](skills/64-tmonk-mcp-stata/) | 20 個の Stata 因果推論 & レプリケーションスキル | 20 |
| ⭐ **[`74` · spss-amos-sem](skills/74-brycewang-spss-amos-sem/)** 📋 | 質問紙 SEM（SPSS + AMOS）：信頼性・妥当性、CFA、媒介、PROCESS | 1 |
| ⭐ **[`75` · identification-strategy](skills/75-brycewang-identification-strategy/)** 🧭 | 識別戦略の選択：割当て、反事実、仮定、データ照合、設計カード | 1 |

**📚 文献・読解 & 研究設計** — *課題からエビデンスベースへ*

| コレクション | 何をするか | スキル数 |
|---|---|---:|
| [`02` · research-skills](skills/02-luwill-research-skills/) | 医用画像レビュー、研究提案、論文からスライド | 3 |
| [`03` · scientific-skills](skills/03-K-Dense-AI-claude-scientific-skills/) | 仮説生成 + 28 の科学データベース | 4 |
| [`05` · research-superpower](skills/05-kthorn-research-superpower/) | 体系的検索、スクリーニング & 引用トラバーサル | 10 |
| [`25` · Diverga](skills/25-HosungYou-Diverga/) | 研究課題のリファイナー（モードコラプス対策） | 34 |
| [`34` · research-companion](skills/34-andrehuang-research-companion/) | 研究の方向性をブレインストーム・評価・決定 | 1 |
| [`35` · academic-writing-skills](skills/35-bahayonghang-academic-writing-skills/) | ベニュー対応の産業 AI 文献研究 | 5 |
| [`36` · literature-review-skill](skills/36-taoyunudt-literature-review-skill/) | 文献レビューの全ワークフロー（中国語） | 1 |
| [`52` · slr-prisma](skills/52-keemanxp-slr-prisma/) | 体系的文献レビュー、PRISMA 2020 | 1 |
| [`53` · thematic-analysis](skills/53-keemanxp-thematic-analysis-skill/) | Braun & Clarke の 6 段階質的テーマ分析 | 1 |
| [`59` · openalex-skill](skills/59-shiquda-openalex-skill/) | OpenAlex 経由で 2.4 億+ の学術成果をクエリ | 1 |
| [`60` · superpapers](skills/60-regisely-superpapers/) | 包括的な実証研究サポートスイート | 16 |
| ⭐ **[`71` · lit-review-agent-tools](skills/71-brycewang-lit-review-agent-tools/)** 🔍 | 文献レビューツールの選定と実行（MinerU / PaperQA2 / ASReview / STORM / MCP） | 1 |

**✍️ 執筆・編集 & 脱 AIGC** — *ドラフト、推敲、AI 検出の通過*

| コレクション | 何をするか | スキル数 |
|---|---|---:|
| [`01` · academic-paper-skills](skills/01-lishix520-academic-paper-skills/) | アウトライン → 原稿執筆 + 7 次元の査読者シミュレーション | 2 |
| [`04` · scientific-writer](skills/04-K-Dense-AI-claude-scientific-writer/) | 引用管理 + 科学的執筆 | 8 |
| [`06` · stats-paper-writing](skills/06-fuhaoda-stats-paper-writing/) | エンドツーエンドの LaTeX 統計論文執筆 | 1 |
| [`22` · christopherkenny-skills](skills/22-christopherkenny-skills/) | Quarto（`.qmd`）向けの APSA スタイルチェッカー | 11 |
| [`27` · my_claude_skills](skills/27-dariia-m-my_claude_skills/) | 経済学アブストラクトの執筆ガイド | 6 |
| [`38` · academic-proofreader](skills/38-peternka-academic-proofreader/) | 学術校正 | 1 |
| [`44` · humanizer_academic](skills/44-matsuikentaro1-humanizer_academic/) | 医学/学術原稿の脱 AI 化（34 パターン） | 1 |
| [`45` · deslop](skills/45-stephenturner-skill-deslop/) | AI 文章パターンの除去（5 次元採点） | 1 |
| [`46` · stop-slop](skills/46-hardikpandya-stop-slop/) | 3 層の AI 痕跡検出 & 書き換え | 1 |
| [`47` · avoid-ai-writing](skills/47-conorbronsdon-avoid-ai-writing/) | 監査 → 書き換え → 再監査の AI 痕跡対策（証跡付き） | 1 |
| ⭐ **[`48` · de-AIGC-skills](skills/48-de-AIGC-skills/)** 🇨🇳🇬🇧 | 中英バイリンガル学術脱 AIGC + 透かし除去レイヤー（Turnitin AI / GPTZero / CNKI / Wanfang · 不可視 Unicode / C2PA / docx メタデータ） | 1 |
| [`70` · ssci-polish](skills/70-ssci-polish/) | SSCI/SCI 向け英語論文の言語ポリッシュ | 1 |
| [`49` · humanize-chinese](skills/49-voidborne-d-humanize-chinese/) | AI 生成の中国語テキストを検出・人間化 | 1 |
| [`56` · econ-writing-skill](skills/56-hanlulong-econ-writing-skill/) | 50+ のトップガイドを統合した経済学執筆 | 1 |
| [`58` · econstack](skills/58-charlescoverdale-econstack/) | 政策ブリーフィングノート（UK GES / AU Treasury） | 7 |
| [`65` · game-theory-paper-writer](skills/65-game-theory-paper-writer/) | ゲーム理論論文の生成 & ストレステスト | 1 |

**📑 引用・レプリケーション & 査読** — *検証可能で再現可能にする*

| コレクション | 何をするか | スキル数 |
|---|---|---:|
| [`21` · AI-research-feedback](skills/21-claesbackman-AI-research-feedback/) | AI 査読で構造化フィードバックを生成 | 5 |
| [`24` · academic-research-skills](skills/24-Imbad0202-academic-research-skills/) | 5 名の査読者による多視点論文レビュー | 4 |
| [`28` · paper-replicate-agent](skills/28-maxwell2732-paper-replicate-agent-demo/) | 論文レプリケーションエージェントのデモ | 11 |
| [`29` · project20XXy](skills/29-quarcs-lab-project20XXy/) | 再現可能な原稿 + ノートブックプロジェクト | 24 |
| [`41` · sewage-econometrics-check](skills/41-sticerd-eee-sewage-econometrics-check/) | 10 項目チェックのレプリケーションパッケージ監査 | 22 |
| [`54` · open-science-skills](skills/54-scdenney-open-science-skills/) | 引用の整合性、DOI & 主張裏付けの監査 | 24 |
| [`62` · citation-checker](skills/62-PHY041-claude-skill-citation-checker/) | CrossRef / S2 / OpenAlex に対して引用を検証 | 1 |
| ⭐ **[`73` · p-hacking-skills](skills/73-brycewang-p-hacking-skills/)** 🔬 | 仕様探索の計測と監査：誠実な p 値、p-curve、事前登録 | 11 |

**🛠️ データ・ツール & インフラ** — *パイプラインを支える配管*

| コレクション | 何をするか | スキル数 |
|---|---|---:|
| [`07` · AI-Research-SKILLs](skills/07-Orchestra-Research-AI-Research-SKILLs/) | 発表用 ML 図、LaTeX、引用検証 | 3 |
| [`08` · latex-document-skill](skills/08-ndpvt-web-latex-document-skill/) | 任意の LaTeX ドキュメントを作成 / コンパイルして PDF 化 | 1 |
| [`12` · claude-code-my-workflow](skills/12-pedrohcgs-claude-code-my-workflow/) | コミット → PR → マージの研究ワークフロー（Emory） | 22 |
| [`17` · DAAF](skills/17-DAAF-Contribution-Community-daaf/) | セキュリティ意識の高いエージェントフレームワーク（32 のディナイルール） | 35 |
| [`30` · zirui-song-claude-skills](skills/30-zirui-song-claude-skills/) | Zirui Song の研究支援 Claude スキル集 | 6 |
| [`32` · stata-skill](skills/32-dylantmoore-stata-skill/) | 高性能な Stata C/C++ プラグイン | 3 |
| [`43` · research-plugins](skills/43-wentorai-research-plugins/) | 478 の研究プラグイン: データ可視化、ドメイン、インフラ | 478 |
| [`57` · edgartools](skills/57-dgunning-edgartools/) | SEC 提出書類のクエリ & 分析 | 1 |
| [`66` · empirical-research-skills](skills/66-zheng-siyao-empirical-research-skills/) | 大規模パネル向けの R パフォーマンス最適化 | 7 |
| [`68` · research-productivity-skills](skills/68-research-productivity-skills/) | 論文検索、SSRN、DOI 照会、ダウンロード | 5 |

---

## 実際に得られるもの（数字を正確に）

本 README の数字は常に正確で、混同を避けています。「vendored（取り込み済み）」とはファイルが本リポジトリ内に存在し、生成されたカタログで追跡されていることを指します。「カタログ化されたエコシステム」とは外部リポジトリへの精選されたリンクを指します。

| 内容 | 数 | 一次情報源 |
|---|---:|---|
| **本リポジトリに取り込み済み**でカタログ化されたスキル | **1,152** | [`catalog/skills.json`](catalog/skills.json) |
| 取り込み済み **コレクション（collections）** | **79** | [`catalog/skills.json`](catalog/skills.json) · [全 79 を一覧 ↑](#全-79-スキルコレクション一覧) |
| **ファーストパーティ旗艦**の全パイプラインスキル（StatsPAI DSL + 明示的な Python/Stata/R） | **4** | [`skills/00*`](skills/) |
| 毎回データから gold 値を再計算する数値**ベンチマークタスク** | **19** | [`benchmark/`](benchmark/) |
| 挙動レベルの**評価シナリオ / ルーブリック項目** | **43 / 223** | [`eval-harness/`](eval-harness/) |
| うち**正誤を区別できると実証済み**のシナリオ（pass/fail フィクスチャ自己検査） | **10**（`critical` 全 7 件を含む） | [`eval-harness/fixtures/`](eval-harness/fixtures/) |
| **元のベースライン**のセキュリティ監査（コレクション / ファイル） | **52 / 2,940+**、52/52 CLEAN | [`SECURITY-SCAN-REPORT.md`](SECURITY-SCAN-REPORT.md) |
| **広域エコシステム**の精選マップ | **23,000+ スキル / 119 リポジトリ** | 本 README · [`docs/SKILL_CATALOG.md`](docs/SKILL_CATALOG.md) |
| **ツールカタログ**（`tools/`）: 因果/計量ライブラリ、自律研究エージェント、MCP サーバー、因果探索、ベンチマークデータセット | **334 ツール / 6 カテゴリ** | [`tools/tools.json`](tools/tools.json) · [`tools/CATALOG.md`](tools/CATALOG.md) |

> セキュリティ監査が対象としたのは、元の **52 コレクション / 2,940 ファイルのベースライン（52/52 CLEAN）**です。そのベースライン以降に取り込まれたスキルは [`catalog/provenance.json`](catalog/provenance.json)、[`docs/LICENSE_AUDIT.md`](docs/LICENSE_AUDIT.md)、[`docs/SKILL_AUDIT.md`](docs/SKILL_AUDIT.md) で追跡しています。高信頼が求められる文脈で利用する前には `make audit` を実行してください。コレクション 49–70 に対する増分パターンスキャン（2026-07-15）では悪意あるコンテンツは検出されませんでした —— [`SECURITY-SCAN-REPORT.md`](SECURITY-SCAN-REPORT.md) の増補を参照。

> 🏁 **自分の agent で同じ試験を受けられます。** `pip install -e .` して [`aers-score`](aers_score/README.md) で採点し、[`docs/EXTERNAL_SCOREBOARD.md`](docs/EXTERNAL_SCOREBOARD.md) に掲載できます（ルール: [`docs/SCOREBOARD_RULES.md`](docs/SCOREBOARD_RULES.md)）。掲載される数字は提出された自己申告ではなく、**同じ採点器による再計算結果**です。

---

## 2 分で自分で検証する

ここで最も説得力があるのは数字ではなく、旗艦パイプラインの挙動が **API キーや有料モデルなしで検証できる**という点です。必要なのは Python 3 だけです:

```bash
git clone --recurse-submodules https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills.git
cd Auto-Empirical-Research-Skills
make check        # repo validation + unit tests + eval lint + numeric benchmark
```

ベンチマークが決定的です。これは**実行のたびに生データセットから gold 答えを再計算する**ため、数字をハードコードして合格点を偽装することはできません。そのまま実行するだけで次を再現します:

- **LaLonde (1986) / Dehejia–Wahba (1999)** — 素朴な観察的比較は*符号を間違える*（−$635）。共変量調整を加えると正に反転し（≈ +$1,548）、実験ベンチマーク（≈ +$1,794）に近づきます。
- **Card (1995)** — IV による教育の収益率（0.131）は OLS（0.075）を*上回り*、第一段階 F 値（13.3）は隠さず報告されます。
- さらに staggered-DID（TWFE バイアス vs. group-time の真値）、シャープな **RDD**、そして**バッドコントロール / 処置後バイアス**の罠も含まれます。

パイプラインが合格となるのは、**罠を可視化し、誤解を招く数字を見出しに掲げることを拒み、再計算された真値に一致する**場合のみです。[`benchmark/`](benchmark/) と、完全な信頼性の概観 [`docs/TRUST.md`](docs/TRUST.md) を参照してください。

> 💡 **ホスト型でエンドツーエンドが欲しいですか?** 組み立ては不要です —— [**copaper.ai**](https://copaper.ai) が実証パイプラインを代わりに実行します。本カタログと同じスタンフォードの方法論チームによって、並行して構築されています。

---

## なぜ信頼できるのか — 3 つの層

| 層 | アンカー | もたらすもの |
|---|---|---|
| 🏛️ **学術的系譜** | **[Stanford REAP / SCCEI](https://sccei.fsi.stanford.edu/reap)** — Stanford Center on China's Economy and Institutions | 実証経済学の方法論で継続的な出版実績を持ち、応用因果推論に深い伝統を備えた研究センター。 |
| 🔧 **エンジニアリング実装** | **[CoPaper.AI](https://copaper.ai)** — 実証研究 AI アシスタント | Supervisor + 4 サブエージェントのアーキテクチャの背後で **20 個の計量方法論スキル**（DID / IV / RDD / PSM / DML …）を提供。一文のトリガー、自動で発表可能な出力。 |
| ⚙️ **オープンソースエンジン** | **[StatsPAI](https://github.com/brycewang-stanford/StatsPAI)** — 因果推論エンジン | **1,600+ 関数 · `import statspai as sp` の一行 · JOSS 掲載済み · MIT。** CoPaper.AI が生成するすべての DID / IV / RD / SCM 推定は StatsPAI によって駆動され、本カタログはそのエコシステムの一部です。 |

---

## 旗艦パイプライン skills

**同一の 8 ステップ実証ループ** — *データクリーニング → 変数構築 → 記述統計 → 診断 → 推定 → 頑健性 → メカニズム/異質性 → 発表可能な表と図* — を並行して実装した 4 つのバージョンに、投稿および脱 AIGC のスタックを加えたものです。それぞれが**漸進的開示（progressive disclosure）**を採用しています。`SKILL.md` には標準呼び出しの薄い背骨だけを置き、ステップごとの詳細なリファレンスマニュアルは必要なときだけ読み込みます。これらは共存します。スタックとユースケースで選んでください。

| Skill | スタック | 最適な用途 |
|---|---|---|
| **[StatsPAI](skills/00-Full-empirical-analysis-skill_StatsPAI/SKILL.md)** 🔥 | Agent-native Python **DSL** — 一つの `sp.causal(...)` でループを実行。1,600+ 関数、自己記述型 API、統一された `CausalResult` | DSL を信頼できる場合に、エージェントの 1 呼び出しでパイプライン全体を自動化 |
| **[Full Empirical Analysis — Python](skills/00.1-Full-empirical-analysis-skill_Python/SKILL.md)** 📘 | **明示的**スタック: `pandas` · `statsmodels` · `linearmodels` · `pyfixest` · `rdrobust` · `econml` · `causalml` | 教育、レフェリーレベルの逐行監査、完全な制御を要する厳密なレプリケーション |
| **[Full Empirical Analysis — Stata](skills/00.2-Full-empirical-analysis-skill_Stata/SKILL.md)** 📊 | コミュニティ標準: `reghdfe` · `ivreg2` · `csdid` · `did_imputation` · `sdid` · `rdrobust` · `synth` · `psmatch2` · `boottest` · `esttab` | レフェリーや共著者が Stata のレプリケーションパックを求める場合（AER/QJE/JPE/ReStud スタイル） |
| **[Full Empirical Analysis — R](skills/00.3-Full-empirical-analysis-skill_R/SKILL.md)** 📗 | モダンな tidyverse: `fixest` · `did` · `synthdid` · `HonestDiD` · `rdrobust` · `grf` · `DoubleML` · `marginaleffects` · **Quarto** | 単一の `.qmd` を一コマンドで PDF/HTML/Word にレンダリングする再現性レポート |
| **[AER-Skills](skills/50-brycewang-aer-skills/)** 📕 | 9 スキル: トピックルーティング → 識別監査 → 頑健性 → イントロ → 表 → レプリケーション → 投稿 → R&R → オーケストレーター | トップ 5 経済学（AER / AER:Insights / AEJ）への投稿: *識別ファースト* — 設計が脆弱なら、どんな文章でも救えない |
| **[de-aigc-skills](skills/48-de-AIGC-skills/SKILL.md)** 🇨🇳🇬🇧 | 中英 2 つのパターンライブラリ（英 30 + 中 28、2026-10 改訂）、決定論的な監査・忠実性スクリプト、6 ステップの「受入→監査→主張と証拠→書き換え→採点→再確認」ループ、さらに 2026 年の来歴レイヤー（CJK に安全な不可視文字・docx / 図メタデータのクリーニング、統計的透かしは unknown と正直に報告） | Turnitin AI / GPTZero / CNKI / Wanfang / VIP 投稿向けの AI 文章シグナルの低減と投稿パッケージの衛生化 |
| **[Paper-WorkFlow](skills/69-Paper-WorkFlow/README.md)** 🧭 | **メタオーケストレーター**: ステージ 0–9 — トピック → 設計 → データ → 推定 → 表/図 → ドラフト → 推敲 → 脱 AIGC → 模擬査読 → 投稿 — を、既存スキルと並列サブエージェントへディスパッチし、再開可能な `workflow_state.json` で連結 | 実証社会科学論文をエンドツーエンドで自動実行 |

> **なぜ DSL *と*明示的な移植版の両方が必要なのか?** ワンショットの DSL を信頼するときは StatsPAI を。教育・監査・各診断を手作業で差し替えなければならないときは 00.1/00.2/00.3 を選んでください。AER-skills はそのうえで、正しい分析を採択ラインまで押し上げます —— これらは*異なる*問題を解決し、互いに組み合わさります。

### 百聞は一見にしかず —— 旗艦パイプラインの実際の出力

以下の 3 つの図は、リポジトリにコミット済みの [Card 教育収益率の再現デモ](demo-StatsPAI-skill/)（StatsPAI パイプライン 1 回の実行: notebook・データ・表・再現パッケージ付き）からそのまま取ったものです。LaLonde の 4 スタック比較（Python/R/Stata/StatsPAI）は [`demo-notebooks/`](demo-notebooks/) にあります。

| 主要係数プロット | スペシフィケーション・カーブ | 感度ダッシュボード |
|---|---|---|
| ![主要係数プロット](demo-StatsPAI-skill/figures/fig3_coefplot_main.png) | ![スペシフィケーション・カーブ](demo-StatsPAI-skill/figures/fig5_spec_curve.png) | ![感度ダッシュボード](demo-StatsPAI-skill/figures/fig6_sensitivity_dashboard.png) |

> 🧪 **エンドツーエンド再現の実証**: 依存ゼロのコマンド 1 つで Card & Krueger (1994) の最低賃金 DiD を公式生データから再現 —— 波次平均は桁単位で一致、Table 4 の係数は完全一致、再現スコアラーの判定は **PERFECT**（3 段階すべて 100%）。[`demo-notebooks/card-krueger-1994/`](demo-notebooks/card-krueger-1994/) を参照。 同じ形の 2 本目 —— [`demo-notebooks/card-1995-iv/`](demo-notebooks/card-1995-iv/) —— は Card (1995) の教育収益率を**標準誤差込みで**再現: OLS 0.075 (0.003)、2SLS 0.132 (0.055)、第一段階 F 13.3、そして「IV > OLS」という主張自体も明示的に検査。
>
> 🔎 オンラインカタログ（GitHub Pages、ビルド不要）: **[スキル検索](https://brycewang-stanford.github.io/Auto-Empirical-Research-Skills/docs/search.html)** · [ツール検索](https://brycewang-stanford.github.io/Auto-Empirical-Research-Skills/docs/tools-search.html) · [サイトホーム](https://brycewang-stanford.github.io/Auto-Empirical-Research-Skills/)

---

## ここから始める — 30 秒でスキルを選ぶ

| 目標 | まずこれを |
|---|---|
| 完全な実証パイプラインを実行 | [`StatsPAI`](skills/00-Full-empirical-analysis-skill_StatsPAI/SKILL.md)（または [Python](skills/00.1-Full-empirical-analysis-skill_Python/SKILL.md) · [Stata](skills/00.2-Full-empirical-analysis-skill_Stata/SKILL.md) · [R](skills/00.3-Full-empirical-analysis-skill_R/SKILL.md)） |
| トップ 5 の識別戦略をまず監査 | [`aer-identification`](skills/50-brycewang-aer-skills/skills/aer-identification/SKILL.md) |
| AER / AEJ 投稿を準備 | [`aer-workflow`](skills/50-brycewang-aer-skills/skills/aer-workflow/SKILL.md) |
| AEA 対応のレプリケーションパッケージを作成 | [`aer-replication`](skills/50-brycewang-aer-skills/skills/aer-replication/SKILL.md) |
| 実証論文ドラフト（英語・中国語）の AI 文章シグナルを下げ、投稿パッケージの来歴マークを掃除する | [`de-aigc-skills`](skills/48-de-AIGC-skills/SKILL.md) |

**さらなる入口:**

- **どのスキルか迷ったら?** → [`docs/CHOOSING_A_SKILL.md`](docs/CHOOSING_A_SKILL.md) · ファセット検索: [`docs/search.html`](docs/search.html)
- **最初の 10 分、エンドツーエンド** → [`docs/GETTING_STARTED.md`](docs/GETTING_STARTED.md)
- **完全なワークフローをコピペ** → [`docs/GOLDEN_WORKFLOWS.md`](docs/GOLDEN_WORKFLOWS.md)
- **ランタイムへのインストール / インストールせずに使う** → [`docs/INSTALL.md`](docs/INSTALL.md)
- **機械可読インデックス** → [`catalog/skills.json`](catalog/skills.json) · タクソノミー: [`docs/TAXONOMY.md`](docs/TAXONOMY.md) · 完全カタログ: [`docs/SKILL_CATALOG.md`](docs/SKILL_CATALOG.md)
- **FAQ** → [`docs/FAQ.md`](docs/FAQ.md)

---

## 23K スキルの寄せ集めで終わらない理由

公開スキルの数は容易に水増しでき、最近の研究は大規模なスキルインデックスがしばしば冗長で、時に安全でないことを示しています。AERS が競うのは**検証可能な品質**であって、生の数ではありません。以下の各層はすべて `make check` でローカルに、そして CI 上で実行されます。

| 層 | 何を捕捉するか | 場所 |
|---|---|---|
| **数値ベンチマーク** | 実データから再計算された真値と一致しない報告数字 —— 素朴 DID の符号の罠、第一段階 F なしの弱 IV、staggered なタイミング下での TWFE バイアス、RDD のトレンド交絡、処置後のバッドコントロール、プールされた平均が隠す異質効果（CATE）、平均のみでは見逃す分位点効果、ローカルショックに交絡されたシフトシェア（Bartik）IV、媒介変数を統制して直接効果の符号が反転する罠、参照グループに依存する Oaxaca 分解、kink での超過質量を素朴密度が隠す bunching、内生的な価格を操作変数で扱わずに推定した需要システムと係数をそのまま弾力性として報告する誤り（構造推定）、処置ユニットを部分的に波及を受けた隣人と比較する誤り（干渉/スピルオーバー） | [`benchmark/`](benchmark/) · 19 タスク |
| **評価ハーネス** | 文章レベルの失敗: 弱 IV の根拠なき安心、staggered-DID での TWFE 誤用、捏造引用、安全でない `curl \| bash` セットアップ、多重検定の濫用、AER 準拠のギャップ | [`eval-harness/`](eval-harness/) · 43 シナリオ / 223 ルーブリック項目 |
| **セキュリティ監査** | pipe-to-shell、リバースシェル、認証情報の流出、13 のリスクカテゴリにわたるプロンプトインジェクション —— 6 フェーズ、40+ フックスクリプトを手作業でレビュー | [`SECURITY-SCAN-REPORT.md`](SECURITY-SCAN-REPORT.md) |
| **来歴とライセンス** | 取り込まれていないソース、ライセンスリスク、1,152 個すべてのカタログ化スキルにわたる衛生のドリフト | [`docs/LICENSE_AUDIT.md`](docs/LICENSE_AUDIT.md) · [`docs/SKILL_HYGIENE.md`](docs/SKILL_HYGIENE.md) |
| **CI と互換性** | カタログの鮮度、ローカルリンク切れ、GitHub Actions ポリシー、Python 3.9 **および** 3.12 の構文フロア | [`.github/workflows/`](.github/workflows/) · 7 ワークフロー |

```bash
make catalog     # regenerate catalog, provenance, audit, enrichment
make validate    # freshness + link / frontmatter checks
make check       # full gate: validate + Python compile + unit tests + eval lint + benchmark
```

この信頼の表面は**必要条件であって十分条件ではありません** —— 正規表現のルーブリックは文章を保証できず、小さなベンチマークはすべての設計を網羅できません。これは*既知の高コストな誤りに対して素早く失敗する*ように作られています。誠実なスコープは [`docs/TRUST.md`](docs/TRUST.md) と [`docs/QUALITY_GATE.md`](docs/QUALITY_GATE.md) を読んでください。

---

## 全体像を眺める

> 📚 完全な **[79 コレクションのディレクトリ ↑](#全-79-スキルコレクション一覧)** は本 README の冒頭にあります —— このセクションではエコシステムをテーマ別に掘り下げます。

### 研究段階別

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

段階別スキルノート（バイリンガル）: [01 選題と研究設計](docs/01-选题与研究设计.md) · [02 文献レビュー](docs/02-文献检索与综述.md) · [03 論文読解](docs/03-论文阅读与拆解.md) · [04 データと前処理](docs/04-数据获取与清洗.md) · [05 因果推論](docs/05-统计分析与因果推断.md) · [06 執筆](docs/06-论文写作.md) · [07 改稿](docs/07-论文修改与润色.md) · [08 引用とタイプセット](docs/08-引用管理与排版.md) · [09 レプリケーション](docs/09-论文复现与可复现研究.md) · [10 査読対応](docs/10-审稿回复与学术答辩.md)

### 総合型スキルスイート

> AERS が解消しようとする痛点: AI に「DID を回して」と頼むと、ベースライン回帰だけ出して止まる。「平行トレンドは?」と聞けば一つ足す。「プラセボは?」でまた一つ。*毎回、歯磨き粉を絞り出すように。* スキルとはエージェントのための**方法論プレイブック**です。完全な DID とは 平行トレンド → ベースライン → 頑健性バッテリー → 異質性 → メカニズム を意味し、各ステップで出力が定義されていることを、すでに知っています。

<details>
<summary><b>学術研究</b> — 汎用的な研究スイート（K-Dense、AI-Research-SKILLs、claude-scholar など）</summary>

| スイート | Stars | スキル数 | 主な特徴 |
|-------|-------|----------|-------------|
| [K-Dense-AI/claude-scientific-skills](https://github.com/K-Dense-AI/claude-scientific-skills) | 8,799 | 140+ | 28+ の科学データベース（OpenAlex、PubMed）; scientific-writing + literature-review + statistical-analysis |
| [Orchestra-Research/AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-Research-SKILLs) | 3,637 | 87 | 22 カテゴリ、ML 論文執筆、LaTeX テンプレート、引用検証 |
| [Imbad0202/academic-research-skills](https://github.com/Imbad0202/academic-research-skills) | ~1,790 | 複数 | 完全な論文パイプライン（research → write → review → revise → finalize）、スタイル較正、幻覚検出 |
| [Galaxy-Dawn/claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar) | - | 25+ | 研究のフルライフサイクル: 構想 → レビュー → 実験 → 執筆 → 査読対応; Zotero MCP |
| [luwill/research-skills](https://github.com/luwill/research-skills) | 209 | 3 | 研究提案の生成、医学レビュー執筆、論文からスライド、バイリンガル |
| [lishix520/academic-paper-skills](https://github.com/lishix520/academic-paper-skills) | 22 | 2 | Strategist（7 次元の査読者シミュレーション）+ Composer（体系的執筆） |
| [Data-Wise/claude-plugins](https://github.com/Data-Wise/claude-plugins) | - | 17 | 統計研究: arXiv 検索、DOI 照会、BibTeX、方法論執筆、レフェリー対応 |

</details>

<details>
<summary><b>経済学 / 因果推論</b> — ファーストパーティ旗艦 + コミュニティの Stata/IV/フィードバックスイート</summary>

ファーストパーティ旗艦（[StatsPAI](skills/00-Full-empirical-analysis-skill_StatsPAI/)、[Python](skills/00.1-Full-empirical-analysis-skill_Python/)、[Stata](skills/00.2-Full-empirical-analysis-skill_Stata/)、[R](skills/00.3-Full-empirical-analysis-skill_R/)、[AER-skills](skills/50-brycewang-aer-skills/)）は[上記](#旗艦パイプライン-skills)で説明しています。コミュニティの補完:

| スイート | 主な特徴 | ユースケース |
|-------|-------------|----------|
| **[CoPaper.AI](https://copaper.ai)** | 20 個の方法論スキル、Supervisor + 4 サブエージェント、スマートルーティング、自動出力 | 実証経済学のフルワークフロー、ホスト型 |
| [claesbackman/AI-research-feedback](https://github.com/claesbackman/AI-research-feedback) | 2 エージェントのプレレビュー: 因果の過剰主張検出、識別評価（AER/QJE/JPE/Econometrica/REStud）; 6 エージェントのグラント審査 | 投稿前のセルフレビュー、グラント |
| [fuhaoda/stats-paper-writing-agent-skills](https://github.com/fuhaoda/stats-paper-writing-agent-skills) | LaTeX による統計論文執筆、フロントエンドのドラフト生成 | 統計学・計量経済学の論文 |
| [dylantmoore/stata-skill](https://github.com/dylantmoore/stata-skill) | Stata の全カバレッジ: 構文、データ管理、計量経済学、因果推論、Mata、20+ パッケージ | Stata ユーザー |
| [SepineTam/stata-mcp](https://github.com/SepineTam/stata-mcp) | LLM が MCP 経由で Stata 回帰を直接駆動 | Stata 計量経済学 |
| [hanlulong/stata-mcp](https://github.com/hanlulong/stata-mcp) | Stata-MCP エディタ拡張（VS Code/Cursor/Antigravity）: `.do` を直接実行、ライブ出力、データ/グラフビューア; MIT · 414★（上記の SepineTam と同名だが別プロジェクト） | エディタ内での Stata との AI ペアリング |
| [tmonk/mcp-stata](https://github.com/tmonk/mcp-stata) · [`skills/64`](skills/64-tmonk-mcp-stata/) に取り込み済み | Stata MCP サーバー由来の **20 個の SKILL.md スキル**: レプリケーション / データ監査 / 発表 QA / レガシーのモダナイズ / レフェリー対応 / パワー / 因果推論; **AGPL-3.0**（別ライセンスの集合体として保持、サーバーコードは取り込まず） | Stata のレプリケーションと頑健性監査 |
| [PovertyAction/ipa-stata-template](https://github.com/PovertyAction/ipa-stata-template) | IPA の再現可能な Stata 研究テンプレート + `.claude/skills`: 番号付きパイプライン、アサーションベースの防御的プログラミング、LaTeX 表; MIT | 開発経済学 / フィールド RCT のレプリケーション |
| [lcrawfurd/claude-skills](https://github.com/lcrawfurd/claude-skills) | 学術スキル: 論文 / コードレビュー、レフェリー、投稿前; code-review が Stata/R/Python のコーディング規約（DIME / Reif / AEA Data Editor）を符号化 | 投稿前レビューとコード監査 |
| [AEADataEditor/replication-template](https://github.com/AEADataEditor/replication-template) | AEA Data Editor 公式のレプリケーションパッケージテンプレート（Stata 中心、`REPLICATION.md`）—— 再現性の「ゴールドスタンダード」 | AEA / トップジャーナルのレプリケーションパッケージング |

</details>

<details>
<summary><b>金融 · 教育と公衆衛生 · 法律 · マーケティング · プロダクト · 汎用エージェント</b></summary>

**金融と投資** — [financial-services-plugins](https://github.com/anthropics/financial-services-plugins)（Anthropic 公式）· [OctagonAI/skills](https://github.com/OctagonAI/skills) · [tradermonty/claude-trading-skills](https://github.com/tradermonty/claude-trading-skills) · [himself65/finance-skills](https://github.com/himself65/finance-skills) · [quant-sentiment-ai/claude-equity-research](https://github.com/quant-sentiment-ai/claude-equity-research)

**教育と公衆衛生** — [GarethManning/claude-education-skills](https://github.com/GarethManning/claude-education-skills) · [FreedomIntelligence/OpenClaw-Medical-Skills](https://github.com/FreedomIntelligence/OpenClaw-Medical-Skills)（**869** の医学スキル: 疫学、サーベイランス、臨床研究、医薬品安全、生物統計）

**ガバナンス、コンプライアンス、法律** — [Claude-Skills-Governance-Risk-and-Compliance](https://github.com/Sushegaad/Claude-Skills-Governance-Risk-and-Compliance)（ISO 27001 / SOC 2 / GDPR / HIPAA）· [zubair-trabzada/ai-legal-claude](https://github.com/zubair-trabzada/ai-legal-claude) · [evolsb/claude-legal-skill](https://github.com/evolsb/claude-legal-skill)

**マーケティングと消費者行動** — [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) · [zubair-trabzada/ai-marketing-claude](https://github.com/zubair-trabzada/ai-marketing-claude) · [ericosiu/ai-marketing-skills](https://github.com/ericosiu/ai-marketing-skills)

**プロダクトと組織行動** — [phuryn/pm-skills](https://github.com/phuryn/pm-skills)（100+ スキル）· [mastepanoski/claude-skills](https://github.com/mastepanoski/claude-skills)（Nielsen ヒューリスティック、NIST AI RMF、ISO 42001）

**汎用エージェント能力** — [lyndonkl/claude](https://github.com/lyndonkl/claude)（85 スキル + 6 オーケストレーター）· [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills)（220+ スキル、~5,200★）· [rohitg00/awesome-claude-code-toolkit](https://github.com/rohitg00/awesome-claude-code-toolkit) · [jeremylongshore/claude-code-plugins-plus-skills](https://github.com/jeremylongshore/claude-code-plugins-plus-skills)（1,367 スキル）· [posit-dev/skills](https://github.com/posit-dev/skills)（Posit 公式）

</details>

### アンチ AIGC 検出 & 学術文章の脱 AI 化

> 2026 年で最も鋭い痛点の一つ: AIGC 検出（Turnitin、GPTZero、CNKI）を通過できない論文は即座にリジェクトされ得ます。以下のスキルは最も完成度の高いオープンソースソリューションです —— すべて MIT、すべてローカルにアーカイブ（`skills/44-48`）。

| スイート | 主な特徴 | 最適な用途 | ローカル |
|-------|-------------|----------|-------|
| **de-AIGC-skills** 🇨🇳🇬🇧 | CoPaper.AI による**オリジナル**の中英バイリンガル学術脱 AIGC; 英 30 + 中 28 パターン、主張-証拠監査を含む 6 ステップループ（診断のみ / 編集 / 著者リライトの 3 モード）、セクション別戦略と編集上限、5 次元採点。経済・経営・社会科学の実証論文向け。**2026-09: 来歴レイヤー** — CJK に安全な不可視 Unicode + docx / PNG / JPG / SVG / PDF メタデータ衛生、統計的透かし向けの著者リライト手順、「透かしなし」とは決して主張しない。**2026-10: スター上位 10 の humanizer skill を参照して改訂** — 新スクリプト `aigc_audit.py`（決定論的ルール走査 + 数値・引用・動詞強度の忠実性ゲート + 草稿残存率）、形の似た文字 / 空白 / zip / 埋め込み図の来歴チェック | Turnitin AI / GPTZero / CNKI / Wanfang / VIP · 不可視 Unicode / C2PA / docx メタデータ | [`48`](skills/48-de-AIGC-skills/) |
| [matsuikentaro1/humanizer_academic](https://github.com/matsuikentaro1/humanizer_academic) | 学術特化; 34 の AI 文章パターン; 正当な学術的接続表現を保持 | 医学、生命科学、自然科学の論文 | [`44`](skills/44-matsuikentaro1-humanizer_academic/) |
| [stephenturner/skill-deslop](https://github.com/stephenturner/skill-deslop) | 正当な分野の慣習と AI 痕跡を区別; 5 次元採点 | 科学論文、技術ブログ | [`45`](skills/45-stephenturner-skill-deslop/) |
| [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) | 3 層検出 + 5 次元採点; 禁止フレーズ、構造的クリシェ、文ルール | 一般的な散文、ブログ、レポート | [`46`](skills/46-hardikpandya-stop-slop/) |
| [conorbronsdon/avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing) | 構造化監査 + 書き換え + 2 回目の監査; 監査可能、追跡可能 | 証跡を必要とするワークフロー | [`47`](skills/47-conorbronsdon-avoid-ai-writing/) |

> **組み合わせ:** 実証論文（英語・中国語）→ de-aigc-skills · 医学系英語 → humanizer_academic · 監査証跡が必要 → avoid-ai-writing · 一般的な散文 → stop-slop。

### ツールカタログ（`tools/`）— 自動化された実証・因果推論ツール

> 上記のスキルとは異なり、[`tools/`](tools/) はエージェント（または研究者）が**実際に呼び出すソフトウェアとサービス**をカタログ化したものです —— 構造化され、ライセンスとメンテナンスを意識し、`make validate` に組み込まれています。一次情報源: [`tools/tools.json`](tools/tools.json); 閲覧可能なリスト: [`tools/CATALOG.md`](tools/CATALOG.md)。

**6 カテゴリにまたがる 335 ツール**（2026-06 精選）:

- **因果推論 / 処置効果ライブラリ（32）** — DoWhy · EconML · CausalML · DoubleML · CausalPy · causallib · grf · CATENets · TMLE ファミリー · メンデルランダム化 …
- **計量経済学 / 準実験ライブラリ（170）** — パネル FE · DiD（モダン/staggered を含む）· イベントスタディ · RDD · IV · 合成コントロール/SDID · マッチング & ウェイティング · 感度分析（fixest · did · HonestDiD · rdrobust · synthdid · reghdfe · csdid · sdid · pyfixest · linearmodels …）; **加えて**空間計量経済学（spdep · PySAL/spreg · GeoDa）、局所射影/IRF & (S)VAR（lpirfs · vars · svars）、調査ウェイティング/MRP/raking（survey · samplics · balance）、メタアナリシス（metafor · meta · netmeta · metan）—— R/Python/Stata/Julia にわたる。
- **自律研究 / データサイエンスエージェント（51）** — エンドツーエンドの研究 & データ分析: AI-Scientist · data-to-paper · Agent Laboratory · RD-Agent · AI-Researcher · STORM · PaperQA2 · gpt-researcher · DeepAnalyze · MetaGPT (DI) · Biomni …（⚠️ 非 OSI / LICENSE なしのリポジトリを含む —— 使用前に条件を確認）。
- **MCP サーバー（48）** — 統計実行（StatsPAI · stata-mcp · R/Jupyter MCP）+ データアクセス（FRED · World Bank · IMF · OECD · Eurostat · Census · BEA · BLS · SEC EDGAR · OpenAlex · Semantic Scholar · PubMed · Zotero · arXiv …）。
- **因果探索 / 構造学習（25）** — causal-learn · Tetrad/py-tetrad · gCastle · CDT · tigramite (PCMCI) · LiNGAM · NOTEARS/DAGMA · pcalg · bnlearn · pgmpy …
- **ベンチマーク & データセット（9）** — causaldata · IHDP/Twins · ACIC コンペティションデータ · RealCause · JustCause · Tübingen cause-effect pairs · bnlearn ネットワークリポジトリ …

完全な解説: [`tools/README.md`](tools/README.md)。

### マルチエージェントシステム · MCP サーバー · プラットフォーム · 学習

<details>
<summary><b>マルチエージェント協調システム</b> — 論文改稿、自律研究、データサイエンスチーム</summary>

役割分離が単一エージェントに勝るのは、レビュアーがドラフト作成者から独立しているからです —— 同行評価（ピアレビュー）と同じ論理です。

**論文改稿と執筆:** copy-edit-master（3 サブエージェント、Strunk & White / McCloskey ルール）· introduction-writer（strategist → drafter → reviewer → reviser）· CoPaper.AI PaperAgent（Supervisor + 4 サブエージェント）。

**自律研究とデータサイエンス:** [ruc-datalab/DeepAnalyze](https://github.com/ruc-datalab/DeepAnalyze) · [business-science/ai-data-science-team](https://github.com/business-science/ai-data-science-team) · [HKUDS/AI-Researcher](https://github.com/HKUDS/AI-Researcher)（NeurIPS 2025 Spotlight）· [wanshuiyin/ARIS](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) · [SamuelSchmidgall/AgentLaboratory](https://github.com/SamuelSchmidgall/AgentLaboratory)（コスト 84% 削減）· [SakanaAI/AI-Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2) · [assafelovic/gpt-researcher](https://github.com/assafelovic/gpt-researcher) · [pedrohcgs/claude-code-my-workflow](https://github.com/pedrohcgs/claude-code-my-workflow)（Emory）。

</details>

<details>
<summary><b>学術データ MCP サーバー</b> — OpenAlex、Semantic Scholar、FRED、World Bank、Zotero など</summary>

[xingyulu23/Academix](https://github.com/xingyulu23/Academix) · [Eclipse-Cj/paper-distill-mcp](https://github.com/Eclipse-Cj/paper-distill-mcp) · [oksure/openalex-research-mcp](https://github.com/oksure/openalex-research-mcp)（2.4 億+ の作品）· [openags/paper-search-mcp](https://github.com/openags/paper-search-mcp)（20+ ソース）· [lzinga/us-gov-open-data-mcp](https://github.com/lzinga/us-gov-open-data-mcp)（40+ の米国政府 API）· [stefanoamorelli/fred-mcp-server](https://github.com/stefanoamorelli/fred-mcp-server)（FRED 80 万+ シリーズ）· [llnOrmll/world-bank-data-mcp](https://github.com/llnormll/world-bank-data-mcp) · [54yyyu/zotero-mcp](https://github.com/54yyyu/zotero-mcp)

</details>

<details>
<summary><b>スキル集約プラットフォームと学習リソース</b></summary>

**プラットフォーム:** [VoltAgent/awesome-agent-skills](https://github.com/VoltAgent/awesome-agent-skills)（1,000+）· [sickn33/antigravity-awesome-skills](https://github.com/sickn33/antigravity-awesome-skills)（1,340+）· [VoltAgent/awesome-openclaw-skills](https://github.com/VoltAgent/awesome-openclaw-skills)（5,400+）· [skills.sh](https://skills.sh/) · [ClawHub](https://clawhub.com)（13,729）· [Anthropic 公式スキル](https://github.com/anthropics/skills)。

**学習:** [Claude Code Skills ガイド（PDF）](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf) · [Agent Skills Standard](https://agentskills.io/) · [Causal Inference for the Brave and True](https://github.com/xieliaing/CausalInferenceIntro) · [Awesome AI for Economists](https://github.com/hanlulong/awesome-ai-for-economists) · [Awesome Econ AI Stuff](https://github.com/meleantonio/awesome-econ-ai-stuff)。

</details>

---

## セキュリティ

**元の 52 スキルコレクション / 2,940+ ファイル**は体系的な監査を通過しました —— **52/52 CLEAN、FLAGGED ゼロ**: 悪意あるプロンプト、ウイルス、リバースシェル、プロンプトインジェクションは皆無。すべての「センシティブ」なヒットは、3 つの正当なカテゴリのいずれかとして検証されました: **防御的セキュリティルール**、**正当な学術 API 呼び出し**（arXiv / CrossRef / PubMed / FRED / World Bank / OECD / BLS）、または**標準的な Claude Code ワークフローフック**（すべてローカルファイル操作、ネットワーク IO ゼロ）。

![Skills Security Scan Overview](images/security-scan/security-scan-01-overview.png)

6 フェーズ、多層防御: **13 のリスクカテゴリ**にわたる自動 grep → **6 個のフックを持つスキルとその 40+ フックスクリプト**の 100% 手動レビュー（どこにも `Bash(*)` ワイルドカードなし）→ 3 つの並列エージェントによるコンテンツ監査 → 補足的な完全性チェック（隠れた Unicode、エンコーディング異常、HTML インジェクション、ネットワーク import）。

> **重要な洞察:** 最大 ≠ 最も危険。最大級のスキルはすべて通過しました; [17-DAAF](skills/17-DAAF-Contribution-Community-daaf/) はむしろセキュリティ意識の高い設計の基準を打ち立てています（14 個の防御フック + 32 のディナイルール + アクティブな認証情報スキャン）。

ベースライン以降に取り込まれた新規追加は [`catalog/provenance.json`](catalog/provenance.json) と [`docs/SKILL_AUDIT.md`](docs/SKILL_AUDIT.md) で追跡しています —— `make audit` を実行してください。完全なレポート: [**SECURITY-SCAN-REPORT.md**](SECURITY-SCAN-REPORT.md)。

---

## 変更履歴

物語形式の変更履歴は [**CHANGELOG.md**](CHANGELOG.md) に移動しました。最近のハイライト:

- **2026-10** — 自作の [**de-AIGC-skills**](skills/48-de-AIGC-skills/) を **GitHub スター上位 10 の humanizer skill** と 2 つのテキスト透かし除去ツールに照らして改訂（[出典と取捨](skills/48-de-AIGC-skills/references/lineage.md)）: 英 30 + 中 28 パターン、診断のみ / 編集 / 著者リライトの 3 モードとセクション別編集上限、書き換えで数値・引用・表参照が失われたり捏造されたりすると失敗する stdlib スクリプト [`aigc_audit.py`](skills/48-de-AIGC-skills/scripts/aigc_audit.py)（透かし対策の著者リライト向けに草稿残存率も測定）。根拠のない文長ノルマと検出率の主張は削除。来歴スクラバーは形の似た文字、空白ステガノグラフィ、docx 内の図、圧縮 PDF ストリーム、投稿 zip にも対応。[**spss-amos-sem**](skills/74-brycewang-spss-amos-sem/)（合集 74）も追加。
- **2026-08** — 数値ベンチマークを外部に開放: [`aers-score`](aers_score/README.md) CLI と [`docs/EXTERNAL_SCOREBOARD.md`](docs/EXTERNAL_SCOREBOARD.md) —— 後者は提出された数字を載せるのではなく、**提出された生の candidate を同じ採点器で再計算**する。手法ファミリー 18 として**構造需要推定**を追加（価格の内生性、弾力性は係数ではない、限界費用は FOC から反転）、自前の Python/Stata/R 旗艦スキルに初の挙動レベル eval を付与、vendored コレクションのセキュリティ走査を「未走査のコレクションがあれば落ちる」門に変更。エンドツーエンド再現も 2 本追加 —— 標準誤差込みの Card (1995)、および NSW 実験（LaLonde タスクが対照する +$1,794 を、引用ではなく**導出**するようになった）。
- **2026-07** — 初のタグ付きリリース **v2026.07** を公開; 厳密性カバレッジマップを **16 の手法ファミリー全閉環**に拡張（CATE、分位点効果、Bartik シフトシェア、因果媒介、Oaxaca 分解を追加 — 各ファミリーに評価シナリオと数値ベンチマークの両方）、ベンチマークは **16 タスク**、評価ハーネスは **29 シナリオ / 159 ルーブリック項目**に; 機械生成のリリーススナップショット、rigor カバレッジバッジ、6 言語 README 数値整合ゲートを導入。
- **2026-05** — **AER-skills**（トップ 5 経済学投稿スタック、9 スキル）を週次の上流同期付きで取り込み; 数値ベンチマークを **5 つの因果回復タスク**に、評価ハーネスを **17 シナリオ / 95 ルーブリック項目**に拡張。
- **2026-04** — **52/52 のセキュリティベースライン**を完了; 4 つの全パイプライン旗艦（**StatsPAI** + 明示的な **Python / Stata / R**）を出荷; オリジナルの **chinese-de-aigc** スキルをローンチ。
- **それ以前** — 43 コレクションから **119 リポジトリ / 23,000+ スキル**の精選マップへ成長; バイリンガル README、学術データ MCP サーバー、マルチエージェントシステムを追加。

---

## 貢献と引用

貢献を歓迎します —— [CONTRIBUTING.md](CONTRIBUTING.md) と [`docs/SKILL_SUBMISSION_GUIDE.md`](docs/SKILL_SUBMISSION_GUIDE.md) を参照してください。特に社会科学スキル（経済学、政治学、社会学、心理学、教育、公衆衛生）、新しい因果推論の実装、学術/政府データ向けの MCP サーバー、中国語フレンドリーなスキル、マルチエージェントのケーススタディを歓迎します。新規提出は、来歴監査のために **ソース、ライセンス、カテゴリ** を申告する必要があります。

AERS があなたの研究に役立ったら、ぜひ**引用**し（[CITATION.cff](CITATION.cff)）、**リポジトリにスター**を付けて、より多くの研究者が見つけられるようにしてください。

<a href="https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/stargazers">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="images/star-history-dark.svg" />
   <source media="(prefers-color-scheme: light)" srcset="images/star-history.svg" />
   <img alt="Star History Chart" src="images/star-history.svg" width="600" />
 </picture>
</a>

---

<div align="center">

**AI は増幅器であって代替物ではありません。重労働は AI が引き受け、核心となる判断はあなたが保ちます。**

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

<sub><strong>Stanford REAP × StatsPAI</strong> · 実証研究のための学術×産業 AI ツールキット</sub>

<br/>

<table>
  <tr>
    <td align="center">
      <a href="https://copaper.ai"><img src="images/copaper-qrcode.png" alt="copaper.ai にアクセス" width="180" /></a><br/>
      <strong><a href="https://copaper.ai">copaper.ai</a> にアクセス</strong>
    </td>
    <td align="center">
      <img src="images/copaper-wechat.jpg" alt="CoPaper.AI WeChat" width="180" /><br/>
      <strong>WeChat: CoPaper.AI</strong>
    </td>
  </tr>
</table>

20 個の組み込み方法論スキル · データから再現可能な実証ドラフトまで · <a href="https://github.com/brycewang-stanford/StatsPAI">StatsPAI</a>（1,600+ 関数、MIT）駆動

<br/>

<a href="https://copaper.ai"><strong>CoPaper.AI</strong></a> が運営、<a href="https://sccei.fsi.stanford.edu/reap"><strong>Stanford REAP / SCCEI</strong></a> でインキュベート · 実証研究のための AI アシスタント

</div>
</output>
