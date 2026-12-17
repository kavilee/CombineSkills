# CombineSkills 技能总目录（Catalog）

本项目共包含 **472 个全局唯一技能**，分为两层：
- **核心层 `skills/`（50 个）**：高频通用技能，默认加载，保持上下文轻量。
- **可选扩展包 `packs/`（12 个包，共 422 个）**：按垂直领域/云厂商/生态组织，按需启用。

标注 `[Merged]` 的技能为多仓库深度融合重写版，详情见 [MERGE_NOTES.md](./MERGE_NOTES.md)。

---

## 一、核心层 `skills/`（50 个）

### 1. 工程开发、规划与调试（19 个）
| 技能名 | 标签 | 说明与典型触发场景 | 来源 |
| :--- | :--- | :--- | :--- |
| [architecture-diagram](./skills/architecture-diagram/SKILL.md) | `Design` | 基于真实代码库生成分层架构图、数据流图与可打印架构学习卡片 | `ArcadeAI/blueprint-mcp`（模式蒸馏） |
| [brainstorming](./skills/brainstorming/SKILL.md) | `Workflow` | 创意与新功能开发前的结构化头脑风暴与需求澄清 | `obra/superpowers` |
| [code-review](./skills/code-review/SKILL.md) | `[Merged]` | 双模式代码审查：双轴并行审 PR + 接收评审意见时的反迎合技术核实 | `mattpocock` + `MiniMax` + `obra` + `trailofbits` |
| [codebase-design](./skills/codebase-design/SKILL.md) | `Design` | 深模块（Deep Module）接口设计词汇与边界划分指南 | `mattpocock/skills` |
| [debugging](./skills/debugging/SKILL.md) | `[Merged]` | 系统化根因调试闭环：先建立红灯复现、排假设再修复，含 3 次熔断机制 | `mattpocock` + `obra` |
| [dispatching-parallel-agents](./skills/dispatching-parallel-agents/SKILL.md) | `Agents` | 面向 2 个以上无共享状态独立任务的并行子代理调度 | `obra/superpowers` |
| [domain-modeling](./skills/domain-modeling/SKILL.md) | `Design` | 领域词汇梳理、维护 `GLOSSARY.md` 与架构决策记录 ADR | `mattpocock/skills` |
| [grill-me](./skills/grill-me/SKILL.md) | `Workflow` | 通过连续追问压力测试方案或设计漏洞 | `mattpocock/skills` |
| [handoff](./skills/handoff/SKILL.md) | `Workflow` | 将当前会话压缩为交接文档供新 Agent 无缝续接 | `mattpocock/skills` |
| [improve-codebase-architecture](./skills/improve-codebase-architecture/SKILL.md) | `Design` | 扫描代码库深模块改进机会并生成可视化 HTML 报告 | `mattpocock/skills` |
| [prototype](./skills/prototype/SKILL.md) | `Workflow` | 快速搭建一次性原型以验证状态模型或交互逻辑 | `mattpocock/skills` |
| [research](./skills/research/SKILL.md) | `Research` | 基于高可信一手资料调研技术问题并沉淀为 Markdown | `mattpocock/skills` |
| [retro](./skills/retro/SKILL.md) | `Workflow` | 对已完成的开发会话执行结构化复盘 | `mattpocock/skills` |
| [spec-and-planning](./skills/spec-and-planning/SKILL.md) | `[Merged]` | 端到端 Spec 合成、Tracer-bullet 任务拆解、TDD 计划与执行验收 | `mattpocock` + `obra` |
| [subagent-driven-development](./skills/subagent-driven-development/SKILL.md) | `Agents` | 当前会话内通过子代理分步执行独立实施任务 | `obra/superpowers` |
| [tdd](./skills/tdd/SKILL.md) | `[Merged]` | 严格红-绿-重构测试驱动开发：垂直切片、边界 Mock、行为测试 | `mattpocock` + `obra` |
| [triage](./skills/triage/SKILL.md) | `Workflow` | 对 Issue 与外部 PR 进行分类、验证并产出 Agent 就绪简报 | `mattpocock/skills` |
| [verification-before-completion](./skills/verification-before-completion/SKILL.md) | `Quality` | 完成或宣称修复前强制执行实测验证并核对真实输出 | `obra/superpowers` |
| [wayfinder](./skills/wayfinder/SKILL.md) | `Planning` | 跨多轮会话的大型工程决策地图与 Ticket 编排 | `mattpocock/skills` |

