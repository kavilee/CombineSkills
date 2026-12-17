# CombineSkills — 跨平台 Agent Skills 整合库

`CombineSkills` 汇集并深度整理了 **13 个高星开源及官方 Agent Skills 仓库**，经过全量去重、分层归类与重叠技能深度融合重写，最终沉淀为 **472 个全局无冲突技能**：
- **核心层 [`skills/`](./skills)**（50 个）：精选高频通用工程、文档、前端、测试、安全与工具构建技能，默认加载，避免撑爆 Agent 上下文。
- **可选包 [`packs/`](./packs)**（12 个包，共 422 个）：云平台、Figma、Notion、移动端、深度安全审计等垂直领域包，按需启用。

兼容 **Antigravity**、**Claude Code**、**OpenAI Codex**、**Cursor** 及 `npx skills` 等遵循 Agent Skills 标准（`<skill-name>/SKILL.md` 一级目录规范）的工具。

---

## 目录架构

```text
CombineSkills/
├── .agents/skills.json        # Antigravity 工作区默认配置（仅加载核心 skills/）
├── skills/                    # 核心层：50 个高频通用技能（含 12 个深度融合版）
├── packs/                     # 可选包：12 个垂直领域包，共 422 个技能
│   ├── ai-platforms-and-media/   (18)
│   ├── cloudflare/               (23)
│   ├── experimental-and-misc/    (34)
│   ├── figma/                    (8)
│   ├── google-cloud/             (205)
│   ├── google-ecosystem/         (25)
│   ├── integrations-and-deploy/  (10)
│   ├── mobile-and-native/        (7)
│   ├── notion/                   (4)
│   ├── security-trailofbits/     (86)
│   ├── supabase/                 (1)
│   └── ui-polish-suite/          (1)
├── scripts/
│   ├── fetch_upstream.py      # 一键拉取/更新 13 个上游仓库并记录 commit
│   ├── assemble_non_merged.py # 独立技能去重装配脚本
│   ├── validate_skills.py     # 全库结构、Frontmatter、唯一性与相对链接校验
│   └── install.sh             # 跨平台安装脚本（支持按需勾选 packs）
├── CATALOG.md                 # 472 个技能完整分类索引
├── MERGE_NOTES.md             # 16 组重叠技能的深度融合说明
├── SOURCES.json               # 13 个上游仓库清单与固定 Commit SHA
└── THIRD_PARTY_NOTICES.md     # 第三方开源协议与版权声明
```

---

## 上游仓库来源（13 个）

| 来源 | 仓库 | 性质 | 协议 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| 用户指定 | `MiniMax-AI/skills` | 官方 | MIT | 办公文档（docx/pdf/xlsx/pptx）、前后端/移动端开发、Shader 与多模态 |
| 用户指定 | `mattpocock/skills` | 精选工程 | MIT | TDD、Code Review、Bug 诊断、深模块设计、Spec/Tickets、grill-me 等 |
| 用户指定 | `anthropics/skills` | 官方 | Apache-2.0 | 文档套件、前端设计、Playwright 测试、MCP Builder、Skill Creator |
| 用户指定 | `vercel-labs/skills` | 官方 CLI | MIT | `find-skills` 技能发现与开放 Skills CLI 工具 |
| 用户指定 | `openai/skills` | 官方 | 混合（多为 Apache-2.0） | Codex 精选：Figma/Notion 套件、GitHub CI/PR、安全审计、部署与媒体 |
| 用户指定 | `google/skills` | 官方 | Apache-2.0 | Google Cloud/Vertex AI（205 项）、Ads/Analytics/Identity/Developer 等 |
| 同步精选 | `vercel-labs/agent-skills` | 官方 | — | React/Next.js 性能优化、组合模式、View Transitions、Web 设计与写作规范 |
| 同步精选 | `obra/superpowers` | 社区高口碑 | MIT | 纪律化工程方法论：头脑风暴、计划、TDD、系统调试、评审与验证 |
| 同步精选 | `pbakaus/impeccable` | 社区高口碑 | Apache-2.0 | 前端 UI 审美打磨、反 AI 模板感评审与实时浏览器 DOM 审查 |
| 同步精选 | `supabase/agent-skills` | 官方 | MIT | Postgres 最佳实践（已纳入核心层）与 Supabase 平台开发指南 |
| 同步精选 | `cloudflare/skills` | 官方 | Apache-2.0 | Workers、Durable Objects、Agents SDK、Wrangler 与 `web-perf` |
| 同步精选 | `trailofbits/skills` | 安全权威 | CC-BY-SA-4.0 | Trailmark、CodeQL/Semgrep、Fuzzing、智能合约审计与供应链风险分析 |
| 用户指定 | `leonxlnx/taste-skill` | 社区高口碑 | MIT | `design-taste-frontend`：高审美反 AI 模板感前端设计与浏览器检查门禁 |

详细 Commit SHA 见 [SOURCES.json](./SOURCES.json)，许可注意事项见 [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md)。

---

## 快速使用

### 1. Antigravity
- **当前仓库内开箱即用**：仓库内置 [`.agents/skills.json`](./.agents/skills.json)，自动加载全部 50 个核心技能。
- **全局生效**：生成或更新 `~/.gemini/config/skills.json` 配置片段（可按需附加任意 `packs`）：
  ```bash
  bash scripts/install.sh --target antigravity --pack figma --pack cloudflare
  ```

### 2. Claude Code / OpenAI Codex / Cursor
使用安装脚本通过软链接挂载核心技能与所需扩展包（推荐先加 `--dry-run` 预览）：

```bash
# 查看所有可选包及技能数量
bash scripts/install.sh --list-packs

# 预览安装到 Claude Code（核心 + Figma + Notion）
bash scripts/install.sh --target claude --pack figma --pack notion --dry-run

# 实际安装到 Claude Code / Codex / Cursor
bash scripts/install.sh --target claude --pack integrations-and-deploy
bash scripts/install.sh --target codex --pack mobile-and-native
bash scripts/install.sh --target cursor --pack ui-polish-suite

# 安装到所有支持的 Agent，并包含全部扩展包（注意上下文体积）
bash scripts/install.sh --target all --all-packs
```

---

## 维护与校验

### 全库校验
验证全部目录结构、YAML Frontmatter、`name` 一致性、全局零重名以及相对路径链接有效性：
```bash
python3 scripts/validate_skills.py
```

### 同步上游更新
如需重新拉取 13 个上游仓库到 `.upstream/`（已加入 `.gitignore`）以比对更新：
```bash
python3 scripts/fetch_upstream.py
```

---

## 相关文档
- [CATALOG.md](./CATALOG.md)：472 个技能完整分类索引
- [MERGE_NOTES.md](./MERGE_NOTES.md)：16 组深度融合技能的合并逻辑与保留资产清单
- [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md)：各上游仓库开源协议与特别声明
