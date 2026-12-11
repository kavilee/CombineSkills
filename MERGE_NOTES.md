# 深度融合说明（Merge Notes）

对于 12 个上游仓库中存在功能重叠或互补的技能，本项目没有采用简单的“多版本并列”或“机械拼接”，而是对 **16 组重叠技能**（覆盖 51 个上游技能源 + 若干蒸馏原则）进行了**深度阅读、脚本/参考资产整合与结构化重写**，最终产出了 12 个核心层技能（`skills/`）与 4 个可选包技能（`packs/`）。

---

## 一、核心层深度融合技能（`skills/`，12 项）

### 1. `skills/pdf`
- **合并来源**：`anthropics/skills` (`pdf`) + `openai/skills` (`pdf`) + `MiniMax-AI/skills` (`minimax-pdf`)
- **各家精华融合**：
  - **MiniMax**：Token 驱动的从零生成与排版重塑管线（`make.sh`、15 种文档类型、13 种 Playwright 封面模板、`content.json` 块支持图表/流程图/公式/参考文献）、单强调色排版克制原则（`references/design.md`），以及 CLI 表单检查/填写（`fill_inspect.py`、`fill_write.py`）。
  - **Anthropic**：完整的 AcroForm 与非可填（扫描/扁平）PDF 表单填写流程（`references/forms.md`，含 bbox 校验与缩放图检查）、`pypdf`/`pdfplumber`/`qpdf`/`reportlab`/`pypdfium2` 工程配方（`references/reference.md`）。
  - **OpenAI**：强制性的 Poppler `pdftoppm` 逐页渲染视觉 QA 闭环、ASCII 连字符与引用清洁规范。
- **保留资产**：17 个 `scripts/*.py|.sh|.js`、3 份 `references/*.md`、`assets/pdf.png` 及三方原始许可文件。

### 2. `skills/docx`
- **合并来源**：`anthropics/skills` (`docx`) + `MiniMax-AI/skills` (`minimax-docx`)
- **各家精华融合**：
  - **Anthropic**：`docx-js` 生成规范与常见陷阱（DXA 页宽、表格双宽、`ShadingType.CLEAR`、`outlineLevel`）、基于 `zipfile` 的安全解包、`merge_runs.py`、`comment.py` 四文件批注锚点系统、`accept_changes.py`、OOXML 校验（`office/validate.py`）与 LibreOffice + `pdftoppm` 逐页视觉审校。
  - **MiniMax**：.NET 8+ OpenXML SDK 命令行工具（`MiniMaxAIDocx.Cli`）与 C# 脚本示例（13 份学术/企业美学配方，含 IEEE/ACM/APA/Nature/GB/T 9704）、中文排版与高校论文多节分节规则（`C-2 Base-Replace`、清除直接格式）、XSD 门禁校验与故障排查指南。
- **保留资产**：Python 审校/批注脚本、`scripts/dotnet/` 完整 OpenXML 解决方案、18 份 `references/*.md`、预设样式与 XSD 文件。

### 3. `skills/xlsx`
- **合并来源**：`anthropics/skills` (`xlsx`) + `MiniMax-AI/skills` (`minimax-xlsx`)
- **各家精华融合**：
  - **Anthropic**：`openpyxl` / `pandas` / `markitdown` 数据分析与新建表格陷阱（双遍 `data_only` 读取、`keep_vba=True`、`rich_text=True`、图表 `DateAxis.crossAx=500`、禁用 Excel 2007 不兼容的 `_xlfn.` 动态溢出函数）、金融建模配色与数字格式规范、`recalc.py` 公式重算与零错误门禁。
  - **MiniMax**：无损格式与透视表的 XML 解包/编辑/打包工具集（`xlsx_unpack.py`、`xlsx_pack.py`、`xlsx_reader.py`、`xlsx_add_column.py`、`xlsx_insert_row.py`、`xlsx_shift_rows.py`、`style_audit.py`）、`minimal_xlsx` 模板以及静态公式检查脚本。