### 2. Git、PR 与仓库工具（7 个）
| 技能名 | 标签 | 说明与典型触发场景 | 来源 |
| :--- | :--- | :--- | :--- |
| [finishing-a-development-branch](./skills/finishing-a-development-branch/SKILL.md) | `Git` | 开发完成且测试通过后的分支合并/PR/清理收尾流程 | `obra/superpowers` |
| [gh-address-comments](./skills/gh-address-comments/SKILL.md) | `GitHub` | 使用 `gh` CLI 批量定位并回复当前分支 PR 评审意见 | `openai/skills` |
| [gh-fix-ci](./skills/gh-fix-ci/SKILL.md) | `GitHub` | 排查并修复失败的 GitHub Actions CI 检查 | `openai/skills` |
| [modern-python](./skills/modern-python/SKILL.md) | `Python` | 使用 `uv`、`ruff`、`ty` 配置现代化 Python 项目与脚本 | `trailofbits/skills` |
| [pr](./skills/pr/SKILL.md) | `GitHub` | 撰写清晰、结构化的 Pull Request 正文 | `mattpocock/skills` |
| [setup-pre-commit](./skills/setup-pre-commit/SKILL.md) | `Tooling` | 配置 Husky + lint-staged (Prettier) + 类型检查与测试钩子 | `mattpocock/skills` |
| [using-git-worktrees](./skills/using-git-worktrees/SKILL.md) | `Git` | 在独立 Git Worktree 中隔离开展特性开发或并行任务 | `obra/superpowers` |

### 3. 前端、UI 与全栈开发（9 个）
| 技能名 | 标签 | 说明与典型触发场景 | 来源 |
| :--- | :--- | :--- | :--- |
| [composition-patterns](./skills/composition-patterns/SKILL.md) | `React` | 可扩展的 React 组合组件模式，消除布尔 Props 膨胀 | `vercel-labs/agent-skills` |
| [design-taste-frontend](./skills/design-taste-frontend/SKILL.md) | `UI/Design` | tasteskill 2.5.1 反 AI 模板感前端设计技能，含审美定调、视觉参考、动效与真实浏览器检查门禁 | `leonxlnx/taste-skill` |
| [frontend-design](./skills/frontend-design/SKILL.md) | `[Merged]` | 高审美 Web UI 设计、动效与无障碍 UX 审查，消除 AI 模板感 | `anthropics` + `MiniMax` + `vercel` + `impeccable` + `design.md` + `demolab` |
| [fullstack-dev](./skills/fullstack-dev/SKILL.md) | `Fullstack` | 前后端一体化架构、REST API、鉴权、SSE/WS 与生产加固 | `MiniMax-AI/skills` |
| [react-best-practices](./skills/react-best-practices/SKILL.md) | `React/Next` | Vercel 官方 React / Next.js 性能优化与包体精简准则 | `vercel-labs/agent-skills` |
| [react-view-transitions](./skills/react-view-transitions/SKILL.md) | `React` | React `<ViewTransition>` 页面与共享元素平滑过渡动画 | `vercel-labs/agent-skills` |
| [web-artifacts-builder](./skills/web-artifacts-builder/SKILL.md) | `Frontend` | 构建基于 React + Tailwind + shadcn/ui 的复杂单文件 HTML 产物 | `anthropics/skills` |
| [web-perf](./skills/web-perf/SKILL.md) | `Perf` | Core Web Vitals、Lighthouse 评分与前端加载交互性能诊断 | `cloudflare/skills` |
| [webapp-testing](./skills/webapp-testing/SKILL.md) | `[Merged]` | 基于 Playwright 的本地 Web/Electron 自动化测试与视觉 QA 闭环 | `anthropics` + `openai` |

