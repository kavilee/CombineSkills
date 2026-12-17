# Third-Party Notices & License Attributions

`CombineSkills` consolidates and synthesizes Agent Skills from 13 upstream open-source and official repositories. All upstream copyrights, license texts, and attributions are preserved below and inside individual skill directories where applicable.

> [!IMPORTANT]
> Different upstream repositories and even individual skills within a repository carry different licenses (including **Apache-2.0**, **MIT**, **CC-BY-SA-4.0**, and **Figma Developer Terms**). Check the table below before redistributing or modifying specific packs.

---

## Upstream Repositories & Licenses

| Repository | Upstream URL | License | Scope & Notes |
| :--- | :--- | :--- | :--- |
| `anthropics/skills` | https://github.com/anthropics/skills | **Apache-2.0** (per-skill `LICENSE.txt`; `doc-coauthoring` unspecified) | Includes `THIRD_PARTY_NOTICES.md` for `imageio` (BSD-2-Clause) & `imageio-ffmpeg` (BSD-2-Clause). |
| `MiniMax-AI/skills` | https://github.com/MiniMax-AI/skills | **MIT** (with Apache-2.0/MIT credits in `CREDITS.md`) | Builds on `taste-skill` (Leon Lin), `canvas-design` / `algorithmic-art` (Anthropic, Apache-2.0), and `expo/skills` (Expo, MIT). |
| `mattpocock/skills` | https://github.com/mattpocock/skills | **MIT** (Copyright 2026 Matt Pocock) | Engineering workflows, TDD, architecture, and productivity skills. |
| `vercel-labs/skills` | https://github.com/vercel-labs/skills | **MIT** | `find-skills` discovery skill and `skills` CLI conventions. |
| `vercel-labs/agent-skills` | https://github.com/vercel-labs/agent-skills | Unspecified root license (MIT in companion `vercel-deploy`) | React, Next.js, Composition, View Transitions, Web Design & Writing guidelines. |
| `openai/skills` | https://github.com/openai/skills | **Mixed (Per-Skill `LICENSE.txt`)** | Most skills: **Apache-2.0**; Notion skills: **MIT** (Notion Labs, Inc.); `vercel-deploy`: **MIT** (Vercel); Figma skills (`packs/figma/`): **Figma Developer Terms (Beta)**. |
| `google/skills` | https://github.com/google/skills | **Apache-2.0** | Google Cloud, Vertex AI, Ads, Analytics, Identity, and Developer Knowledge skills. |
| `obra/superpowers` | https://github.com/obra/superpowers | **MIT** (Copyright 2025 Jesse Vincent) | Disciplined engineering workflow methodology skills. |
| `pbakaus/impeccable` | https://github.com/pbakaus/impeccable | **Apache-2.0** (with `NOTICE.md`) | UI design craft, anti-AI-slop critique, and frontend polish skills. |
| `supabase/agent-skills` | https://github.com/supabase/agent-skills | **MIT** (Copyright 2026 Supabase) | Supabase platform & PostgreSQL best-practices skills. |
| `cloudflare/skills` | https://github.com/cloudflare/skills | **Apache-2.0** | Cloudflare Workers, Durable Objects, Agents SDK, Wrangler, and `web-perf`. |
| `trailofbits/skills` | https://github.com/trailofbits/skills | **CC-BY-SA-4.0** (Attribution-ShareAlike 4.0 International) | Security auditing, Trailmark, CodeQL/Semgrep, fuzzing, and smart-contract scanners. |
| `leonxlnx/taste-skill` | https://github.com/leonxlnx/taste-skill | **MIT** | `design-taste-frontend` (tasteskill 2.5.1) anti-slop frontend design skill and browser finish gate. |
| `google-labs-code/design.md` | https://github.com/google-labs-code/design.md | **Apache-2.0** | `DESIGN.md` format specification, design philosophy, and CLI linting reference distilled into `skills/frontend-design/references/design-md-spec.md`. |
| `google-gemini/demolab` | https://github.com/google-gemini/demolab | **Apache-2.0** | Typography discipline (`gemini-frontend-design`) and 4K 2.5D parallax workflow (`nano-banana-parallax`) adapted into `skills/frontend-design/`. |
| `ArcadeAI/blueprint-mcp` | https://github.com/ArcadeAI/blueprint-mcp | Unspecified (concept/prompt-pattern inspiration only; no upstream code copied) | Layered architecture & learning-card prompt patterns distilled into `skills/architecture-diagram/`; async job lifecycle reference in `skills/mcp-builder/`. |

---

## Special License Notes

1. **Figma Skills (`packs/figma/*`)**: Governed by the [Figma Developer Terms](https://www.figma.com/legal/developer-terms/) (per `LICENSE.txt` inside each Figma skill directory). Offered as a Beta feature by Figma.
2. **Trail of Bits Skills (`packs/security-trailofbits/*`, `skills/modern-python`, and distilled audit concepts in `skills/security-audit` / `skills/code-review`)**: Licensed under **Creative Commons Attribution-ShareAlike 4.0 International (CC-BY-SA-4.0)**. Derivative works sharing adapted Trail of Bits materials must retain attribution and compatible ShareAlike terms.
3. **Notion Skills (`packs/notion/*`)**: Copyright 2025 Notion Labs, Inc., **MIT License**.
4. **Anthropic `imageio` / `imageio-ffmpeg` Notice**: Scripts bundled with Anthropic media/document skills may reference `imageio` and `imageio-ffmpeg` (BSD-2-Clause License).

For exact upstream commit SHAs pinned during the latest build, see [SOURCES.json](./SOURCES.json).