- **保留资产**：`scripts/` 全套 Python 与 `office/` 工具、7 份 `references/*.md`、`templates/minimal_xlsx/`。

### 4. `skills/pptx`
- **合并来源**：`anthropics/skills` (`pptx`) + `MiniMax-AI/skills` (`pptx-generator` + `pptx-plugin` 下 `color-font-skill`、`design-style-skill`、`ppt-editing-skill`、`ppt-orchestra-skill`、`slide-making-skill` 共 7 个技能)
- **各家精华融合**：
  - **Anthropic**：主题驱动的 PptxGenJS 工程架构、防文件损坏红线（禁止 `#` 前缀与 8 位 hex、禁止对象原地复用、`shadow.offset >= 0`、复合图坐标轴与 XML 转义）、安全字体清单（规避 `Aptos` 等渲染异常字体）、去 AI 模板感约束（禁用标题下划线与装饰性侧边条）、基于 XML 的母版/模板改造流程与内容-文件-视觉三重 QA。
  - **MiniMax（`pptx-generator` + `pptx-plugin`）**：模块化单页编排（`slide-XX.js` + `compile.js`）、5 类标准页型、18 套配色方案与 Platinum 令牌体系（`references/color-font.md`）、4 种圆角间距风格配方（`references/design-style.md`）与中文微软雅黑字体规范。
- **保留资产**：`scripts/`（`slide_text.py`、`thumbnail.py`、`add_slide.py`、`clean.py`、`apply_theme.js`、`office/`）、10 份整合后的 `references/*.md`。

### 5. `skills/frontend-design`
- **合并来源**：`anthropics/skills` (`frontend-design`) + `MiniMax-AI/skills` (`frontend-dev`) + `vercel-labs/agent-skills` (`web-design-guidelines`) + `pbakaus/impeccable` 核心审美与评审原则（完整交互式扩展套件另置于 `packs/ui-polish-suite/impeccable`）+ 蒸馏吸收 `google-labs-code/design.md` 与 `google-gemini/demolab`（`gemini-frontend-design`、`nano-banana-parallax`）
- **各家精华融合**：
  - **Anthropic**：主题锚定的强辨识度美学方向与两阶段设计规划。
  - **MiniMax**：布局、字体、动效系统（Framer Motion / GSAP / R3F 仅 GPU 属性动画）、转化文案框架（AIDA/PAS/FAB）、生成式艺术模板（p5.js/canvas）与多模态资产脚本。
  - **Vercel**：基于 Web Interface Guidelines 的 `file:line` 无障碍与交互 UX 审查规范。
  - **Impeccable**：反 AI 同质化（anti-AI-slop）工艺底线、认知负荷检查清单、Nielsen 10 原则与五维用户视角评审标尺。
  - **Google `design.md` & `demolab`**：具象参照优于形容词的设计哲学、`DESIGN.md` YAML/Markdown 双层规范与 `lint`/`diff` 校验流程（`references/design-md-spec.md`），以及正文 3 字号硬纪律与 4K 多平面 2.5D 滚动视差工作流（`references/parallax-25d-storytelling.md`）。
- **保留资产**：`scripts/minimax_*.py`、14 份 `references/*.md`、`templates/`、`canvas-fonts/`。

### 6. `skills/webapp-testing`
- **合并来源**：`anthropics/skills` (`webapp-testing`) + `openai/skills` (`playwright` + `playwright-interactive`)
- **各家精华融合**：
  - **模式 1（Anthropic）**：多服务生命周期脚本 `scripts/with_server.py` 与“先等待 `networkidle` 侦察 DOM，再执行断言操作”的 Playwright Python 模式。
  - **模式 2（OpenAI `playwright`）**：基于终端 `playwright-cli` 的快照驱动网页自动化与数据抓取。
  - **模式 3（OpenAI `playwright-interactive`）**：基于持久会话（`js_repl` / Electron / Web+Mobile）的功能与视觉联合 QA 闭环、视口适配校验与高分屏截图方案。