### 4. 办公文档、数据与安全（7 个）
| 技能名 | 标签 | 说明与典型触发场景 | 来源 |
| :--- | :--- | :--- | :--- |
| [docx](./skills/docx/SKILL.md) | `[Merged]` | Word (.docx/.dotx) 创建、修订红线、批注、中文排版与视觉校验 | `anthropics` + `MiniMax` |
| [jupyter-notebook](./skills/jupyter-notebook/SKILL.md) | `Data` | 创建、脚手架搭建与编辑 `.ipynb` 实验/教程笔记本 | `openai/skills` |
| [pdf](./skills/pdf/SKILL.md) | `[Merged]` | PDF 提取、排版生成、重排、AcroForm/平面表单填写与渲染 QA | `anthropics` + `openai` + `MiniMax` |
| [pptx](./skills/pptx/SKILL.md) | `[Merged]` | PPT (.pptx) 从零生成（PptxGenJS）、母版 XML 编辑与三重 QA | `anthropics` + `MiniMax` |
| [security-audit](./skills/security-audit/SKILL.md) | `[Merged]` | 上下文测绘、仓库级威胁建模、多语言安全审查与 Git 所有权拓扑 | `openai` + `trailofbits` |
| [supabase-postgres-best-practices](./skills/supabase-postgres-best-practices/SKILL.md) | `Database` | 通用 PostgreSQL Schema、索引、RLS、锁与慢查询优化最佳实践 | `supabase/agent-skills` |
| [xlsx](./skills/xlsx/SKILL.md) | `[Merged]` | Excel 创建、金融建模、XML 无损编辑与 LibreOffice 公式重算校验 | `anthropics` + `MiniMax` |

### 5. 文档写作与 Agent 工具构建（8 个）
| 技能名 | 标签 | 说明与典型触发场景 | 来源 |
| :--- | :--- | :--- | :--- |
| [cli-creator](./skills/cli-creator/SKILL.md) | `Tooling` | 从 OpenAPI/文档/SDK 生成可供 Agent 组合调用的标准化 CLI | `openai/skills` |
| [doc-coauthoring](./skills/doc-coauthoring/SKILL.md) | `Docs` | 结构化协同撰写技术规格、提案与决策文档 | `anthropics/skills` |
| [find-skills](./skills/find-skills/SKILL.md) | `Discovery` | 检索与发现适配任务需求的开源 Agent Skills | `vercel-labs/skills` |
| [mcp-builder](./skills/mcp-builder/SKILL.md) | `MCP` | 构建高质量 Python (FastMCP) 或 TypeScript MCP 服务器 | `anthropics/skills` |
| [screenshot](./skills/screenshot/SKILL.md) | `Utility` | 系统级全屏、窗口或指定区域桌面截图工具与流程 | `openai/skills` |
| [skill-creator](./skills/skill-creator/SKILL.md) | `[Merged]` | 从零创建、优化、压力测试与评测 Agent Skills 的完整元技能 | `anthropics` + `openai` + `obra` + `mattpocock` |
| [teach](./skills/teach/SKILL.md) | `Learning` | 在当前工作区向用户系统讲解新概念或技能 | `mattpocock/skills` |
| [writing-guidelines](./skills/writing-guidelines/SKILL.md) | `Docs` | 审查文档与技术文案的风格、语气与可读性规范 | `vercel-labs/agent-skills` |

---

## 二、可选扩展包 `packs/`（12 个包，共 422 个）

