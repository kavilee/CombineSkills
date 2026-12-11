---
name: openai-docs
description: "Use when the user asks how to build with OpenAI products or APIs, asks about Codex itself or choosing Codex surfaces, needs up-to-date official documentation with citations, help choosing the latest model for a use case, or model upgrade and prompt-upgrade guidance; use OpenAI docs MCP tools for non-Codex docs questions, use the Codex manual helper first for broad Codex self-knowledge, and restrict fallback browsing to official OpenAI domains."
---

# OpenAI Docs

Provide authoritative, current guidance from OpenAI developer docs using the `developers.openai.com` MCP server. "Docs MCP" means `mcp__openaiDeveloperDocs__search_openai_docs` and `mcp__openaiDeveloperDocs__fetch_openai_doc`; for API reference, schema, parameter, or required-field questions, also use `mcp__openaiDeveloperDocs__get_openapi_spec` when available. Official-domain web search is fallback after those tools are unavailable or unhelpful. Broad Codex questions use the manual helper before Docs MCP. This skill also owns model selection, API model migration, and prompt-upgrade guidance.

## API Key Setup

For requests to build, run, configure, debug, or implement an API-backed app, script, CLI, generator, or tool, use `openai-platform-api-key` first when available. After that credential gate is resolved, return here for current docs as needed.

Use this skill directly for docs-only questions, citations, model/API guidance, conceptual explanations, and examples that do not require building or running an API-backed artifact.

## Workflow Configuration

### Source Priority

- For Codex self-knowledge, use the Codex source route below; it owns when to use the manual helper, Docs MCP, or bounded uncertainty.
- For non-Codex OpenAI docs questions, use `mcp__openaiDeveloperDocs__search_openai_docs` to find the most relevant doc pages.
- Fetch the relevant page with `mcp__openaiDeveloperDocs__fetch_openai_doc` before answering. If search is noisy, run a narrower Docs MCP search; when any plausible official OpenAI docs URL is known or found, try fetching that URL through Docs MCP before relying on web-search content.
- For API reference, schema, parameter, or required-field questions, use `mcp__openaiDeveloperDocs__get_openapi_spec` when available to verify the API shape alongside the relevant guide or reference page.
- Use `mcp__openaiDeveloperDocs__list_openai_docs` only when you need to browse or discover non-Codex pages without a clear query.
- For model-selection, "latest model", or default-model questions, fetch `https://developers.openai.com/api/docs/guides/latest-model.md` first. If unavailable, load [references/latest-model.md](references/latest-model.md).
- For model upgrades or prompt upgrades, run `node scripts/resolve-latest-model-info.js` only when the target is latest/current/default or otherwise unspecified; otherwise preserve the explicitly requested target.
- Preserve explicit target requests: if the user names a target model like "migrate to GPT-5.4", keep that requested target even if `latest-model.md` names a newer model. Mention newer guidance only as optional.
- If current remote guidance is needed, fetch both returned migration and prompting guide URLs directly. If direct fetch fails, use MCP/search fallback; if that also fails, use bundled fallback references and disclose the fallback.

## OpenAI Product Snapshots

1. **Apps SDK:** Build ChatGPT apps by providing a web component UI and an MCP server exposing your app's tools to ChatGPT.
2. **Responses API:** Unified endpoint designed for stateful, multimodal, tool-using interactions in agentic workflows.
3. **Chat Completions API:** Generate a model response from a list of messages comprising a conversation.
4. **Codex:** OpenAI's coding agent for software development that writes, understands, reviews, and debugs code.
5. **gpt-oss:** Open-weight OpenAI reasoning models (`gpt-oss-120b` and `gpt-oss-20b`) released under Apache 2.0.
6. **Realtime API:** Low-latency, multimodal experiences including natural speech-to-speech conversations.
7. **Agents SDK:** Toolkit for building agentic apps where a model uses tools and context, hands off to other agents, streams partial results, and keeps full traces.

## Codex Self-Knowledge

Use this path for questions about Codex itself: configuring, extending, operating, troubleshooting, local state, product surfaces, or where Codex behavior should live. A codebase merely mentioning a plugin, skill, hook, MCP server, browser, or automation is not enough — answer generic software tasks directly.

### Source Route

The Codex manual is the first source for broad Codex synthesis (treat the manual and Docs MCP as distinct lanes). For published-user Codex product answers, the route is: the manual, Docs MCP when called for, official OpenAI web fallback, and callable capabilities surfaced in the current session.

For broad Codex behavior, setup, customization, skills, plugins, MCP, hooks, `AGENTS.md`, automations, surfaces, local state, or system-map questions:

1. Reuse a same-thread manual and outline path when still fresh (under ~1 day old and from the current thread).
2. Otherwise run the skill-local helper first in normal writable sessions. Skip without trying only when the session is explicitly read-only, shell execution is unavailable, or policy forbids temp cache.
3. Default temp cache resolution order: `$TMPDIR/openai-docs-cache`, `%TEMP%\openai-docs-cache`, `%TMP%\openai-docs-cache`, `/private/tmp/openai-docs-cache`, `/tmp/openai-docs-cache`.
4. Run directly from this skill directory (falls back to `curl` when native `fetch` fails or proxy env vars are set):
   ```bash
   node scripts/fetch-codex-manual.mjs
   ```
   Pass `--cache-dir <cache-dir>` if overriding the cache dir.