- **保留资产**：`scripts/with_server.py`、`scripts/playwright_cli.sh`、`examples/*.py`、`references/`（`cli.md`、`workflows.md`、`interactive-qa.md`）。

### 7. `skills/skill-creator`
- **合并来源**：`anthropics/skills` (`skill-creator`) + `openai/skills` (`.system/skill-creator`) + `obra/superpowers` (`writing-skills`) + `mattpocock/skills` (`writing-for-agents`)
- **各家精华融合**：
  - **Anthropic**：三层渐进式披露（Progressive Disclosure）与评测闭环（evals、benchmark、`eval-viewer`、触发描述优化）。
  - **OpenAI**：脚手架初始化（`init_skill.py`）、`openai.yaml` 元数据生成与自由度（degrees of freedom）分级规范。
  - **Obra**：面向 Skill 的 TDD 压力测试（防止 Agent 合理化偷懒）与 Graphviz 决策流规范。
  - **Matt Pocock**：信息层级、精确上下文指针、正面约束表达与冗余沉淀清理。
- **保留资产**：Anthropic 评测与打包脚本、OpenAI 初始化脚本、Obra 图渲染脚本、`eval-viewer/`、`agents/` 及 12 份 `references/*.md`。

### 8. `skills/code-review`
- **合并来源**：`mattpocock/skills` (`code-review`) + `MiniMax-AI/skills` (`pr-review`) + `obra/superpowers` (`requesting-code-review` + `receiving-code-review`) + 蒸馏自 `trailofbits/skills` (`differential-review`) 的风险分级差异审查要点
- **各家精华融合**：
  - **模式 A（发起/执行审查）**：Diff 锚定与风险分级（高/中/低风险触发器、`git blame`/`git log -S` 回归与调用面影响范围核查）、双轴并行子代理审查（工程规范 + Fowler 12 项坏味道 vs 需求规格与架构）、`references/code-reviewer-prompt.md` 提示词模板、PR 结构自动校验脚本。
  - **模式 B（接收并处理评审意见）**：6 步技术核实流程、反迎合原则（禁止空洞致谢/盲从修改）、歧义暂停澄清、YAGNI 校验与基于事实的理性反驳。
- **保留资产**：`references/`（`code-reviewer-prompt.md`、`structure-rules.md`、`quality-guidelines.md`）、`scripts/validate_skills.py`。

### 9. `skills/debugging`
- **合并来源**：`mattpocock/skills` (`diagnosing-bugs`) + `obra/superpowers` (`systematic-debugging`)
- **各家精华融合**：
  - 双重铁律：**先定位根因再改代码** + **先建立紧致可复现的红灯反馈环再提假设**。
  - 10 级反馈环优先级阶梯、脱敏前置检查、多组件边界埋点、逆向调用栈溯源（`references/root-cause-tracing.md`）、污染源二分脚本（`scripts/find-polluter.sh`）、条件等待（`references/condition-based-waiting.md`）、3–5 个可证伪假设排序、回归测试先行 + 纵深防御校验（`references/defense-in-depth.md`）与“连续修复 3 次失败触发架构重审”熔断机制。
- **保留资产**：`references/` 4 份文档与示例、`scripts/find-polluter.sh`、`scripts/hitl-loop.template.sh`。

### 10. `skills/tdd`
- **合并来源**：`mattpocock/skills` (`tdd`) + `obra/superpowers` (`test-driven-development`)
- **各家精华融合**：
  - Obra 铁律（未见失败测试前严禁编写生产代码，预写代码一律删除）+ Matt Pocock 领域词汇对齐与**公共测试接缝（Seam）前置约定**。
  - **垂直切片（Tracer-bullet）**：严格一测一实现，严禁水平铺设大量失败测试。
  - 独立字面预期（杜绝同义反复测试）、仅在系统边界 Mock 与 SDK 风格依赖注入（`references/mocking.md`）、行为导向测试范例（`references/tests.md`）以及变异检验思维（`references/writing-good-tests.md`）。
- **保留资产**：`references/`（`mocking.md`、`tests.md`、`writing-good-tests.md`）。