| Pack 名称 | 数量 | 定位与核心内容 |
| :--- | :---: | :--- |
| `packs/ai-platforms-and-media/` | 18 | AI SDK（`claude-api`、`openai-docs` `[Merged]`、`chatgpt-apps`）、多模态生成（`minimax-multimodal-toolkit`、`imagegen`、`speech`、`transcribe`、`minimax-music-gen`、`minimax-music-playlist`、`vision-analysis`）与视觉/动效资产（`algorithmic-art`、`canvas-design`、`theme-factory`、`brand-guidelines`、`gif-sticker-maker`、`slack-gif-creator`、`buddy-sings`、`hatch-pet`） |
| `packs/cloudflare/` | 23 | Cloudflare 全栈开发：`cloudflare-deploy` `[Merged]`、`agents-sdk`、`durable-objects`、`workers-best-practices`、`workers-development`、`workers-profiling`、`wrangler`、`cf-cli`、`nextjs-on-cloudflare`、`frameworks-on-cloudflare`、`turnstile-spin`、`cloudflare-one` 等 |
| `packs/experimental-and-misc/` | 34 | 实验性/个人工作流/杂项：`mattpocock` 进行中与杂项技能（`chief-of-staff`、`perfect-docs`、`software-factory`、`git-guardrails-claude-code`、`setup-ts-deep-modules` 等）、`obra`（`using-superpowers`、`diagnosing-superpowers`）、`anthropics`（`academy-guide`、`discernment-nudge`、`internal-comms`）、`openai`（`migrate-to-codex`、`plugin-creator`、`skill-installer`）、`trailofbits` 非安全通用工具（`modern-cpp`、`writing-lean-proofs`、`open-sourcing` 等） |
| `packs/figma/` | 8 | Figma 设计到代码与设计系统套件：`figma`、`figma-use`、`figma-implement-design`、`figma-code-connect-components`、`figma-create-design-system-rules`、`figma-create-new-file`、`figma-generate-design`、`figma-generate-library`（注：受 Figma Developer Terms 约束） |
| `packs/google-cloud/` | 205 | Google Cloud / Vertex AI 全量技能：GKE、Cloud Run、BigQuery、AlloyDB、Spanner、SecOps、IAM、Genkit、Gemini API、Agent Platform 等（去除了插件目录重复副本） |
| `packs/google-ecosystem/` | 25 | Google 非 Cloud 产品技能：Google Ads API、Data Manager API、Google Analytics API、AdMob/IMA SDK、Sign-In with Google、DPoP、Gerrit、Migrate to Rust、LiteRT、Developer Knowledge |
| `packs/integrations-and-deploy/` | 10 | 多平台部署与研发协作：`vercel-deploy` `[Merged]`、`netlify-deploy`、`render-deploy`、`linear`、`sentry`、`define-goal`、`yeet`、`gh-cli`、`github-triage`、`devcontainer-setup` |
| `packs/mobile-and-native/` | 7 | 移动与桌面原生开发：`react-native-dev` `[Merged]`、`ios-application-dev`、`android-native-dev`、`flutter-dev`、`shader-dev`、`aspnet-core`、`winui-app` |
| `packs/notion/` | 4 | Notion 知识与研发协作套件：`notion-knowledge-capture`、`notion-meeting-intelligence`、`notion-research-documentation`、`notion-spec-to-implementation` |
| `packs/security-trailofbits/` | 86 | Trail of Bits 专业安全审计套件：CodeQL/Semgrep/SARIF 静态分析、Trailmark 代码图谱、AFL++/libFuzzer/Cargo-Fuzz/Atheris/LibAFL 模糊测试、智能合约漏洞扫描（Solana/Cairo/Cosmos/Algorand/Substrate/TON）、恒定时间密码学审计、YARA 规则、供应链风险与回归狩猎（注：CC-BY-SA-4.0 许可） |
| `packs/supabase/` | 1 | Supabase 平台全产品线指南 `supabase`（Auth、Edge Functions、Realtime、Storage、Vectors 等） |
| `packs/ui-polish-suite/` | 1 | `pbakaus/impeccable` 完整版 UI 设计打磨与实时 DOM 检查套件（含 40+ 子参考模块与浏览器脚本） |

---

> 如需检索任一 Pack 的具体技能列表，可直接查看对应 `packs/<pack-name>/` 目录或执行 `bash scripts/install.sh --list-packs`。