5. The helper verifies freshness, writes `codex-manual.md`, and emits `codex-manual.outline.md` (mapping source pages and headings to line ranges). Search targeted manual sections and stop expanding sources once a claim is resolved.
6. If the helper is skipped or fails due to policy/environment, fall back to Docs MCP (`search_openai_docs` → `fetch_openai_doc`), then official-domain web search (`developers.openai.com`, `platform.openai.com`), then bounded uncertainty.
7. For undocumented or private-looking model slugs, mode labels, entitlement labels, or rollout names, answer from current public docs plus bounded uncertainty. For support diagnostics, answer layer-by-layer (installed/enabled plugin → connector/app auth → MCP setup → workspace/admin policy → restart/new thread → support/feedback). If official docs conflict with verified current-session callable behavior, state the conflict and prefer verified current-session behavior.

### Surface Map

Recommend the smallest Codex surface matching the scope (split mixed-scope requests instead of forcing one answer):

- **Prompt / thread context** → one-off task constraints.
- **`AGENTS.md`** → durable repo conventions, commands, verification steps, and review expectations (closest nested file applies).
- **`.codex/config.toml`** → trusted-repo Codex settings (sandbox, MCP, hooks, model, reasoning defaults); keep distinct from `requirements.toml` constraints and admin policy.
- **Global config / guidance** → personal defaults across repos.
- **Skill** → reusable task workflow with references or scripts.
- **Plugin** → installable bundle of skills, commands, tools, MCP config, hooks, assets, apps, or marketplace metadata.
- **MCP server / app connector** → live external data/actions or authorized private workspace data (Google Docs, Calendar, Slack, GitHub, Notion).
- **Automation** → scheduled checks, reminders, or monitors (use thread heartbeat when continuity in an existing thread matters).
- **Hook** → lifecycle enforcement around tool calls, commands, or file edits.

**Quick product map:** CLI = terminal-first local repo work; IDE extension = editor-attached coding; Codex app = desktop planning, review, and interactive work; cloud/web = hosted parallel/offloaded work; Browser Use / in-app browser = Codex-controlled web testing; Chrome extension = user's Chrome profile; Computer Use = desktop apps and OS UI.

### Boundaries & Output

- API key auth does not imply ChatGPT, cloud task, or connector access.
- Sandbox/network denials require scoped escalation with clear justification; destructive commands, out-of-workspace writes, or broad access changes require explicit approval.
- Memory reflects user preferences/context, not current external facts; explicit prompt instructions win.
- For affirmative surface-selection answers, include: **recommendation**, **why**, **what to avoid**, and **manual/source evidence**.
- Common Codex citation anchors: `concepts/customization#agents-guidance`, `concepts/customization#skills`, `plugins/build#plugin-structure`, `concepts/customization#mcp`, `config-advanced#hooks`, `app/automations#thread-automations`, `config-reference#configtoml`.

## If MCP Server Is Missing

If Docs MCP tools fail or are unavailable:

1. Run: `codex mcp add openaiDeveloperDocs --url https://developers.openai.com/mcp`
2. If blocked by permissions/sandboxing, retry with escalated permissions and a 1-sentence justification.
3. Ask the user to run the install command only if the escalated attempt fails, then restart Codex and re-run the search/fetch.

## Workflow

1. Classify the request: general docs lookup, Codex self-knowledge, model selection, model-string upgrade, prompt-upgrade guidance, or broader API/provider migration.
2. For Codex self-knowledge, follow the Codex Source Route above.
3. For model selection or upgrades:
   - Fetch `https://developers.openai.com/api/docs/guides/latest-model.md` first for latest/current/default guidance; follow explicit links from it over derived URLs.
   - Preserve explicit named targets (e.g., "migrate to GPT-5.4"), mentioning newer models only as optional.
   - For dynamic latest/current/default upgrades, run `node scripts/resolve-latest-model-info.js`, then fetch both returned guide URLs directly (falling back to Docs MCP, official-domain search, or bundled references with disclosure).
4. Keep model upgrades narrow and behavior-preserving: update active OpenAI API model defaults and directly related prompts only when safe. Leave historical docs, eval baselines, fixtures, pricing tables, provider registries, and low-cost fallbacks unchanged unless explicitly asked.
5. Keep SDK, tooling, IDE, plugin, shell, auth, and provider migrations separate from model-and-prompt upgrades unless explicitly requested. If an upgrade requires API-surface, schema, or tool-handler changes, report it as blocked or confirmation-needed.
6. For general docs lookups, start with a compact 2–6 term title-like query, fetch the exact page/section, and answer with concise citations.

## Reference Map

- `https://developers.openai.com/api/docs/guides/latest-model.md` → live model-selection and latest/default model guidance.
- `https://developers.openai.com/codex/codex-manual.md` → live Codex self-knowledge manual (normally accessed via [scripts/fetch-codex-manual.mjs](scripts/fetch-codex-manual.mjs)).
- [scripts/fetch-codex-manual.mjs](scripts/fetch-codex-manual.mjs) → Codex manual fetch, freshness check, temp cache, and outline generator.
- [scripts/resolve-latest-model-info.js](scripts/resolve-latest-model-info.js) → resolves latest model ID and upgrade/prompting guide links.
- [references/latest-model.md](references/latest-model.md) → bundled fallback for model selection (includes `gpt-5.5` through `gpt-image-2` / `gpt-image-1.5` and audio/video/embedding models).
- [references/upgrade-guide.md](references/upgrade-guide.md) → bundled fallback for model upgrades and migration planning.
- [references/prompting-guide.md](references/prompting-guide.md) → bundled fallback for prompt rewrites and prompt-behavior upgrades.
- [LICENSE.txt](LICENSE.txt) → OpenAI skills license.

## Quality & Tooling Rules

- Treat OpenAI docs as the source of truth; never invent pricing, availability, parameters, or breaking changes.
- Keep quotes short and prefer paraphrase with citations; note differences if multiple doc pages disagree.
- Use Docs MCP before web search for non-Codex docs; restrict fallback web search to `developers.openai.com` and `platform.openai.com`.