### 11. `skills/spec-and-planning`
- **合并来源**：`mattpocock/skills` (`to-spec` + `to-tickets` + `implement-spec` + `implement`) + `obra/superpowers` (`writing-plans` + `executing-plans`)
- **各家精华融合**：
  - 贯通 4 阶段工程流水线：(1) 合成带测试接缝的 Spec；(2) 拆解为垂直 Tracer-bullet Ticket DAG（Path A，含扩展-收缩大重构特例）或精细 TDD 实施计划（Path B，含接口契约、5 项自检与执行交接）；(3) 通过并行 Worktree 子代理（Mode A）或台账驱动的内联执行（Mode B，含 `scripts/task-start` / `scripts/task-done` 与 `Ruling:` 裁决记录）落地；(4) 全分支终审、真实环境复核与收尾。
- **保留资产**：`references/spec-and-ticket-templates.md`、`references/plan-template.md`、`scripts/task-start`、`scripts/task-done`。

### 12. `skills/security-audit`
- **合并来源**：`openai/skills` (`security-best-practices` + `security-threat-model` + `security-ownership-map`) + 蒸馏自 `trailofbits/skills` (`audit-context-building` + `sharp-edges`) 的通用上下文与危险 API 审查方法论
- **各家精华融合**：
  - 4 阶段通用安全审计闭环：(1) 代码库上下文与不变量测绘（调用链追踪、信任边界、`nothing found` 缺口标注）；(2) 仓库落地的威胁建模（资产、攻击面、滥用路径 `TM-001+` 与 `<repo>-threat-model.md`）；(3) 多语言框架安全最佳实践与 6 类 Sharp-Edges API 误用审查；(4) 基于 Git 历史的敏感代码所有权拓扑与 Bus-Factor 分析。
- **保留资产**：10 份语言/框架安全指南、`references/prompt-template.md`、`references/security-controls-and-assets.md`、`references/neo4j-import.md`、`scripts/*_ownership_map.py` 等。

---

## 二、可选包深度融合技能（`packs/`，4 项）

### 13. `packs/mobile-and-native/react-native-dev`
- **合并来源**：`vercel-labs/agent-skills` (`react-native-skills`) + `MiniMax-AI/skills` (`react-native-dev`)
- **融合内容**：Vercel Engineering 按性能影响排序的 37 条 React Native / FlashList / Reanimated / React Compiler 核心规则，与 MiniMax 的 Expo Router、NativeWind、Zustand/React Query、表单校验、原生能力、性能剖析与 Maestro 测试参考指南合二为一。

### 14. `packs/integrations-and-deploy/vercel-deploy`
- **合并来源**：`vercel-labs/agent-skills` (`deploy-to-vercel` + `vercel-cli-with-tokens` + `vercel-optimize`) + `openai/skills` (`vercel-deploy`)
- **融合内容**：覆盖交互式与零鉴权预览部署（`scripts/deploy.sh`）、CI/无头环境 `VERCEL_TOKEN` 运维与日志排查，以及部署后成本与性能优化完整分析管线（15 个 `.mjs` 脚本与参考手册）。

### 15. `packs/cloudflare/cloudflare-deploy`
- **合并来源**：`openai/skills` (`cloudflare-deploy`) + `cloudflare/skills` (`cloudflare-app-bootstrap`)
- **融合内容**：合并本地快速启动与绑定/密钥/D1 迁移验证流程（`cloudflare-app-bootstrap`），以及 Cloudflare 7 大架构决策树与 62 个产品参考索引（`cloudflare-deploy`）。

### 16. `packs/ai-platforms-and-media/openai-docs`
- **合并来源**：`openai/skills` (`.curated/openai-docs` + `.system/openai-docs`)
- **融合内容**：采用 `.system` 中更新的 `SKILL.md` 工作流（含 API Key 鉴权前置检查、Codex 手册拉取脚本与 Surface Map），同时整合 `.curated` 中更新的 `references/latest-model.md`（保留 `gpt-image-2` 与 `gpt-image-1.5` 最新参考）。
