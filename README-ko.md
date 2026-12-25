# Auto-Empirical Research Skills (AERS)

> ## 🔥 추천 · [StatsPAI](https://github.com/brycewang-stanford/StatsPAI) — Stata와 R을 대체하는 Python 라이브러리, AI 에이전트를 위해 설계
>
> - 🔁 **Stata / R 대체**: `reghdfe`, `csdid`, `rdrobust`, `synth`, `fixest`, `did` 등을 `import statspai as sp` 하나로 대체 (DID / RD / IV / SCM / DML / matching)
> - 🤖 **에이전트 네이티브 설계**: 구조화된 결과 객체와 내장 MCP 서버로 Claude, Codex 등 에이전트가 직접 호출·진단·감사·표 작성까지 수행
> - ⚡ **더 빠른 실행**: Stata / R 세션 구동도 라이선스도 필요 없는 순수 Python 파이프라인으로 엔드투엔드 가속
> - 🏛️ **같은 팀이 유지보수**: StatsPAI는 AERS와 같은 팀(Stanford REAP)이 개발·유지보수하며, 두 프로젝트는 긴밀하게 통합되어 함께 발전합니다
>
> 👉 **[github.com/brycewang-stanford/StatsPAI](https://github.com/brycewang-stanford/StatsPAI)** · `pip install statspai` · MIT 라이선스 · ⭐ Star 환영

<div align="center">

**🌐 언어: [English](README-en.md) | [简体中文（기본）](README.md) | [繁體中文](README-zh-TW.md) | [日本語](README-ja.md) | 한국어**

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

  <strong>Stanford REAP × StatsPAI</strong> · 실증 연구를 위한 학술–산업 AI 툴킷<br/>
  <sub>스탠퍼드 실증 방법론 팀이 구축 — 데이터 정제부터 top-journal 투고까지 전체 파이프라인</sub>

  <br/>
  <br/>

  <img src="images/aers-readme-cover-en.png" alt="Auto-Empirical Research Skills 커버 이미지" width="100%" />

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

## 먼저 보기: 저장소 전체는 하나의 AERS Router Skill입니다

이 저장소는 루트 디렉터리를 Codex, CodeBuddy, Claude Code 또는 유사 IDE에 하나의 skill로 가져올 수 있습니다. 루트 [`SKILL.md`](SKILL.md)는 `auto-empirical-research-skills`를 등록하며, 79개 컬렉션과 1,152개 skill을 한 번에 컨텍스트에 로드하는 대신 연구 과제에 맞는 vendored 하위 skill로 라우팅합니다.

- **저장소 전체 가져오기**: 저장소 루트를 선택하고 [`agents/openai.yaml`](agents/openai.yaml)과 루트 [`SKILL.md`](SKILL.md)로 하나의 catalog router를 등록합니다. agent는 [`catalog/skills.json`](catalog/skills.json) 또는 [`docs/SKILL_CATALOG.md`](docs/SKILL_CATALOG.md)를 확인한 뒤 선택된 하위 skill만 읽어야 합니다.
- **단일 skill 가져오기**: IDE가 "폴더 하나 = skill 하나"를 기대한다면 대상 `SKILL.md`를 직접 포함하는 하위 폴더를 복사하세요. 예: `skills/50-brycewang-aer-skills/skills/aer-workflow/`. IDE가 재귀 discovery를 명시적으로 지원하지 않는 한, 루트 가져오기가 1,152개의 개별 skill을 등록한다고 가정하지 마세요.
- **가장 쉬운 설치**: 클론한 폴더의 로컬 경로를 agent(Claude Code / Codex / WorkBuddy)에 복사해 주고 [`INSTALL.md`](INSTALL.md) 방법 0에 따라 설치하도록 요청하세요. Codex의 사용자 skill 디렉터리는 `~/.agents/skills/`(구버전: `~/.codex/skills/`)입니다. 자세한 내용은 [`INSTALL.md`](INSTALL.md) 2C를 참고하세요.
- **설치 세부 사항**: [`docs/INSTALL.md`](docs/INSTALL.md)를 보세요. 기본 README는 간체 중국어 [`README.md`](README.md)이며 영어판은 [`README-en.md`](README-en.md)입니다.

---

## 전체 79개 스킬 컬렉션 한눈에 보기

> **저장소를 열면 → 전체 라이브러리가 보입니다.** 모든 **79개 컬렉션 · 1,152개 스킬**을 `00 → 75`로 번호를 매겼으며, 하나도 빠짐없이 **본 저장소에 벤더링**되어(단순 외부 링크가 아님) [`catalog/skills.json`](catalog/skills.json)에서 추적됩니다. **아무 행이나 클릭하면 해당 폴더가 열립니다.** **⭐ = Stanford REAP × StatsPAI 팀이 직접 만든 자체 제작 스킬**이며, 나머지는 모두 큐레이션하고 보안 감사를 거친 커뮤니티 작업물입니다.
>
> **테마 범례 —** 🚀 전체 파이프라인 & 오케스트레이터 · 🎯 인과추론 & 계량경제 · 📚 문헌 & 연구 설계 · ✍️ 글쓰기, 편집 & 탈AIGC · 📑 인용, 재현 & 동료 심사 · 🛠️ 데이터, 도구 & 인프라
>
> **🙏 원작자에게 크레딧을 —** **「출처」 열은 원본 저장소(`owner/repo`)로 바로 연결됩니다.** 여기 담긴 커뮤니티 컬렉션은 모두 **원본 저장소의 스냅샷**입니다. 스타와 이슈는 원본 저장소에 남겨 주시고, LICENSE도 그곳에서 확인해 주세요. 라이선스·출처 신뢰도 전체 감사는 [`docs/LICENSE_AUDIT.md`](docs/LICENSE_AUDIT.md), 기계 판독용은 [`catalog/provenance.json`](catalog/provenance.json)에 있습니다.

| # | 컬렉션 | 하는 일 | 테마 | 스킬 | 출처 |
|:--|:--|:--|:--:|--:|:--|
| ⭐ **00** | **[StatsPAI](skills/00-Full-empirical-analysis-skill_StatsPAI/)** 🔥 | 에이전트 네이티브 Python **DSL** — 단 하나의 `sp.causal(...)`로 DID/RD/IV/SCM/DML 실행 | 🚀 | 1 | [brycewang-stanford/StatsPAI](https://github.com/brycewang-stanford/StatsPAI) |
| ⭐ **00.1** | **[Full Empirical · Python](skills/00.1-Full-empirical-analysis-skill_Python/)** 📘 | 명시적 스택: `pandas` · `statsmodels` · `linearmodels` · `pyfixest` | 🚀 | 1 | [⭐ 이 저장소](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| ⭐ **00.2** | **[Full Empirical · Stata](skills/00.2-Full-empirical-analysis-skill_Stata/)** 📊 | `reghdfe` · `ivreg2` · `csdid` · `sdid` · `rdrobust` 재현 팩 | 🚀 | 1 | [⭐ 이 저장소](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| ⭐ **00.3** | **[Full Empirical · R](skills/00.3-Full-empirical-analysis-skill_R/)** 📗 | tidyverse · `fixest` · `did` · `HonestDiD`, Quarto로 렌더링 | 🚀 | 1 | [⭐ 이 저장소](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| **01** | [academic-paper-skills](skills/01-lishix520-academic-paper-skills/) | 개요 → 원고 작성 + 7차원 심사위원 시뮬레이션 | ✍️ | 2 | [lishix520/academic-paper-skills](https://github.com/lishix520/academic-paper-skills) |
| **02** | [research-skills](skills/02-luwill-research-skills/) | 의료영상 리뷰, 제안서, 논문→슬라이드 변환 | 📚 | 3 | [luwill/research-skills](https://github.com/luwill/research-skills) |
| **03** | [scientific-skills](skills/03-K-Dense-AI-claude-scientific-skills/) | 가설 생성 + 28개 과학 데이터베이스 | 📚 | 4 | [K-Dense-AI/claude-scientific-skills](https://github.com/K-Dense-AI/claude-scientific-skills) |
| **04** | [scientific-writer](skills/04-K-Dense-AI-claude-scientific-writer/) | 인용 관리 + 과학 글쓰기 | ✍️ | 8 | [K-Dense-AI/claude-scientific-writer](https://github.com/K-Dense-AI/claude-scientific-writer) |
| **05** | [research-superpower](skills/05-kthorn-research-superpower/) | 체계적 검색, 스크리닝 & 인용 추적 | 📚 | 10 | [kthorn/research-superpower](https://github.com/kthorn/research-superpower) |
| **06** | [stats-paper-writing](skills/06-fuhaoda-stats-paper-writing/) | 엔드투엔드 LaTeX 통계 논문 작성 | ✍️ | 1 | [fuhaoda/stats-paper-writing-agent-skills](https://github.com/fuhaoda/stats-paper-writing-agent-skills) |
| **07** | [AI-Research-SKILLs](skills/07-Orchestra-Research-AI-Research-SKILLs/) | 출판용 ML 그림, LaTeX, 인용 검증 | 🛠️ | 3 | [Orchestra-Research/AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-Research-SKILLs) |
| **08** | [latex-document-skill](skills/08-ndpvt-web-latex-document-skill/) | 임의의 LaTeX 문서를 PDF로 생성/컴파일 | 🛠️ | 1 | [ndpvt-web/latex-document-skill](https://github.com/ndpvt-web/latex-document-skill) |
| **09** | [awesome-econ-ai](skills/09-meleantonio-awesome-econ-ai-stuff/) | Python 패널 데이터 분석 (`linearmodels`) | 🎯 | 17 | [meleantonio/awesome-econ-ai-stuff](https://github.com/meleantonio/awesome-econ-ai-stuff) |
| **10** | [causal-inference-mixtape](skills/10-Jill0099-causal-inference-mixtape/) | DID / IV / RDD / SCM 템플릿 (Cunningham) | 🎯 | 1 | [Jill0099/causal-inference-mixtape](https://github.com/Jill0099/causal-inference-mixtape) |
| **11** | [compound-science](skills/11-James-Traina-compound-science/) | 정량 사회과학을 위한 베이지안 추정 | 🎯 | 20 | [James-Traina/compound-science](https://github.com/James-Traina/compound-science) |
| **12** | [claude-code-my-workflow](skills/12-pedrohcgs-claude-code-my-workflow/) | 커밋 → PR → 머지 연구 워크플로 (Emory) | 🛠️ | 22 | [pedrohcgs/claude-code-my-workflow](https://github.com/pedrohcgs/claude-code-my-workflow) |
| **13** | [MixtapeTools](skills/13-scunning1975-MixtapeTools/) | Cunningham의 인과추론 툴킷 & 강의 자료 | 🎯 | 5 | [scunning1975/MixtapeTools](https://github.com/scunning1975/MixtapeTools) |
| **14** | [research-starter](skills/14-luischanci-claude-code-research-starter/) | 적절한 진단을 갖춘 R 기반 IV / DiD / RDD | 🎯 | 16 | [luischanci/claude-code-research-starter](https://github.com/luischanci/claude-code-research-starter) |
| **15** | [social-science-research](skills/15-Felpix-Studios-social-science-research/) | R 또는 Python 엔드투엔드 데이터 분석 | 🎯 | 12 | [Felpix-Studios/social-science-research](https://github.com/Felpix-Studios/social-science-research) |
| **16** | [clo-author](skills/16-hsantanna88-clo-author/) | 멀티 에이전트 데이터 분석 (R / Stata / Python) | 🎯 | 10 | [hsantanna88/clo-author](https://github.com/hsantanna88/clo-author) |
| **17** | [DAAF](skills/17-DAAF-Contribution-Community-daaf/) | 보안을 고려한 에이전트 프레임워크 (32개 거부 규칙) | 🛠️ | 35 | [DAAF-Contribution-Community/daaf](https://github.com/DAAF-Contribution-Community/daaf) |
| **18** | [stata-accounting](skills/18-jusi-aalto-stata-accounting-research/) | 126편의 *JAR* 논문에서 검증된 Stata 패턴 | 🎯 | 1 | [jusi-aalto/stata-accounting-research](https://github.com/jusi-aalto/stata-accounting-research) |
| **19** | [vera-economic-intelligence](skills/19-CuellarC05-vera-economic-intelligence/) | 경제 인텔리전스 / 정책 연구 워크플로 | 🎯 | 5 | [CuellarC05/vera-economic-intelligence](https://github.com/CuellarC05/vera-economic-intelligence) |
| **20** | [python-econ-skill](skills/20-wenddymacro-python-econ-skill/) | DSGE / HANK & 정량 경제 계산 | 🎯 | 1 | [wenddymacro/python-econ-skill](https://github.com/wenddymacro/python-econ-skill) |
| **21** | [AI-research-feedback](skills/21-claesbackman-AI-research-feedback/) | AI 동료 평가로 구조화된 피드백 생성 | 📑 | 5 | [claesbackman/AI-research-feedback](https://github.com/claesbackman/AI-research-feedback) |
| **22** | [christopherkenny-skills](skills/22-christopherkenny-skills/) | Quarto(`.qmd`)용 APSA 스타일 검사기 | ✍️ | 11 | [christopherkenny/skills](https://github.com/christopherkenny/skills) |
| **23** | [baygent](skills/23-Learning-Bayesian-Statistics-baygent-skills/) | 가드레일을 갖춘 PyMC / ArviZ 베이지안 워크플로 | 🎯 | 2 | [Learning-Bayesian-Statistics/baygent-skills](https://github.com/Learning-Bayesian-Statistics/baygent-skills) |
| **24** | [academic-research-skills](skills/24-Imbad0202-academic-research-skills/) | 5인 심사위원 다관점 논문 리뷰 | 📑 | 4 | [Imbad0202/academic-research-skills](https://github.com/Imbad0202/academic-research-skills) |
| **25** | [Diverga](skills/25-HosungYou-Diverga/) | 연구 질문 정련기 (모드 붕괴 방지) | 📚 | 34 | [HosungYou/Diverga](https://github.com/HosungYou/Diverga) |
| **26** | [scholar](skills/26-Data-Wise-scholar/) | 통계 알고리즘 설계 & 문서화 | 🎯 | 17 | [Data-Wise/claude-plugins](https://github.com/Data-Wise/claude-plugins) |
| **27** | [my_claude_skills](skills/27-dariia-m-my_claude_skills/) | 경제학 초록 작성 가이드 | ✍️ | 6 | [dariia-m/my_claude_skills](https://github.com/dariia-m/my_claude_skills) |
| **28** | [paper-replicate-agent](skills/28-maxwell2732-paper-replicate-agent-demo/) | 논문 재현 에이전트 데모 | 📑 | 11 | [maxwell2732/paper-replicate-agent-demo](https://github.com/maxwell2732/paper-replicate-agent-demo) |
| **29** | [project20XXy](skills/29-quarcs-lab-project20XXy/) | 재현 가능한 원고 + 노트북 프로젝트 | 📑 | 24 | [quarcs-lab/project20XXy](https://github.com/quarcs-lab/project20XXy) |
| **30** | [zirui-song-claude-skills](skills/30-zirui-song-claude-skills/) | Zirui Song의 연구 보조 Claude 스킬 모음 | 🛠️ | 6 | [zirui-song/claude-skills](https://github.com/zirui-song/claude-skills) |
| **31** | [claude-code-skills](skills/31-thalysandratos-claude-code-skills/) | Python 패널 데이터 분석 | 🎯 | 13 | [thalysandratos/claude-code-skills](https://github.com/thalysandratos/claude-code-skills) |
| **32** | [stata-skill](skills/32-dylantmoore-stata-skill/) | 고성능 Stata C/C++ 플러그인 | 🛠️ | 3 | [dylantmoore/stata-skill](https://github.com/dylantmoore/stata-skill) |
| **33** | [claude-scholar](skills/33-Galaxy-Dawn-claude-scholar/) | 전체 연구 라이프사이클: 발상 → 리뷰 → 실험 → 응답 | 🚀 | 47 | [Galaxy-Dawn/claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar) |
| **34** | [research-companion](skills/34-andrehuang-research-companion/) | 연구 방향 브레인스토밍, 평가 & 결정 | 📚 | 1 | [andrehuang/research-companion](https://github.com/andrehuang/research-companion) |
| **35** | [academic-writing-skills](skills/35-bahayonghang-academic-writing-skills/) | 학회 맞춤형 산업 AI 문헌 조사 | 📚 | 5 | [bahayonghang/academic-writing-skills](https://github.com/bahayonghang/academic-writing-skills) |
| **36** | [literature-review-skill](skills/36-taoyunudt-literature-review-skill/) | 전체 문헌 검토 워크플로 (중국어) | 📚 | 1 | [taoyunudt/literature-review-skill](https://github.com/taoyunudt/literature-review-skill) |
| **37** | [IlanStrauss-ai-skills](skills/37-IlanStrauss-ai-skills/) | Ilan Strauss의 경제학 연구 AI 워크플로 | 🎯 | 1 | [IlanStrauss/ai-skills](https://github.com/IlanStrauss/ai-skills) |
| **38** | [academic-proofreader](skills/38-peternka-academic-proofreader/) | 학술 교정 | ✍️ | 1 | [peternka/academic_proofreader](https://github.com/peternka/academic_proofreader) |
| **39** | [marginaleffects](skills/39-vincentarelbundock-marginaleffects/) | 예측, 기울기 & 비교 (R / Python) | 🎯 | 1 | [vincentarelbundock/marginaleffects](https://github.com/vincentarelbundock/marginaleffects) |
| **40** | [pyfixest](skills/40-py-econometrics-pyfixest/) | Python의 빠른 고정효과 추정 | 🎯 | 1 | [py-econometrics/pyfixest](https://github.com/py-econometrics/pyfixest) |
| **41** | [sewage-econometrics-check](skills/41-sticerd-eee-sewage-econometrics-check/) | 10단계 점검 재현 패키지 감사 | 📑 | 22 | [sticerd-eee/sewage](https://github.com/sticerd-eee/sewage) |
| **42** | [ARIS](skills/42-wanshuiyin-ARIS/) | 자율 "수면 중 연구" 에이전트, 엔드투엔드 | 🚀 | 42 | [wanshuiyin/Auto-claude-code-research-in-sleep](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) |
| **43** | [research-plugins](skills/43-wentorai-research-plugins/) | 478개 연구 플러그인: 데이터 시각화, 도메인, 인프라 | 🛠️ | 478 | [wentorai/research-plugins](https://github.com/wentorai/research-plugins) |
| **44** | [humanizer_academic](skills/44-matsuikentaro1-humanizer_academic/) | 의학/학술 원고 탈AI화 (34개 패턴) | ✍️ | 1 | [matsuikentaro1/humanizer_academic](https://github.com/matsuikentaro1/humanizer_academic) |
| **45** | [deslop](skills/45-stephenturner-skill-deslop/) | AI 글쓰기 패턴 제거 (5차원 채점) | ✍️ | 1 | [stephenturner/skill-deslop](https://github.com/stephenturner/skill-deslop) |
| **46** | [stop-slop](skills/46-hardikpandya-stop-slop/) | 3계층 AI 흔적 탐지 & 재작성 | ✍️ | 1 | [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) |
| **47** | [avoid-ai-writing](skills/47-conorbronsdon-avoid-ai-writing/) | 감사 → 재작성 → 재감사 AI 흔적 (감사 추적) | ✍️ | 1 | [conorbronsdon/avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing) |
| ⭐ **48** | **[de-AIGC-skills](skills/48-de-AIGC-skills/)** 🇨🇳🇬🇧 | 중·영 이중언어 학술 탈AIGC + 워터마크 제거 레이어 (Turnitin AI / GPTZero / CNKI / Wanfang · 비가시 유니코드 / C2PA / docx 메타데이터) | ✍️ | 1 | [⭐ 이 저장소](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| **49** | [humanize-chinese](skills/49-voidborne-d-humanize-chinese/) | AI 생성 중국어 텍스트 탐지 & 인간화 | ✍️ | 1 | [swaylq/humanize-chinese](https://github.com/swaylq/humanize-chinese) |
| ⭐ **50** | **[AER-skills](skills/50-brycewang-aer-skills/)** 📕 | Top-5 경제학 투고 스택: 식별 → 강건성 → R&R | 🚀 | 9 | [brycewang-stanford/AER-skills](https://github.com/brycewang-stanford/AER-skills) |
| **51** | [CausalPy](skills/51-pymc-labs-CausalPy/) | 베이지안 준실험 (PyMC Labs) | 🎯 | 3 | [pymc-labs/CausalPy](https://github.com/pymc-labs/CausalPy) |
| **52** | [slr-prisma](skills/52-keemanxp-slr-prisma/) | 체계적 문헌 검토, PRISMA 2020 | 📚 | 1 | [keemanxp/slr-prisma](https://github.com/keemanxp/slr-prisma) |
| **53** | [thematic-analysis](skills/53-keemanxp-thematic-analysis-skill/) | Braun & Clarke 6단계 질적 주제 분석 | 📚 | 1 | [keemanxp/thematic-analysis-skill](https://github.com/keemanxp/thematic-analysis-skill) |
| **54** | [open-science-skills](skills/54-scdenney-open-science-skills/) | 인용 일치, DOI & 주장-근거 감사 | 📑 | 24 | [scdenney/open-science-skills](https://github.com/scdenney/open-science-skills) |
| **55** | [r-skills](skills/55-ab604-claude-code-r-skills/) | `brms`를 이용한 R 베이지안 추론 | 🎯 | 8 | [ab604/claude-code-r-skills](https://github.com/ab604/claude-code-r-skills) |
| **56** | [econ-writing-skill](skills/56-hanlulong-econ-writing-skill/) | 50개 이상 최고 가이드를 종합한 경제학 글쓰기 | ✍️ | 1 | [hanlulong/econ-writing-skill](https://github.com/hanlulong/econ-writing-skill) |
| **57** | [edgartools](skills/57-dgunning-edgartools/) | SEC 공시 조회 & 분석 | 🛠️ | 1 | [dgunning/edgartools](https://github.com/dgunning/edgartools) |
| **58** | [econstack](skills/58-charlescoverdale-econstack/) | 정책 브리핑 노트 (UK GES / AU Treasury) | ✍️ | 7 | [charlescoverdale/econstack](https://github.com/charlescoverdale/econstack) |
| **59** | [openalex-skill](skills/59-shiquda-openalex-skill/) | OpenAlex로 2억 4천만+ 학술 저작물 조회 | 📚 | 1 | [shiquda/openalex-skill](https://github.com/shiquda/openalex-skill) |
| **60** | [superpapers](skills/60-regisely-superpapers/) | 종합 실증 연구 지원 스위트 | 📚 | 16 | [regisely/superpapers](https://github.com/regisely/superpapers) |
| **61** | [research-methods](skills/61-phdemotions-research-methods/) | 사전 등록에 맞춘 확증적 검정 | 🎯 | 9 | [phdemotions/research-methods](https://github.com/phdemotions/research-methods) |
| **62** | [citation-checker](skills/62-PHY041-claude-skill-citation-checker/) | CrossRef / S2 / OpenAlex 대비 인용 검증 | 📑 | 1 | [PHY041/claude-skill-citation-checker](https://github.com/PHY041/claude-skill-citation-checker) |
| **63** | [scientific-agent-skills](skills/63-tondevrel-scientific-agent-skills/) | DoWhy 식별–추정–반증 프레임워크 | 🎯 | 2 | [tondevrel/scientific-agent-skills](https://github.com/tondevrel/scientific-agent-skills) |
| **64** | [mcp-stata](skills/64-tmonk-mcp-stata/) | 20개 Stata 인과추론 & 재현 스킬 | 🎯 | 20 | [tmonk/mcp-stata](https://github.com/tmonk/mcp-stata) |
| **65** | [game-theory-paper-writer](skills/65-game-theory-paper-writer/) | 게임이론 논문 생성 & 스트레스 테스트 | ✍️ | 1 | [이 저장소 PR #17](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/pull/17) |
| **66** | [empirical-research-skills](skills/66-zheng-siyao-empirical-research-skills/) | 대규모 패널을 위한 R 성능 최적화 | 🛠️ | 7 | [SiyaoZheng/ai4ss-skills](https://github.com/SiyaoZheng/ai4ss-skills) |
| **67** | [econfin-workflow-toolkit](skills/67-econfin-workflow-toolkit/) | 중국 기업재무 실증 워크플로, 제안서 → 논문 | 🚀 | 46 | [이 저장소 PR #22](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/pull/22) |
| **68** | [research-productivity-skills](skills/68-research-productivity-skills/) | 논문 검색, SSRN, DOI 조회, 다운로드 | 🛠️ | 5 | [이 저장소 PR #21](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/pull/21) |
| ⭐ **69** | **[Paper-WorkFlow](skills/69-Paper-WorkFlow/)** 🧭 | 사회과학 파이프라인 전체를 연결하는 메타 오케스트레이터 | 🚀 | 1 | [brycewang-stanford/Paper-WorkFlow](https://github.com/brycewang-stanford/Paper-WorkFlow) |
| **70** | [ssci-polish](skills/70-ssci-polish/) | SSCI/SCI 영어 논문 언어 폴리싱(문법·가독성·학술 톤) | ✍️ | 1 | [⭐ 이 저장소](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| ⭐ **71** | **[lit-review-agent-tools](skills/71-brycewang-lit-review-agent-tools/)** 🔍 | 문헌 리뷰 도구 선택 및 실행(MinerU / PaperQA2 / ASReview / STORM / MCP 서버) | 📚 | 1 | [brycewang-stanford/lit-review-agent-tools](https://github.com/brycewang-stanford/lit-review-agent-tools) |
| ⭐ **72** | **[Kaggle Research](skills/72-kaggle-research/)** 🧪 | 공식 CLI 기반의 안전하고 감사 가능한 Kaggle 검색 및 제한된 공개 데이터 다운로드 | 🛠️ | 1 | [⭐ 이 저장소](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| ⭐ **73** | **[p-hacking-skills](skills/73-brycewang-p-hacking-skills/)** 🔬 | 실제 효과가 0인 데이터에서 계측된 사양 탐색 — 갈림길 지도, 탐색을 반영한 '정직한' p값, p-curve 탐지, 사전등록 면역화 (교육·감사용) | 📑 | 11 | [brycewang-stanford/p-hacking-skills](https://github.com/brycewang-stanford/p-hacking-skills) |
| ⭐ **74** | **[spss-amos-sem](skills/74-brycewang-spss-amos-sem/)** 📋 | 설문 데이터 구조방정식 전 과정(SPSS + AMOS) — 정제, 신뢰도, EFA, CFA(CR / AVE / HTMT), 구조모형, bootstrap 매개, 다집단, PROCESS; SPSS 신택스·AMOS 프로그램·중국어 삼선표 자동 생성 | 📑 | 1 | [⭐ 이 저장소](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |
| ⭐ **75** | **[identification-strategy](skills/75-brycewang-identification-strategy/)** 🧭 | 추정 전에 인과 식별 전략 선택 — 처치 배정 방식을 기준으로 15개 연구 설계를 선별하고, 주장된 설계를 데이터와 대조한 뒤 설계 카드를 반환(식별 불가능하면 그렇게 답함) | 🎯 | 1 | [⭐ 이 저장소](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) |

> ⭐ **우리가 직접 구축한 척추:** [StatsPAI](skills/00-Full-empirical-analysis-skill_StatsPAI/) (인과 엔진) · 명시적 [Python](skills/00.1-Full-empirical-analysis-skill_Python/) / [Stata](skills/00.2-Full-empirical-analysis-skill_Stata/) / [R](skills/00.3-Full-empirical-analysis-skill_R/) 전체 파이프라인 포트 · [AER-skills](skills/50-brycewang-aer-skills/) (top-5 투고 스택) · [de-AIGC-skills](skills/48-de-AIGC-skills/) · [Paper-WorkFlow](skills/69-Paper-WorkFlow/) (메타 오케스트레이터). 이들이 AERS의 척추입니다 — 전체 비교는 [플래그십 파이프라인 스킬 ↓](#플래그십-파이프라인-스킬)에서 확인하세요. 용도별로 둘러보고 싶으신가요? [동일한 79개를 하는 일별로 정리 ↓](#79개-컬렉션--용도별-분류)를 참고하세요.

**실증 연구 전문가를 위한 에이전트 스킬 배포판.** 마케팅용 목록이 아닙니다 — 본 저장소에 **1,152개의 스킬을 직접 벤더링하고 카탈로그화**했으며, **수치 벤치마크, eval 하니스, 보안 감사, CI**로 감쌌고, 여기에 더 넓은 생태계의 **119개 저장소에 걸친 23,000개 이상의 스킬**을 정리한 큐레이션 지도를 더했습니다.

AERS는 두 가지를 동시에 제공합니다: (1) 완전한 실증 파이프라인 — 데이터 정제 → 식별 → 추정 → 강건성 → 표/그림 → 투고 가능한 초안 — 을 실행하는 소수의 **자체 제작 플래그십 스킬**, 그리고 (2) 연구 워크플로 단계별로 정리한, **큐레이션되고 보안을 고려한** 실증 연구 스킬 생태계 카탈로그입니다. 차별점은 개수가 아니라, 플래그십의 동작이 단지 주장에 그치지 않고 **알려진 정답에 대해 검증된다**는 점입니다.

> [!NOTE]
> **이름이 변경되었습니다.** 이 프로젝트는 이전에 *Awesome Agent Skills for Empirical Research*였습니다. GitHub가 옛 URL을 자동으로 리디렉션하지만, 로컬 remote를 업데이트해 주세요:
> ```bash
> git remote set-url origin https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills.git
> ```

---

## 목차

- [**전체 79개 스킬 컬렉션 한눈에 보기** (전체 `00 → 75` 인덱스)](#전체-79개-스킬-컬렉션-한눈에-보기)
  - [79개 컬렉션, 하는 일별 분류](#79개-컬렉션--용도별-분류)
- [당신이 실제로 얻는 것 (정확한 숫자)](#당신이-실제로-얻는-것-정확한-숫자)
- [2분 만에 직접 검증하기](#2분-만에-직접-검증하기)
- [왜 신뢰할 수 있는가 — 세 개의 신뢰 층위](#왜-신뢰할-수-있는가--세-개의-신뢰-층위)
- [플래그십 파이프라인 스킬](#플래그십-파이프라인-스킬)
- [여기서 시작 — 30초 안에 스킬 고르기](#여기서-시작--30초-안에-스킬-고르기)
- [23K 스킬 더미 그 이상인 이유](#23k-스킬-더미-그-이상인-이유)
- [전체 지형 둘러보기](#전체-지형-둘러보기)
  - [연구 단계별](#연구-단계별)
  - [종합 스킬 스위트](#종합-스킬-스위트)
  - [Anti-AIGC 탐지 & 학술 글 탈AI화](#anti-aigc-탐지--학술-글-탈ai화)
  - [도구 카탈로그 (tools/)](#도구-카탈로그-tools--자동화-실증--인과추론-도구)
  - [멀티 에이전트 시스템 · MCP 서버 · 플랫폼 · 학습 자료](#멀티-에이전트-시스템--mcp-서버--플랫폼--학습-자료)
- [보안](#보안)
- [변경 이력](#변경-이력)
- [기여 & 인용](#기여--인용)

---

## 79개 컬렉션 · 용도별 분류

> 상단의 [순차 인덱스 ↑](#전체-79개-스킬-컬렉션-한눈에-보기)와 동일한 **79개 컬렉션 · 1,152개 스킬**을 — 여기서는 **연구 목적별로** 재정렬했으므로, 작업 중인 단계로 바로 훑어볼 수 있습니다. **⭐ = 자체 제작**(Stanford REAP × StatsPAI)이며, 나머지는 모두 큐레이션하고 보안 감사를 거친 커뮤니티 작업물입니다.

**🚀 전체 파이프라인 플래그십 & 오케스트레이터** — *한 번의 호출, 실증 루프 전체*

| 컬렉션 | 하는 일 | 스킬 |
|---|---|---:|
| ⭐ **[`00` · StatsPAI](skills/00-Full-empirical-analysis-skill_StatsPAI/)** 🔥 | 에이전트 네이티브 Python **DSL** — 단 하나의 `sp.causal(...)`로 DID/RD/IV/SCM/DML 실행 | 1 |
| ⭐ **[`00.1` · Python](skills/00.1-Full-empirical-analysis-skill_Python/)** 📘 | 명시적 스택: `pandas` · `statsmodels` · `linearmodels` · `pyfixest` | 1 |
| ⭐ **[`00.2` · Stata](skills/00.2-Full-empirical-analysis-skill_Stata/)** 📊 | `reghdfe` · `ivreg2` · `csdid` · `sdid` · `rdrobust` 재현 팩 | 1 |
| ⭐ **[`00.3` · R](skills/00.3-Full-empirical-analysis-skill_R/)** 📗 | tidyverse · `fixest` · `did` · `HonestDiD`, Quarto로 렌더링 | 1 |
| [`33` · claude-scholar](skills/33-Galaxy-Dawn-claude-scholar/) | 전체 연구 라이프사이클: 발상 → 리뷰 → 실험 → 응답 | 47 |
| [`42` · ARIS](skills/42-wanshuiyin-ARIS/) | 자율 "수면 중 연구" 에이전트, 엔드투엔드 | 42 |
| ⭐ **[`50` · AER-skills](skills/50-brycewang-aer-skills/)** 📕 | Top-5 경제학 투고 스택: 식별 → 강건성 → R&R | 9 |
| [`67` · econfin-workflow-toolkit](skills/67-econfin-workflow-toolkit/) | 중국 기업재무 실증 워크플로, 제안서 → 논문 | 46 |
| ⭐ **[`69` · Paper-WorkFlow](skills/69-Paper-WorkFlow/)** | 사회과학 파이프라인 전체를 연결하는 메타 오케스트레이터 | 1 |

**🎯 인과추론 & 계량경제** — *AERS의 방법론적 핵심*

| 컬렉션 | 하는 일 | 스킬 |
|---|---|---:|
| [`09` · awesome-econ-ai](skills/09-meleantonio-awesome-econ-ai-stuff/) | Python 패널 데이터 분석 (`linearmodels`) | 17 |
| [`10` · causal-inference-mixtape](skills/10-Jill0099-causal-inference-mixtape/) | DID / IV / RDD / SCM 템플릿 (Cunningham) | 1 |
| [`11` · compound-science](skills/11-James-Traina-compound-science/) | 정량 사회과학을 위한 베이지안 추정 | 20 |
| [`13` · MixtapeTools](skills/13-scunning1975-MixtapeTools/) | Cunningham의 인과추론 툴킷 & 강의 자료 | 5 |
| [`14` · research-starter](skills/14-luischanci-claude-code-research-starter/) | 적절한 진단을 갖춘 R 기반 IV / DiD / RDD | 16 |
| [`15` · social-science-research](skills/15-Felpix-Studios-social-science-research/) | R 또는 Python 엔드투엔드 데이터 분석 | 12 |
| [`16` · clo-author](skills/16-hsantanna88-clo-author/) | 멀티 에이전트 데이터 분석 (R / Stata / Python) | 10 |
| [`18` · stata-accounting](skills/18-jusi-aalto-stata-accounting-research/) | 126편의 *JAR* 논문에서 검증된 Stata 패턴 | 1 |
| [`19` · vera-economic-intelligence](skills/19-CuellarC05-vera-economic-intelligence/) | 경제 인텔리전스 / 정책 연구 워크플로 | 5 |
| [`20` · python-econ-skill](skills/20-wenddymacro-python-econ-skill/) | DSGE / HANK & 정량 경제 계산 | 1 |
| [`23` · baygent](skills/23-Learning-Bayesian-Statistics-baygent-skills/) | 가드레일을 갖춘 PyMC / ArviZ 베이지안 워크플로 | 2 |
| [`26` · scholar](skills/26-Data-Wise-scholar/) | 통계 알고리즘 설계 & 문서화 | 17 |
| [`31` · claude-code-skills](skills/31-thalysandratos-claude-code-skills/) | Python 패널 데이터 분석 | 13 |
| [`37` · IlanStrauss-ai-skills](skills/37-IlanStrauss-ai-skills/) | Ilan Strauss의 경제학 연구 AI 워크플로 | 1 |
| [`39` · marginaleffects](skills/39-vincentarelbundock-marginaleffects/) | 예측, 기울기 & 비교 (R / Python) | 1 |
| [`40` · pyfixest](skills/40-py-econometrics-pyfixest/) | Python의 빠른 고정효과 추정 | 1 |
| [`51` · CausalPy](skills/51-pymc-labs-CausalPy/) | 베이지안 준실험 (PyMC Labs) | 3 |
| [`55` · r-skills](skills/55-ab604-claude-code-r-skills/) | `brms`를 이용한 R 베이지안 추론 | 8 |
| [`61` · research-methods](skills/61-phdemotions-research-methods/) | 사전 등록에 맞춘 확증적 검정 | 9 |
| [`63` · scientific-agent-skills](skills/63-tondevrel-scientific-agent-skills/) | DoWhy 식별–추정–반증 프레임워크 | 2 |
| [`64` · mcp-stata](skills/64-tmonk-mcp-stata/) | 20개 Stata 인과추론 & 재현 스킬 | 20 |
| ⭐ **[`74` · spss-amos-sem](skills/74-brycewang-spss-amos-sem/)** 📋 | 설문 SEM(SPSS + AMOS): 신뢰도·타당도, CFA, 매개, PROCESS | 1 |
| ⭐ **[`75` · identification-strategy](skills/75-brycewang-identification-strategy/)** 🧭 | 식별 전략 선택: 배정 방식, 반사실, 가정, 데이터 대조, 설계 카드 | 1 |

**📚 문헌, 읽기 & 연구 설계** — *질문에서 근거 기반까지*

| 컬렉션 | 하는 일 | 스킬 |
|---|---|---:|
| [`02` · research-skills](skills/02-luwill-research-skills/) | 의료영상 리뷰, 제안서, 논문→슬라이드 변환 | 3 |
| [`03` · scientific-skills](skills/03-K-Dense-AI-claude-scientific-skills/) | 가설 생성 + 28개 과학 데이터베이스 | 4 |
| [`05` · research-superpower](skills/05-kthorn-research-superpower/) | 체계적 검색, 스크리닝 & 인용 추적 | 10 |
| [`25` · Diverga](skills/25-HosungYou-Diverga/) | 연구 질문 정련기 (모드 붕괴 방지) | 34 |
| [`34` · research-companion](skills/34-andrehuang-research-companion/) | 연구 방향 브레인스토밍, 평가 & 결정 | 1 |
| [`35` · academic-writing-skills](skills/35-bahayonghang-academic-writing-skills/) | 학회 맞춤형 산업 AI 문헌 조사 | 5 |
| [`36` · literature-review-skill](skills/36-taoyunudt-literature-review-skill/) | 전체 문헌 검토 워크플로 (중국어) | 1 |
| [`52` · slr-prisma](skills/52-keemanxp-slr-prisma/) | 체계적 문헌 검토, PRISMA 2020 | 1 |
| [`53` · thematic-analysis](skills/53-keemanxp-thematic-analysis-skill/) | Braun & Clarke 6단계 질적 주제 분석 | 1 |
| [`59` · openalex-skill](skills/59-shiquda-openalex-skill/) | OpenAlex로 2억 4천만+ 학술 저작물 조회 | 1 |
| [`60` · superpapers](skills/60-regisely-superpapers/) | 종합 실증 연구 지원 스위트 | 16 |
| ⭐ **[`71` · lit-review-agent-tools](skills/71-brycewang-lit-review-agent-tools/)** 🔍 | 문헌 리뷰 도구 선택 및 실행(MinerU / PaperQA2 / ASReview / STORM / MCP) | 1 |

**✍️ 글쓰기, 편집 & 탈AIGC** — *초안 작성, 다듬기, AI 탐지 통과*

| 컬렉션 | 하는 일 | 스킬 |
|---|---|---:|
| [`01` · academic-paper-skills](skills/01-lishix520-academic-paper-skills/) | 개요 → 원고 작성 + 7차원 심사위원 시뮬레이션 | 2 |
| [`04` · scientific-writer](skills/04-K-Dense-AI-claude-scientific-writer/) | 인용 관리 + 과학 글쓰기 | 8 |
| [`06` · stats-paper-writing](skills/06-fuhaoda-stats-paper-writing/) | 엔드투엔드 LaTeX 통계 논문 작성 | 1 |
| [`22` · christopherkenny-skills](skills/22-christopherkenny-skills/) | Quarto(`.qmd`)용 APSA 스타일 검사기 | 11 |
| [`27` · my_claude_skills](skills/27-dariia-m-my_claude_skills/) | 경제학 초록 작성 가이드 | 6 |
| [`38` · academic-proofreader](skills/38-peternka-academic-proofreader/) | 학술 교정 | 1 |
| [`44` · humanizer_academic](skills/44-matsuikentaro1-humanizer_academic/) | 의학/학술 원고 탈AI화 (34개 패턴) | 1 |
| [`45` · deslop](skills/45-stephenturner-skill-deslop/) | AI 글쓰기 패턴 제거 (5차원 채점) | 1 |
| [`46` · stop-slop](skills/46-hardikpandya-stop-slop/) | 3계층 AI 흔적 탐지 & 재작성 | 1 |
| [`47` · avoid-ai-writing](skills/47-conorbronsdon-avoid-ai-writing/) | 감사 → 재작성 → 재감사 AI 흔적 (감사 추적) | 1 |
| ⭐ **[`48` · de-AIGC-skills](skills/48-de-AIGC-skills/)** 🇨🇳🇬🇧 | 중·영 이중언어 학술 탈AIGC + 워터마크 제거 레이어 (Turnitin AI / GPTZero / CNKI / Wanfang · 비가시 유니코드 / C2PA / docx 메타데이터) | 1 |
| [`70` · ssci-polish](skills/70-ssci-polish/) | SSCI/SCI 영어 논문 언어 폴리싱 | 1 |
| [`49` · humanize-chinese](skills/49-voidborne-d-humanize-chinese/) | AI 생성 중국어 텍스트 탐지 & 인간화 | 1 |
| [`56` · econ-writing-skill](skills/56-hanlulong-econ-writing-skill/) | 50개 이상 최고 가이드를 종합한 경제학 글쓰기 | 1 |
| [`58` · econstack](skills/58-charlescoverdale-econstack/) | 정책 브리핑 노트 (UK GES / AU Treasury) | 7 |
| [`65` · game-theory-paper-writer](skills/65-game-theory-paper-writer/) | 게임이론 논문 생성 & 스트레스 테스트 | 1 |

**📑 인용, 재현 & 동료 심사** — *검증 가능하고 재현 가능하게*

| 컬렉션 | 하는 일 | 스킬 |
|---|---|---:|
| [`21` · AI-research-feedback](skills/21-claesbackman-AI-research-feedback/) | AI 동료 평가로 구조화된 피드백 생성 | 5 |
| [`24` · academic-research-skills](skills/24-Imbad0202-academic-research-skills/) | 5인 심사위원 다관점 논문 리뷰 | 4 |
| [`28` · paper-replicate-agent](skills/28-maxwell2732-paper-replicate-agent-demo/) | 논문 재현 에이전트 데모 | 11 |
| [`29` · project20XXy](skills/29-quarcs-lab-project20XXy/) | 재현 가능한 원고 + 노트북 프로젝트 | 24 |
| [`41` · sewage-econometrics-check](skills/41-sticerd-eee-sewage-econometrics-check/) | 10단계 점검 재현 패키지 감사 | 22 |
| [`54` · open-science-skills](skills/54-scdenney-open-science-skills/) | 인용 일치, DOI & 주장-근거 감사 | 24 |
| [`62` · citation-checker](skills/62-PHY041-claude-skill-citation-checker/) | CrossRef / S2 / OpenAlex 대비 인용 검증 | 1 |
| ⭐ **[`73` · p-hacking-skills](skills/73-brycewang-p-hacking-skills/)** 🔬 | 사양 탐색의 측정과 감사: 정직한 p값, p-curve, 사전등록 | 11 |

**🛠️ 데이터, 도구 & 인프라** — *파이프라인 아래의 배관*

| 컬렉션 | 하는 일 | 스킬 |
|---|---|---:|
| [`07` · AI-Research-SKILLs](skills/07-Orchestra-Research-AI-Research-SKILLs/) | 출판용 ML 그림, LaTeX, 인용 검증 | 3 |
| [`08` · latex-document-skill](skills/08-ndpvt-web-latex-document-skill/) | 임의의 LaTeX 문서를 PDF로 생성/컴파일 | 1 |
| [`12` · claude-code-my-workflow](skills/12-pedrohcgs-claude-code-my-workflow/) | 커밋 → PR → 머지 연구 워크플로 (Emory) | 22 |
| [`17` · DAAF](skills/17-DAAF-Contribution-Community-daaf/) | 보안을 고려한 에이전트 프레임워크 (32개 거부 규칙) | 35 |
| [`30` · zirui-song-claude-skills](skills/30-zirui-song-claude-skills/) | Zirui Song의 연구 보조 Claude 스킬 모음 | 6 |
| [`32` · stata-skill](skills/32-dylantmoore-stata-skill/) | 고성능 Stata C/C++ 플러그인 | 3 |
| [`43` · research-plugins](skills/43-wentorai-research-plugins/) | 478개 연구 플러그인: 데이터 시각화, 도메인, 인프라 | 478 |
| [`57` · edgartools](skills/57-dgunning-edgartools/) | SEC 공시 조회 & 분석 | 1 |
| [`66` · empirical-research-skills](skills/66-zheng-siyao-empirical-research-skills/) | 대규모 패널을 위한 R 성능 최적화 | 7 |
| [`68` · research-productivity-skills](skills/68-research-productivity-skills/) | 논문 검색, SSRN, DOI 조회, 다운로드 | 5 |

---

## 당신이 실제로 얻는 것 (정확한 숫자)

이 README의 숫자는 정직하고 혼동 없이 명확하게 유지됩니다. "벤더링(Vendored)"은 파일이 본 저장소 안에 있고 생성된 카탈로그로 추적된다는 뜻이고, "카탈로그화된 생태계(cataloged ecosystem)"는 외부 저장소에 대한 큐레이션 링크를 뜻합니다.

| 무엇인가 | 개수 | 사실 출처 |
|---|---:|---|
| **본 저장소에 벤더링**되어 카탈로그화된 스킬 | **1,152** | [`catalog/skills.json`](catalog/skills.json) |
| 벤더링된 **컬렉션(collections)** | **79** | [`catalog/skills.json`](catalog/skills.json) · [79개 전체 한눈에 보기 ↑](#전체-79개-스킬-컬렉션-한눈에-보기) |
| **자체 제작 플래그십** 전체 파이프라인 스킬 (StatsPAI DSL + 명시적 Python/Stata/R) | **4** | [`skills/00*`](skills/) |
| 매 실행마다 데이터에서 gold 값을 재계산하는 수치 **벤치마크 과제** | **19** | [`benchmark/`](benchmark/) |
| 행동 수준 **eval 시나리오 / 루브릭 항목** | **43 / 223** | [`eval-harness/`](eval-harness/) |
| 그중 **정답과 오답을 구분함이 입증된** 시나리오(pass/fail 픽스처 자체 검사) | **10**(`critical` 7개 전부 포함) | [`eval-harness/fixtures/`](eval-harness/fixtures/) |
| **원본 베이스라인** 보안 감사 (컬렉션 / 파일) | **52 / 2,940+**, 52/52 CLEAN | [`SECURITY-SCAN-REPORT.md`](SECURITY-SCAN-REPORT.md) |
| **더 넓은 생태계**의 큐레이션 지도 | **23,000+ 스킬 / 119개 저장소** | 본 README · [`docs/SKILL_CATALOG.md`](docs/SKILL_CATALOG.md) |
| **도구 카탈로그** (`tools/`): 인과/계량 라이브러리, 자율 연구 에이전트, MCP 서버, 인과 발견, 벤치마크 데이터셋 | **334개 도구 / 6개 카테고리** | [`tools/tools.json`](tools/tools.json) · [`tools/CATALOG.md`](tools/CATALOG.md) |

> 보안 감사는 원본 **52개 컬렉션 / 2,940개 파일 베이스라인 (52/52 CLEAN)**을 대상으로 했습니다. 그 베이스라인 이후 벤더링된 스킬은 [`catalog/provenance.json`](catalog/provenance.json), [`docs/LICENSE_AUDIT.md`](docs/LICENSE_AUDIT.md), [`docs/SKILL_AUDIT.md`](docs/SKILL_AUDIT.md)에서 추적됩니다. 높은 신뢰가 필요한 맥락에서 의존하기 전에 `make audit`를 실행하세요. 컬렉션 49–70에 대한 증분 패턴 스캔(2026-07-15)에서는 악성 콘텐츠가 발견되지 않았습니다 — [`SECURITY-SCAN-REPORT.md`](SECURITY-SCAN-REPORT.md)의 부록을 참조하세요.

> 🏁 **자신의 agent로 같은 시험을 볼 수 있습니다.** `pip install -e .` 후 [`aers-score`](aers_score/README.md)로 채점하고 [`docs/EXTERNAL_SCOREBOARD.md`](docs/EXTERNAL_SCOREBOARD.md)에 게시하세요(규칙: [`docs/SCOREBOARD_RULES.md`](docs/SCOREBOARD_RULES.md)). 그 보드의 숫자는 제출자의 자기 보고가 아니라 **같은 채점기로 다시 계산한 값**입니다.

---

## 2분 만에 직접 검증하기

여기서 가장 설득력 있는 것은 숫자가 아니라, 플래그십 파이프라인의 동작을 **API 키나 유료 모델 없이도 확인할 수 있다**는 점입니다. Python 3만 있으면 됩니다:

```bash
git clone --recurse-submodules https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills.git
cd Auto-Empirical-Research-Skills
make check        # repo validation + unit tests + eval lint + numeric benchmark
```

벤치마크가 가장 설득력 있는 부분입니다: **매 실행마다 원본 데이터셋에서 gold 답을 재계산**하므로, 숫자를 하드코딩해 점수 통과를 위조할 수 없습니다. 기본 상태로 다음을 복원합니다:

- **LaLonde (1986) / Dehejia–Wahba (1999)** — 순진한 관찰적 비교는 *부호가 틀린* 값(−$635)을 내놓지만, 공변량 조정이 이를 양수(≈ +$1,548)로 뒤집어 실험 벤치마크(≈ +$1,794)에 가까워집니다.
- **Card (1995)** — 교육 수익률에 대한 IV(0.131)가 OLS(0.075)를 *상회*하며, 1단계 F(13.3)는 숨기지 않고 보고됩니다.
- 여기에 staggered-DID(TWFE 편향 vs. group-time 진실), 샤프 **RDD**, 그리고 **나쁜 통제 / 처치 후 편향** 함정까지 포함됩니다.

파이프라인은 **함정을 드러내고, 오해를 부르는 숫자를 헤드라인으로 내세우지 않으며, 재계산된 진실과 일치할 때**에만 통과합니다. [`benchmark/`](benchmark/)와 [`docs/TRUST.md`](docs/TRUST.md)의 전체 신뢰 개요를 참고하세요.

> 💡 **호스팅된 엔드투엔드 버전을 원하시나요?** 조립을 건너뛰세요 — [**copaper.ai**](https://copaper.ai)가 실증 파이프라인을 대신 실행해 드립니다. 이 카탈로그를 만든 동일한 스탠퍼드 방법론 팀이 함께 구축했습니다.

---

## 왜 신뢰할 수 있는가 — 세 개의 신뢰 층위

| 층위 | 앵커 | 무엇을 가져오는가 |
|---|---|---|
| 🏛️ **학술 혈통** | **[Stanford REAP / SCCEI](https://sccei.fsi.stanford.edu/reap)** — Stanford Center on China's Economy and Institutions | 실증 경제학 방법론에서 꾸준한 출판 실적을 가지고, 응용 인과추론에 깊은 전통을 지닌 연구 센터. |
| 🔧 **엔지니어링 전달** | **[CoPaper.AI](https://copaper.ai)** — 실증 연구 AI 어시스턴트 | Supervisor + 4개 서브 에이전트 아키텍처 뒤에 **20개의 계량 방법론 스킬**(DID / IV / RDD / PSM / DML, …)을 제공하며, 한 문장 트리거와 자동 발표 수준 출력을 지원. |
| ⚙️ **오픈소스 엔진** | **[StatsPAI](https://github.com/brycewang-stanford/StatsPAI)** — 인과추론 엔진 | **1,600개 이상의 함수 · 단 한 줄 `import statspai as sp` · JOSS 게재 · MIT.** CoPaper.AI가 산출하는 모든 DID / IV / RD / SCM 추정은 StatsPAI로 구동되며, 이 카탈로그는 그 생태계의 일부입니다. |

---

## 플래그십 파이프라인 스킬

**동일한 8단계 실증 루프** — *데이터 정제 → 변수 구성 → 기술통계 → 진단 → 추정 → 강건성 → 메커니즘/이질성 → 발표 수준 표 & 그림* — 의 네 가지 병렬 구현에, 투고 및 탈AIGC 스택을 더했습니다. 각각은 **점진적 공개(progressive disclosure)**를 사용합니다: `SKILL.md`에는 얇은 정규 호출 골격만 두고, 단계별 심층 레퍼런스 매뉴얼은 필요할 때만 로드합니다. 이들은 공존하므로, 스택과 사용 사례에 따라 선택하세요.

| 스킬 | 스택 | 가장 적합한 경우 |
|---|---|---|
| **[StatsPAI](skills/00-Full-empirical-analysis-skill_StatsPAI/SKILL.md)** 🔥 | 에이전트 네이티브 Python **DSL** — 단 하나의 `sp.causal(...)`로 루프 실행; 1,600개 이상의 함수, 자기 기술(self-describing) API, 통합 `CausalResult` | DSL을 신뢰할 때 한 번의 에이전트 호출로 전체 파이프라인을 자동화 |
| **[Full Empirical Analysis — Python](skills/00.1-Full-empirical-analysis-skill_Python/SKILL.md)** 📘 | **명시적** 스택: `pandas` · `statsmodels` · `linearmodels` · `pyfixest` · `rdrobust` · `econml` · `causalml` | 교육, 심사위원 수준의 한 줄 한 줄 감사, 완전한 제어가 필요한 엄격한 재현 |
| **[Full Empirical Analysis — Stata](skills/00.2-Full-empirical-analysis-skill_Stata/SKILL.md)** 📊 | 커뮤니티 표준: `reghdfe` · `ivreg2` · `csdid` · `did_imputation` · `sdid` · `rdrobust` · `synth` · `psmatch2` · `boottest` · `esttab` | 심사위원이나 공저자가 Stata 재현 패키지를 요구할 때 (AER/QJE/JPE/ReStud 스타일) |
| **[Full Empirical Analysis — R](skills/00.3-Full-empirical-analysis-skill_R/SKILL.md)** 📗 | 현대적 tidyverse: `fixest` · `did` · `synthdid` · `HonestDiD` · `rdrobust` · `grf` · `DoubleML` · `marginaleffects` · **Quarto** | 단일 `.qmd`로 한 번의 명령에 PDF/HTML/Word로 렌더링하는 재현성 보고서 |
| **[AER-Skills](skills/50-brycewang-aer-skills/)** 📕 | 9개 스킬: 주제 라우팅 → 식별 감사 → 강건성 → 서론 → 표 → 재현 → 투고 → R&R → 오케스트레이터 | Top-5 경제학(AER / AER:Insights / AEJ) 투고: *식별 우선* — 설계가 취약하면 어떤 산문도 구해주지 못함 |
| **[de-aigc-skills](skills/48-de-AIGC-skills/SKILL.md)** 🇨🇳🇬🇧 | 이중언어 패턴 라이브러리(영어 30 + 중국어 28, 2026-10 개정), 결정론적 감사·충실성 스크립트, 6단계 접수→감사→주장-증거→재작성→채점→재검토 루프, 2026 출처(provenance) 레이어 추가 (CJK 안전 비가시 문자·docx / 그림 메타데이터 정리, 통계적 워터마크는 unknown으로 정직하게 보고) | Turnitin AI / GPTZero / CNKI / Wanfang / VIP 투고를 위한 AI 글쓰기 신호 낮추기와 투고 패키지 정리 |
| **[Paper-WorkFlow](skills/69-Paper-WorkFlow/README.md)** 🧭 | **메타 오케스트레이터** — Stage 0–9를 연결: 주제 → 설계 → 데이터 → 추정 → 표/그림 → 초안 → 다듬기 → 탈AIGC → 모의 심사 → 투고 — 기존 스킬과 병렬 서브 에이전트를 디스패치하며 재개 가능한 `workflow_state.json`을 사용 | 완전한 실증 사회과학 논문을 엔드투엔드로 자동 실행 |

> **왜 DSL *과* 명시적 포트를 함께 두는가?** 원샷 DSL을 신뢰할 때는 StatsPAI를 사용하세요; 교육, 감사, 또는 모든 진단을 손수 교체해야 할 때는 00.1/00.2/00.3을 사용하세요. AER-skills는 그렇게 만든 올바른 분석을 합격선까지 끌어올립니다 — 이들은 *서로 다른* 문제를 풀며 조합 가능합니다.

### 백문이 불여일견 — 플래그십 파이프라인의 실제 산출물

아래 세 그림은 저장소에 커밋된 [Card 교육 수익률 복제 데모](demo-StatsPAI-skill/)(StatsPAI 파이프라인 1회 실행: 노트북·데이터·표·복제 패키지 포함)에서 그대로 가져온 것입니다. LaLonde의 4개 스택 비교(Python/R/Stata/StatsPAI)는 [`demo-notebooks/`](demo-notebooks/)에 있습니다.

| 주요 계수 플롯 | 사양 곡선 | 민감도 대시보드 |
|---|---|---|
| ![주요 계수 플롯](demo-StatsPAI-skill/figures/fig3_coefplot_main.png) | ![사양 곡선](demo-StatsPAI-skill/figures/fig5_spec_curve.png) | ![민감도 대시보드](demo-StatsPAI-skill/figures/fig6_sensitivity_dashboard.png) |

> 🧪 **엔드투엔드 복제 실증**: 의존성 없는 명령 하나로 Card & Krueger (1994) 최저임금 DiD를 공식 원자료에서 복제 — 웨이브 평균 자릿수까지 일치, Table 4 계수 완전 일치, 복제 채점기 판정 **PERFECT**(3개 등급 모두 100%). [`demo-notebooks/card-krueger-1994/`](demo-notebooks/card-krueger-1994/) 참조. 같은 형태의 두 번째 복제 — [`demo-notebooks/card-1995-iv/`](demo-notebooks/card-1995-iv/) — 는 Card (1995)의 교육 수익률을 **표준오차까지** 복제합니다: OLS 0.075 (0.003), 2SLS 0.132 (0.055), 1단계 F 13.3, 그리고 'IV > OLS'라는 주장 자체도 명시적으로 검사.
>
> 🔎 온라인 카탈로그(GitHub Pages, 빌드 불필요): **[스킬 검색](https://brycewang-stanford.github.io/Auto-Empirical-Research-Skills/docs/search.html)** · [도구 검색](https://brycewang-stanford.github.io/Auto-Empirical-Research-Skills/docs/tools-search.html) · [사이트 홈](https://brycewang-stanford.github.io/Auto-Empirical-Research-Skills/)

---

## 여기서 시작 — 30초 안에 스킬 고르기

| 목표 | 시작점 |
|---|---|
| 완전한 실증 파이프라인 실행 | [`StatsPAI`](skills/00-Full-empirical-analysis-skill_StatsPAI/SKILL.md) (또는 [Python](skills/00.1-Full-empirical-analysis-skill_Python/SKILL.md) · [Stata](skills/00.2-Full-empirical-analysis-skill_Stata/SKILL.md) · [R](skills/00.3-Full-empirical-analysis-skill_R/SKILL.md)) |
| Top-5 식별 전략을 먼저 감사 | [`aer-identification`](skills/50-brycewang-aer-skills/skills/aer-identification/SKILL.md) |
| AER / AEJ 투고 준비 | [`aer-workflow`](skills/50-brycewang-aer-skills/skills/aer-workflow/SKILL.md) |
| AEA 기준에 맞는 재현 패키지 구축 | [`aer-replication`](skills/50-brycewang-aer-skills/skills/aer-replication/SKILL.md) |
| 실증 논문 초안(영어·중국어)의 AI 글쓰기 신호 낮추기 + 투고 패키지의 출처 마크 정리 | [`de-aigc-skills`](skills/48-de-AIGC-skills/SKILL.md) |

**더 많은 진입로:**

- **어떤 스킬을 쓸지 모르겠다면?** → [`docs/CHOOSING_A_SKILL.md`](docs/CHOOSING_A_SKILL.md) · 패싯 검색: [`docs/search.html`](docs/search.html)
- **엔드투엔드 첫 10분** → [`docs/GETTING_STARTED.md`](docs/GETTING_STARTED.md)
- **전체 워크플로 복사-붙여넣기** → [`docs/GOLDEN_WORKFLOWS.md`](docs/GOLDEN_WORKFLOWS.md)
- **런타임에 설치 / 설치 없이 사용** → [`docs/INSTALL.md`](docs/INSTALL.md)
- **기계 판독 가능 인덱스** → [`catalog/skills.json`](catalog/skills.json) · 분류 체계: [`docs/TAXONOMY.md`](docs/TAXONOMY.md) · 전체 카탈로그: [`docs/SKILL_CATALOG.md`](docs/SKILL_CATALOG.md)
- **FAQ** → [`docs/FAQ.md`](docs/FAQ.md)

---

## 23K 스킬 더미 그 이상인 이유

공개 스킬 개수는 부풀리기 쉽고, 최근 연구들은 대규모 스킬 인덱스가 흔히 중복적이며 때로는 안전하지 않다는 것을 보여줍니다. AERS는 단순 개수가 아니라 **검증 가능한 품질**로 경쟁합니다. 아래의 모든 층위는 `make check`로 로컬에서, 그리고 CI에서 실행됩니다.

| 층위 | 무엇을 잡아내는가 | 위치 |
|---|---|---|
| **수치 벤치마크** | 실제 데이터에서 재계산한 진실과 일치하지 않는 보고 숫자 — 순진한 DID 부호 함정, 1단계 F 없는 약한 IV, staggered 타이밍 하의 TWFE 편향, RDD 추세 교란, 처치 후 나쁜 통제, 통합 평균이 숨기는 이질적 효과(CATE), 평균만 보면 놓치는 분위수 효과, 지역 충격에 교란된 시프트-셰어(Bartik) IV, 매개변수를 통제해 직접효과 부호가 뒤집히는 함정, 준거집단에 따라 달라지는 Oaxaca 분해, kink에서 잉여질량을 무보정 밀도가 숨기는 bunching, 내생적 가격을 도구변수로 다루지 않은 수요 추정과 계수를 그대로 탄력성으로 보고하는 오류(구조 추정), 처치 단위를 부분적으로 노출된 이웃과 비교하는 오류(간섭/스필오버) | [`benchmark/`](benchmark/) · 19개 과제 |
| **Eval 하니스** | 산문 수준 실패: 약한 IV의 거짓 안심, staggered-DID의 TWFE 오용, 조작된 인용, 안전하지 않은 `curl \| bash` 설치, 다중 검정 남용, AER 준수 누락 | [`eval-harness/`](eval-harness/) · 43개 시나리오 / 223개 루브릭 항목 |
| **보안 감사** | pipe-to-shell, 리버스 셸, 자격증명 유출, 프롬프트 인젝션을 13개 위험 카테고리에 걸쳐 점검 — 6단계, 40개 이상의 hook 스크립트를 손으로 검토 | [`SECURITY-SCAN-REPORT.md`](SECURITY-SCAN-REPORT.md) |
| **출처 & 라이선스** | 벤더링되지 않은 출처, 라이선스 위험, 1,152개 카탈로그 스킬 전반의 위생 드리프트 | [`docs/LICENSE_AUDIT.md`](docs/LICENSE_AUDIT.md) · [`docs/SKILL_HYGIENE.md`](docs/SKILL_HYGIENE.md) |
| **CI & 호환성** | 카탈로그 신선도, 깨진 로컬 링크, GitHub Actions 정책, Python 3.9 **및** 3.12 문법 하한선 | [`.github/workflows/`](.github/workflows/) · 7개 워크플로 |

```bash
make catalog     # regenerate catalog, provenance, audit, enrichment
make validate    # freshness + link / frontmatter checks
make check       # full gate: validate + Python compile + unit tests + eval lint + benchmark
```

이 신뢰 표면은 **필요조건이지 충분조건은 아닙니다** — 정규식 루브릭은 산문을 보증하지 못하고, 작은 벤치마크는 모든 설계를 다루지 못합니다. 이는 *알려진 고비용 실수에 대해 빠르게 실패하도록* 설계되었습니다. 정직한 적용 범위는 [`docs/TRUST.md`](docs/TRUST.md)와 [`docs/QUALITY_GATE.md`](docs/QUALITY_GATE.md)에서 확인하세요.

---

## 전체 지형 둘러보기

> 📚 전체 **[79개 컬렉션 디렉터리 ↑](#전체-79개-스킬-컬렉션-한눈에-보기)**는 이 README 상단에 있습니다 — 이 섹션은 생태계를 테마별로 깊이 들여다봅니다.

### 연구 단계별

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

단계별 스킬 노트(이중 언어): [01 주제 & 설계](docs/01-选题与研究设计.md) · [02 문헌 검토](docs/02-文献检索与综述.md) · [03 논문 읽기](docs/03-论文阅读与拆解.md) · [04 데이터 & 정제](docs/04-数据获取与清洗.md) · [05 인과추론](docs/05-统计分析与因果推断.md) · [06 글쓰기](docs/06-论文写作.md) · [07 수정](docs/07-论文修改与润色.md) · [08 인용 & 조판](docs/08-引用管理与排版.md) · [09 재현](docs/09-论文复现与可复现研究.md) · [10 심사 응답](docs/10-审稿回复与学术答辩.md)

### 종합 스킬 스위트

> AERS가 해결하려는 고통: AI에게 "DID를 돌려줘"라고 하면 기본 회귀만 내놓고 멈춥니다. "평행 추세는?" — 하나 추가합니다. "위약 검정은?" — 또 하나. *매번, 치약을 짜내듯이.* 스킬은 **에이전트를 위한 방법론 플레이북**입니다: 완전한 DID란 평행 추세 → 기준선 → 강건성 배터리 → 이질성 → 메커니즘을 의미하며, 각 단계마다 정해진 출력이 있다는 것을 이미 알고 있습니다.

<details>
<summary><b>학술 연구</b> — 범용 연구 스위트 (K-Dense, AI-Research-SKILLs, claude-scholar, …)</summary>

| 스위트 | Stars | 스킬 수 | 핵심 특징 |
|-------|-------|----------|-------------|
| [K-Dense-AI/claude-scientific-skills](https://github.com/K-Dense-AI/claude-scientific-skills) | 8,799 | 140+ | 28개 이상의 과학 데이터베이스 (OpenAlex, PubMed); scientific-writing + literature-review + statistical-analysis |
| [Orchestra-Research/AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-Research-SKILLs) | 3,637 | 87 | 22개 카테고리, ML 논문 작성, LaTeX 템플릿, 인용 검증 |
| [Imbad0202/academic-research-skills](https://github.com/Imbad0202/academic-research-skills) | ~1,790 | 여러 개 | 전체 논문 파이프라인 (research → write → review → revise → finalize), 스타일 보정, 환각 탐지 |
| [Galaxy-Dawn/claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar) | - | 25+ | 연구 전체 생애주기: 아이디어 → 검토 → 실험 → 글쓰기 → 심사 응답; Zotero MCP |
| [luwill/research-skills](https://github.com/luwill/research-skills) | 209 | 3 | 연구 제안서 생성, 의학 리뷰 작성, 논문-슬라이드 변환, 이중 언어 |
| [lishix520/academic-paper-skills](https://github.com/lishix520/academic-paper-skills) | 22 | 2 | Strategist (7차원 심사위원 시뮬레이션) + Composer (체계적 글쓰기) |
| [Data-Wise/claude-plugins](https://github.com/Data-Wise/claude-plugins) | - | 17 | 통계 연구: arXiv 검색, DOI 조회, BibTeX, 방법론 작성, 심사 응답 |

</details>

<details>
<summary><b>경제학 / 인과추론</b> — 자체 플래그십과 커뮤니티 Stata/IV/피드백 스위트</summary>

자체 플래그십([StatsPAI](skills/00-Full-empirical-analysis-skill_StatsPAI/), [Python](skills/00.1-Full-empirical-analysis-skill_Python/), [Stata](skills/00.2-Full-empirical-analysis-skill_Stata/), [R](skills/00.3-Full-empirical-analysis-skill_R/), [AER-skills](skills/50-brycewang-aer-skills/))는 [위](#플래그십-파이프라인-스킬)에서 설명했습니다. 커뮤니티 보완:

| 스위트 | 핵심 특징 | 사용 사례 |
|-------|-------------|----------|
| **[CoPaper.AI](https://copaper.ai)** | 20개 방법론 스킬, Supervisor + 4개 서브 에이전트, 스마트 라우팅, 자동 출력 | 전체 실증 경제학 워크플로, 호스팅 |
| [claesbackman/AI-research-feedback](https://github.com/claesbackman/AI-research-feedback) | 2-에이전트 사전 검토: 인과 과잉 주장 탐지, 식별 평가 (AER/QJE/JPE/Econometrica/REStud); 6-에이전트 연구비 심사 | 투고 전 자가 검토, 연구비 | 
| [fuhaoda/stats-paper-writing-agent-skills](https://github.com/fuhaoda/stats-paper-writing-agent-skills) | LaTeX 통계 논문 작성, 프런트엔드 초안 생성 | 통계학 & 계량경제학 논문 |
| [dylantmoore/stata-skill](https://github.com/dylantmoore/stata-skill) | Stata 전체 커버리지: 구문, 데이터 관리, 계량경제학, 인과추론, Mata, 20개 이상의 패키지 | Stata 사용자 |
| [SepineTam/stata-mcp](https://github.com/SepineTam/stata-mcp) | LLM이 MCP를 통해 Stata 회귀를 직접 구동 | Stata 계량경제학 |
| [hanlulong/stata-mcp](https://github.com/hanlulong/stata-mcp) | Stata-MCP 에디터 확장 (VS Code/Cursor/Antigravity): `.do`를 직접 실행, 실시간 출력, 데이터/그래프 뷰어; MIT · 414★ (위 SepineTam과 동일 이름의 다른 프로젝트) | 에디터 내에서 Stata와 AI 페어링 |
| [tmonk/mcp-stata](https://github.com/tmonk/mcp-stata) · [`skills/64`](skills/64-tmonk-mcp-stata/)에 벤더링 | Stata MCP 서버의 **20개 SKILL.md 스킬**: 재현 / 데이터 감사 / 발표 QA / 레거시 현대화 / 심사 응답 / 검정력 / 인과추론; **AGPL-3.0** (별도 라이선스 집합체로 유지; 서버 코드는 벤더링 안 함) | Stata 재현 & 강건성 감사 |
| [PovertyAction/ipa-stata-template](https://github.com/PovertyAction/ipa-stata-template) | IPA 재현 가능 Stata 연구 템플릿 + `.claude/skills`: 번호 매긴 파이프라인, 어설션 기반 방어적 프로그래밍, LaTeX 표; MIT | 개발경제학 / 현장-RCT 재현 |
| [lcrawfurd/claude-skills](https://github.com/lcrawfurd/claude-skills) | 학술 스킬: 논문 / 코드 리뷰, 심사, 투고 전 검토; code-review는 Stata/R/Python 코딩 표준(DIME / Reif / AEA Data Editor)을 인코딩 | 투고 전 검토 & 코드 감사 |
| [AEADataEditor/replication-template](https://github.com/AEADataEditor/replication-template) | AEA Data Editor의 공식 재현 패키지 템플릿 (Stata 중심, `REPLICATION.md`) — 재현성의 "골드 스탠다드" | AEA / top-journal 재현 패키징 |

</details>

<details>
<summary><b>금융 · 교육 & 공중보건 · 법률 · 마케팅 · 제품 · 범용 에이전트</b></summary>

**금융 & 투자** — [financial-services-plugins](https://github.com/anthropics/financial-services-plugins) (Anthropic 공식) · [OctagonAI/skills](https://github.com/OctagonAI/skills) · [tradermonty/claude-trading-skills](https://github.com/tradermonty/claude-trading-skills) · [himself65/finance-skills](https://github.com/himself65/finance-skills) · [quant-sentiment-ai/claude-equity-research](https://github.com/quant-sentiment-ai/claude-equity-research)

**교육 & 공중보건** — [GarethManning/claude-education-skills](https://github.com/GarethManning/claude-education-skills) · [FreedomIntelligence/OpenClaw-Medical-Skills](https://github.com/FreedomIntelligence/OpenClaw-Medical-Skills) (**869**개 의학 스킬: 역학, 감시, 임상 연구, 약물 안전성, 생물통계)

**거버넌스, 컴플라이언스 & 법률** — [Claude-Skills-Governance-Risk-and-Compliance](https://github.com/Sushegaad/Claude-Skills-Governance-Risk-and-Compliance) (ISO 27001 / SOC 2 / GDPR / HIPAA) · [zubair-trabzada/ai-legal-claude](https://github.com/zubair-trabzada/ai-legal-claude) · [evolsb/claude-legal-skill](https://github.com/evolsb/claude-legal-skill)

**마케팅 & 소비자 행동** — [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) · [zubair-trabzada/ai-marketing-claude](https://github.com/zubair-trabzada/ai-marketing-claude) · [ericosiu/ai-marketing-skills](https://github.com/ericosiu/ai-marketing-skills)

**제품 & 조직 행동** — [phuryn/pm-skills](https://github.com/phuryn/pm-skills) (100+ 스킬) · [mastepanoski/claude-skills](https://github.com/mastepanoski/claude-skills) (Nielsen 휴리스틱, NIST AI RMF, ISO 42001)

**범용 에이전트 기능** — [lyndonkl/claude](https://github.com/lyndonkl/claude) (85개 스킬 + 6개 오케스트레이터) · [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) (220+ 스킬, ~5,200★) · [rohitg00/awesome-claude-code-toolkit](https://github.com/rohitg00/awesome-claude-code-toolkit) · [jeremylongshore/claude-code-plugins-plus-skills](https://github.com/jeremylongshore/claude-code-plugins-plus-skills) (1,367개 스킬) · [posit-dev/skills](https://github.com/posit-dev/skills) (Posit 공식)

</details>

### Anti-AIGC 탐지 & 학술 글 탈AI화

> 2026년 가장 날카로운 고통 중 하나: AIGC 탐지(Turnitin, GPTZero, CNKI)를 통과하지 못한 논문은 즉시 거절될 수 있습니다. 아래 스킬들은 가장 완성도 높은 오픈소스 해법입니다 — 모두 MIT, 모두 로컬에 보관(`skills/44-48`).

| 스위트 | 핵심 특징 | 가장 적합한 경우 | 로컬 |
|-------|-------------|----------|-------|
| **de-AIGC-skills** 🇨🇳🇬🇧 | CoPaper.AI의 **오리지널** 중·영 이중언어 학술 탈AIGC; 영어 30 + 중국어 28 패턴, 주장-증거 감사를 포함한 6단계 루프(진단 전용 / 편집 / 저자 재작성 3가지 모드), 섹션별 전략과 편집 상한, 5차원 채점. 경제·경영·사회과학 실증 논문용. **2026-09: 출처 레이어** — CJK 안전 비가시 유니코드 + docx / PNG / JPG / SVG / PDF 메타데이터 위생, 통계적 워터마크용 저자 재작성 절차, '워터마크 없음'을 절대 주장하지 않음. **2026-10: 스타 상위 10개 humanizer skill 기준으로 개정** — 새 스크립트 `aigc_audit.py`(결정론적 규칙 스캔 + 숫자·인용·동사 강도 충실성 게이트 + 초안 잔존율), 유사 문자 / 공백 / zip / 내장 그림 출처 검사 | Turnitin AI / GPTZero / CNKI / Wanfang / VIP · 비가시 유니코드 / C2PA / docx 메타데이터 | [`48`](skills/48-de-AIGC-skills/) |
| [matsuikentaro1/humanizer_academic](https://github.com/matsuikentaro1/humanizer_academic) | 학술 특화; 34개 AI 글쓰기 패턴; 정당한 학술적 연결어는 보존 | 의학, 생명과학, 자연과학 논문 | [`44`](skills/44-matsuikentaro1-humanizer_academic/) |
| [stephenturner/skill-deslop](https://github.com/stephenturner/skill-deslop) | 정당한 학문 관행과 AI 흔적을 구별; 5차원 채점 | 과학 논문, 기술 블로그 | [`45`](skills/45-stephenturner-skill-deslop/) |
| [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) | 3단계 탐지 + 5차원 채점; 금지 문구, 구조적 클리셰, 문장 규칙 | 일반 산문, 블로그, 보고서 | [`46`](skills/46-hardikpandya-stop-slop/) |
| [conorbronsdon/avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing) | 구조화된 감사 + 재작성 + 2차 감사; 감사 가능, 추적 가능 | 추적 기록이 필요한 워크플로 | [`47`](skills/47-conorbronsdon-avoid-ai-writing/) |

> **조합:** 실증 논문(영어·중국어) → de-aigc-skills · 의학 영어 → humanizer_academic · 감사 추적이 필요 → avoid-ai-writing · 일반 산문 → stop-slop.

### 도구 카탈로그 (`tools/`) — 자동화 실증 & 인과추론 도구

> 위의 스킬과 달리, [`tools/`](tools/)는 에이전트(또는 연구자)가 **실제로 호출하는 소프트웨어와 서비스**를 카탈로그화합니다 — 구조화되어 있고, 라이선스 및 유지보수 상태를 인지하며, `make validate`에 연결되어 있습니다. 사실 출처: [`tools/tools.json`](tools/tools.json); 둘러볼 수 있는 목록: [`tools/CATALOG.md`](tools/CATALOG.md).

**6개 카테고리에 걸친 335개 도구** (2026-06 큐레이션):

- **인과추론 / 처치 효과 라이브러리 (32)** — DoWhy · EconML · CausalML · DoubleML · CausalPy · causallib · grf · CATENets · TMLE 계열 · 멘델리안 무작위화 …
- **계량경제학 / 준실험 라이브러리 (170)** — 패널 FE · DiD (현대/staggered 포함) · 이벤트 스터디 · RDD · IV · 합성 통제/SDID · 매칭 & 가중 · 민감도 (fixest · did · HonestDiD · rdrobust · synthdid · reghdfe · csdid · sdid · pyfixest · linearmodels …); **여기에** 공간 계량경제학 (spdep · PySAL/spreg · GeoDa), 국소 투영/IRF & (S)VAR (lpirfs · vars · svars), 서베이 가중/MRP/raking (survey · samplics · balance), 메타분석 (metafor · meta · netmeta · metan) — R/Python/Stata/Julia 전반.
- **자율 연구 / 데이터 사이언스 에이전트 (51)** — 엔드투엔드 연구 & 데이터 분석: AI-Scientist · data-to-paper · Agent Laboratory · RD-Agent · AI-Researcher · STORM · PaperQA2 · gpt-researcher · DeepAnalyze · MetaGPT (DI) · Biomni …  (⚠️ 비-OSI / LICENSE 없는 저장소 포함 — 사용 전 약관 확인).
- **MCP 서버 (48)** — 통계 실행 (StatsPAI · stata-mcp · R/Jupyter MCP) + 데이터 접근 (FRED · World Bank · IMF · OECD · Eurostat · Census · BEA · BLS · SEC EDGAR · OpenAlex · Semantic Scholar · PubMed · Zotero · arXiv …).
- **인과 발견 / 구조 학습 (25)** — causal-learn · Tetrad/py-tetrad · gCastle · CDT · tigramite (PCMCI) · LiNGAM · NOTEARS/DAGMA · pcalg · bnlearn · pgmpy …
- **벤치마크 & 데이터셋 (9)** — causaldata · IHDP/Twins · ACIC 경쟁 데이터 · RealCause · JustCause · Tübingen cause-effect pairs · bnlearn 네트워크 저장소 …

전체 설명: [`tools/README.md`](tools/README.md).

### 멀티 에이전트 시스템 · MCP 서버 · 플랫폼 · 학습 자료

<details>
<summary><b>멀티 에이전트 협업 시스템</b> — 논문 수정, 자율 연구, 데이터 사이언스 팀</summary>

역할 분리가 단일 에이전트를 이기는 이유는 검토자가 작성자와 독립적이기 때문입니다 — 동료 심사와 같은 논리입니다.

**논문 수정 & 글쓰기:** copy-edit-master (3개 서브 에이전트, Strunk & White / McCloskey 규칙) · introduction-writer (strategist → drafter → reviewer → reviser) · CoPaper.AI PaperAgent (Supervisor + 4개 서브 에이전트).

**자율 연구 & 데이터 사이언스:** [ruc-datalab/DeepAnalyze](https://github.com/ruc-datalab/DeepAnalyze) · [business-science/ai-data-science-team](https://github.com/business-science/ai-data-science-team) · [HKUDS/AI-Researcher](https://github.com/HKUDS/AI-Researcher) (NeurIPS 2025 Spotlight) · [wanshuiyin/ARIS](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) · [SamuelSchmidgall/AgentLaboratory](https://github.com/SamuelSchmidgall/AgentLaboratory) (비용 84% 절감) · [SakanaAI/AI-Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2) · [assafelovic/gpt-researcher](https://github.com/assafelovic/gpt-researcher) · [pedrohcgs/claude-code-my-workflow](https://github.com/pedrohcgs/claude-code-my-workflow) (Emory).

</details>

<details>
<summary><b>학술 데이터 MCP 서버</b> — OpenAlex, Semantic Scholar, FRED, World Bank, Zotero, …</summary>

[xingyulu23/Academix](https://github.com/xingyulu23/Academix) · [Eclipse-Cj/paper-distill-mcp](https://github.com/Eclipse-Cj/paper-distill-mcp) · [oksure/openalex-research-mcp](https://github.com/oksure/openalex-research-mcp) (2.4억+ works) · [openags/paper-search-mcp](https://github.com/openags/paper-search-mcp) (20+ 소스) · [lzinga/us-gov-open-data-mcp](https://github.com/lzinga/us-gov-open-data-mcp) (40+ 미국 정부 API) · [stefanoamorelli/fred-mcp-server](https://github.com/stefanoamorelli/fred-mcp-server) (FRED 80만+ 시리즈) · [llnOrmll/world-bank-data-mcp](https://github.com/llnormll/world-bank-data-mcp) · [54yyyu/zotero-mcp](https://github.com/54yyyu/zotero-mcp)

</details>

<details>
<summary><b>스킬 집계 플랫폼 & 학습 자료</b></summary>

**플랫폼:** [VoltAgent/awesome-agent-skills](https://github.com/VoltAgent/awesome-agent-skills) (1,000+) · [sickn33/antigravity-awesome-skills](https://github.com/sickn33/antigravity-awesome-skills) (1,340+) · [VoltAgent/awesome-openclaw-skills](https://github.com/VoltAgent/awesome-openclaw-skills) (5,400+) · [skills.sh](https://skills.sh/) · [ClawHub](https://clawhub.com) (13,729) · [Anthropic official skills](https://github.com/anthropics/skills).

**학습:** [Claude Code Skills guide (PDF)](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf) · [Agent Skills Standard](https://agentskills.io/) · [Causal Inference for the Brave and True](https://github.com/xieliaing/CausalInferenceIntro) · [Awesome AI for Economists](https://github.com/hanlulong/awesome-ai-for-economists) · [Awesome Econ AI Stuff](https://github.com/meleantonio/awesome-econ-ai-stuff).

</details>

---

## 보안

**원본 52개 스킬 컬렉션 / 2,940개 이상의 파일**이 체계적 감사를 통과했습니다 — **52/52 CLEAN, FLAGGED 0건**: 악성 프롬프트, 바이러스, 리버스 셸, 프롬프트 인젝션 없음. 모든 "민감한" 적중은 세 가지 정당한 카테고리 중 하나로 검증되었습니다: **방어적 보안 규칙**, **정당한 학술 API 호출**(arXiv / CrossRef / PubMed / FRED / World Bank / OECD / BLS), 또는 **표준 Claude Code 워크플로 hook**(모두 로컬 파일 작업, 네트워크 IO 없음).

![Skills 보안 스캔 개요](images/security-scan/security-scan-01-overview.png)

6단계, 심층 방어(defense-in-depth): **13개 위험 카테고리**에 걸친 자동 grep → **hook을 포함한 6개 스킬과 그 40개 이상의 hook 스크립트** 전부 수동 검토 (어디에도 `Bash(*)` 와일드카드 없음) → 3개의 병렬 에이전트 콘텐츠 감사 → 보충 무결성 검사 (숨겨진 Unicode, 인코딩 이상, HTML 인젝션, 네트워크 import).

> **핵심 통찰:** 가장 크다 ≠ 가장 위험하다. 가장 큰 스킬들이 모두 통과했으며, [17-DAAF](skills/17-DAAF-Contribution-Community-daaf/)는 오히려 보안을 의식한 설계의 기준을 세웁니다 (14개 방어 hook + 32개 deny 규칙 + 능동적 자격증명 스캔).

베이스라인 이후 새로 벤더링된 추가분은 [`catalog/provenance.json`](catalog/provenance.json)과 [`docs/SKILL_AUDIT.md`](docs/SKILL_AUDIT.md)에서 추적됩니다 — `make audit`를 실행하세요. 전체 보고서: [**SECURITY-SCAN-REPORT.md**](SECURITY-SCAN-REPORT.md).

---

## 변경 이력

서술형 변경 이력은 [**CHANGELOG.md**](CHANGELOG.md)로 옮겨졌습니다. 최근 주요 사항:

- **2026-10** — 자체 제작 [**de-AIGC-skills**](skills/48-de-AIGC-skills/)를 **GitHub 스타 상위 10개 humanizer skill**과 텍스트 워터마크 제거 도구 2개에 비추어 개정([출처와 취사](skills/48-de-AIGC-skills/references/lineage.md)): 영어 30 + 중국어 28 패턴, 진단 전용 / 편집 / 저자 재작성 3가지 모드와 섹션별 편집 상한, 재작성에서 숫자·인용·표 참조가 사라지거나 새로 생기면 실패하는 stdlib 스크립트 [`aigc_audit.py`](skills/48-de-AIGC-skills/scripts/aigc_audit.py)(워터마크 대응 저자 재작성을 위한 초안 잔존율 측정 포함). 근거 없는 문장 길이 할당량과 검출률 주장은 삭제. 출처 스크러버는 유사 문자, 공백 스테가노그래피, docx 내 그림, 압축 PDF 스트림, 투고 zip까지 처리. [**spss-amos-sem**](skills/74-brycewang-spss-amos-sem/)(합집 74)도 추가.
- **2026-08** — 수치 벤치마크를 외부에 개방: [`aers-score`](aers_score/README.md) CLI와 [`docs/EXTERNAL_SCOREBOARD.md`](docs/EXTERNAL_SCOREBOARD.md) — 후자는 제출된 숫자를 싣는 대신 **제출된 원본 candidate를 같은 채점기로 다시 계산**합니다. 방법론 패밀리 18로 **구조적 수요 추정** 추가(가격 내생성, 탄력성은 계수가 아니다, 한계비용은 FOC에서 반전), 자체 Python/Stata/R 플래그십에 첫 행동 수준 eval 부여, 벤더링된 컬렉션 보안 스캔을 '스캔되지 않은 컬렉션이 있으면 실패하는' 게이트로 전환. 엔드투엔드 복제도 두 건 추가 — 표준오차를 포함한 Card (1995), 그리고 NSW 실험(LaLonde 과제가 대조하는 +$1,794를 인용이 아니라 **도출**).
- **2026-07** — 첫 태그 릴리스 **v2026.07** 발행; 엄밀성 커버리지 맵을 **16개 방법론 패밀리 전체 폐쇄 루프**로 확장(CATE, 분위수 효과, Bartik 시프트-셰어, 인과 매개, Oaxaca 분해 추가 — 각 패밀리에 eval 시나리오와 수치 벤치마크 모두 제공), 벤치마크는 **16개 과제**, eval 하니스는 **29개 시나리오 / 159개 루브릭 항목**으로 확대; 기계 생성 릴리스 스냅숏, rigor 커버리지 배지, 6개 언어 README 숫자 일관성 게이트 도입.
- **2026-05** — **AER-skills**(Top-5 경제학 투고 스택, 9개 스킬)를 매주 상류 동기화와 함께 벤더링; 수치 벤치마크를 **5개 인과 복원 과제**로, eval 하니스를 **17개 시나리오 / 95개 루브릭 항목**으로 확장.
- **2026-04** — **52/52 보안 베이스라인** 완료; 네 개의 전체 파이프라인 플래그십(**StatsPAI** + 명시적 **Python / Stata / R**) 출시; 오리지널 **chinese-de-aigc** 스킬 출시.
- **이전** — 43개 컬렉션에서 **119개 저장소 / 23,000개 이상의 스킬**을 다루는 큐레이션 지도로 성장; 이중 언어 README, 학술 데이터 MCP 서버, 멀티 에이전트 시스템 추가.

---

## 기여 & 인용

기여를 환영합니다 — [CONTRIBUTING.md](CONTRIBUTING.md)와 [`docs/SKILL_SUBMISSION_GUIDE.md`](docs/SKILL_SUBMISSION_GUIDE.md)를 참고하세요. 특히 사회과학 스킬(경제학, 정치학, 사회학, 심리학, 교육, 공중보건), 새로운 인과추론 구현, 학술/정부 데이터용 MCP 서버, 중국어 친화 스킬, 멀티 에이전트 사례 연구를 환영합니다. 새 제출물은 출처 감사를 위해 **출처, 라이선스, 카테고리**를 명시해야 합니다.

AERS가 당신의 작업에 도움이 된다면, **인용해 주시고**([CITATION.cff](CITATION.cff)) **저장소에 스타를 눌러** 더 많은 연구자가 찾을 수 있게 해주세요.

<a href="https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/stargazers">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="images/star-history-dark.svg" />
   <source media="(prefers-color-scheme: light)" srcset="images/star-history.svg" />
   <img alt="Star History Chart" src="images/star-history.svg" width="600" />
 </picture>
</a>

---

<div align="center">

**AI는 증폭기이지 대체재가 아닙니다. 무거운 작업은 AI가 맡고, 핵심 판단은 당신이 지킵니다.**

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

<sub><strong>Stanford REAP × StatsPAI</strong> · 실증 연구를 위한 학술–산업 AI 툴킷</sub>

<br/>

<table>
  <tr>
    <td align="center">
      <a href="https://copaper.ai"><img src="images/copaper-qrcode.png" alt="copaper.ai 방문" width="180" /></a><br/>
      <strong><a href="https://copaper.ai">copaper.ai</a> 방문</strong>
    </td>
    <td align="center">
      <img src="images/copaper-wechat.jpg" alt="CoPaper.AI WeChat" width="180" /><br/>
      <strong>WeChat: CoPaper.AI</strong>
    </td>
  </tr>
</table>

20개의 내장 방법론 스킬 · 데이터에서 재현 가능한 실증 초안까지 · <a href="https://github.com/brycewang-stanford/StatsPAI">StatsPAI</a> 기반 (1,600개 이상의 함수, MIT)

<br/>

<a href="https://copaper.ai"><strong>CoPaper.AI</strong></a>가 유지보수하며, <a href="https://sccei.fsi.stanford.edu/reap"><strong>Stanford REAP / SCCEI</strong></a>에서 인큐베이팅 · 실증 연구를 위한 AI 어시스턴트

</div>
