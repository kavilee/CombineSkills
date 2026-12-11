---
name: cloudflare-deploy
description: "Bootstrap, configure, verify locally, and deploy applications and infrastructure on Cloudflare using Workers, Pages, D1, R2, KV, Durable Objects, Workflows, AI, and security services. Use when the user asks to set up a Cloudflare Workers app locally (bindings, secrets, migrations, local request verification) or deploy, host, publish, or architect a project on Cloudflare."
---

# Cloudflare Deploy & Bootstrap

Unified workflow for taking a Cloudflare application from local setup and verified bindings to production deployment across Workers, Pages, storage, AI, networking, and security services.

## Prerequisites & Authentication

- **Sandbox network calls:** When sandboxing blocks Cloudflare deployment or remote calls, rerun with `sandbox_permissions=require_escalated` (ask/notify as required by policy). Deployments may take a few minutes; use appropriate timeouts.
- **Authenticate only when needed:** Do not make remote login or deployment a blanket prerequisite for purely local setup. Before remote provisioning, `wrangler deploy`, `wrangler pages deploy`, `cf deploy`, or `npm run deploy`, verify auth:
  ```bash
  npx wrangler whoami    # Shows account if authenticated
  ```
  If unauthenticated, see [references/wrangler/auth.md](references/wrangler/auth.md):
  - Local / interactive: `wrangler login` (one-time OAuth)
  - CI / headless: set `CLOUDFLARE_API_TOKEN`

---

## Part 1: Local App Bootstrap & Verification

Take an existing Cloudflare app from its current state to a working local request that exercises real application behavior. Preserve the user's framework, package manager, CLI, and existing services.

### 1. Start From the Project

- Inspect the app directory, lockfile, `package.json` scripts, framework/adapter versions, Cloudflare configuration (`cloudflare.config.ts`, `wrangler.jsonc`, or `wrangler.toml`), and existing setup docs. In a monorepo, locate the application root first.
- Install from the existing lockfile and follow existing conventions.
- If the project has **no** Cloudflare configuration yet, set it up first using `frameworks-on-cloudflare` (for framework apps) or `cf-cli`. Edit the source of framework-generated config rather than replacing a working app with a starter.

### 2. Connect Only Needed Resources & Initialize Data

- Map each binding in application code to an existing resource or a new local resource, keeping names consistent across code and configuration.
- **Preserve existing resource identifiers:** omitting an ID causes a new resource to be provisioned on the next deploy.
- **Automatic provisioning differs by CLI** (read [automatic provisioning](https://developers.cloudflare.com/workers/wrangler/configuration/index.md#automatic-provisioning) first):
  - **Wrangler:** `wrangler dev` creates persistent local resources; `wrangler deploy` provisions remote resources and writes IDs back to the config file.
  - **`cf`:** `cf deploy` provisions missing resources without writing IDs back to `cloudflare.config.ts` — record reported IDs in config manually.
- **Local vs. remote bindings:** Choose the dev command from the app's scripts and [local development guide](https://developers.cloudflare.com/workers/local-development/index.md). Use the framework's Workers dev integration (a frontend-only dev server does not validate Worker bindings). Identify which bindings are simulated vs. remote before exercising writes.
- **Data initialization & migrations:**
  - Preserve existing migration tooling and initialize only the state needed for the first meaningful request.
  - **D1:** Pass `--local` or `--remote` explicitly to `wrangler d1 migrations apply`. Only run `--remote` when the requested setup includes remote database changes.
  - **Durable Objects:** Use [class migration configuration](https://developers.cloudflare.com/durable-objects/reference/durable-objects-migrations/index.md), not D1 SQL migrations.

### 3. Resolve Configuration & Secrets

- Classify every required value by consumer: **build process**, **browser bundle**, or **Worker runtime**. Never expose private runtime credentials in public client configuration.
- Use Workers secrets (`wrangler secret put` / runtime secrets) for deployed runtime secrets and build environment settings for build-time variables.
- **Local secrets:** Follow [local secret loading](https://developers.cloudflare.com/workers/local-development/environment-variables/index.md) (`.dev.vars` / `.env` precedence) in Wrangler/Vite projects, or check `cf cli search` in `cf` projects. Reuse the project's chosen secret file, ensure real secrets are in `.gitignore`, and provide safe placeholders for missing values. Remind the user that local secrets do not deploy automatically.

### 4. Regenerate Types & Verify a Real Request

- After config changes, regenerate binding/runtime types via the project script (`wrangler types` or `cf workers types`). Never hand-edit generated declarations.
- Run existing build and type checks.
- Start the actual Workers dev workflow and exercise a representative route or UI action that touches bindings. Verify both the HTTP response and the intended state change (not merely that the server started).
- Report the tested URL/action, which resources are local vs. remote, any missing credentials or unverified services, and update setup docs with reproducible install/init/dev commands. Proceed to deployment only when requested.

---

## Part 2: Architecture Decision Trees

Use these decision trees to select the right Cloudflare products, then load the detailed guides under `references/<product>/`:

### Run Code
```
Need to run code?
├─ Serverless functions at the edge → references/workers/
├─ Full-stack web app with Git deploys → references/pages/
├─ Stateful coordination/real-time → references/durable-objects/
├─ Long-running multi-step jobs → references/workflows/
├─ Run containers → references/containers/
├─ Multi-tenant (customers deploy code) → references/workers-for-platforms/
├─ Scheduled tasks (cron) → references/cron-triggers/
├─ Lightweight edge logic (modify HTTP) → references/snippets/
├─ Process Worker execution events (logs/observability) → references/tail-workers/
└─ Optimize latency to backend infrastructure → references/smart-placement/
```

### Store Data
```
Need storage?
├─ Key-value (config, sessions, cache) → references/kv/
├─ Relational SQL → references/d1/ (SQLite) or references/hyperdrive/ (Postgres/MySQL)
├─ Object/file storage (S3-compatible) → references/r2/
├─ Message queue (async processing) → references/queues/
├─ Vector embeddings (AI/semantic search) → references/vectorize/
├─ Strongly-consistent per-entity state → references/durable-objects/ (DO storage)
├─ Secrets management → references/secrets-store/
├─ Streaming ETL to R2 → references/pipelines/
└─ Persistent cache (long-term retention) → references/cache-reserve/
```

### AI / ML, Networking, Security, Media & IaC
- **AI/ML:** Inference → `references/workers-ai/`; Vector DB → `references/vectorize/`; Stateful AI agents → `references/agents-sdk/`; Multi-provider caching/routing → `references/ai-gateway/`; Search widget → `references/ai-search/`.
- **Networking:** Local tunnel → `references/tunnel/`; TCP/UDP proxy → `references/spectrum/`; WebRTC TURN → `references/turn/`; Private interconnect → `references/network-interconnect/`; Routing → `references/argo-smart-routing/`; Backend latency → `references/smart-placement/`; Real-time video/audio → `references/realtimekit/` or `references/realtime-sfu/`.
- **Security:** WAF & credential leak detection → `references/waf/`; DDoS → `references/ddos/`; Bot detection → `references/bot-management/`; API protection → `references/api-shield/`; CAPTCHA alternative → `references/turnstile/`.
- **Media & Content:** Images → `references/images/`; Video streaming → `references/stream/`; Browser automation → `references/browser-rendering/`; Third-party scripts → `references/zaraz/`.
- **IaC:** `references/pulumi/`, `references/terraform/`, or `references/api/`.

---

## Part 3: Production Deployment & Product Index

Once local checks pass and auth is verified (`npx wrangler whoami`), load the target runtime's reference before deploying:
- Workers: `npx wrangler deploy` (see [references/workers/README.md](references/workers/README.md) and [references/wrangler/README.md](references/wrangler/README.md))
- Pages: `npx wrangler pages deploy <dir>` (see [references/pages/README.md](references/pages/README.md))
- `cf` projects: `cf deploy` (record newly provisioned resource IDs in `cloudflare.config.ts`)

### Product Index

| Category | Products & Reference Directories |
|---|---|
| **Compute & Runtime** | [Workers](references/workers/README.md), [Pages](references/pages/README.md), [Pages Functions](references/pages-functions/README.md), [Durable Objects](references/durable-objects/README.md), [Workflows](references/workflows/README.md), [Containers](references/containers/README.md), [Workers for Platforms](references/workers-for-platforms/README.md), [Cron Triggers](references/cron-triggers/README.md), [Tail Workers](references/tail-workers/README.md), [Snippets](references/snippets/README.md), [Smart Placement](references/smart-placement/README.md) |
| **Storage & Data** | [KV](references/kv/README.md), [D1](references/d1/README.md), [R2](references/r2/README.md), [Queues](references/queues/README.md), [Hyperdrive](references/hyperdrive/README.md), [DO Storage](references/do-storage/README.md), [Secrets Store](references/secrets-store/README.md), [Pipelines](references/pipelines/README.md), [R2 Data Catalog](references/r2-data-catalog/README.md), [R2 SQL](references/r2-sql/README.md) |
| **AI & ML** | [Workers AI](references/workers-ai/README.md), [Vectorize](references/vectorize/README.md), [Agents SDK](references/agents-sdk/README.md), [AI Gateway](references/ai-gateway/README.md), [AI Search](references/ai-search/README.md) |
| **Networking** | [Tunnel](references/tunnel/README.md), [Spectrum](references/spectrum/README.md), [TURN](references/turn/README.md), [Network Interconnect](references/network-interconnect/README.md), [Argo Smart Routing](references/argo-smart-routing/README.md), [Workers VPC](references/workers-vpc/README.md) |
| **Security** | [WAF](references/waf/README.md), [DDoS](references/ddos/README.md), [Bot Management](references/bot-management/README.md), [API Shield](references/api-shield/README.md), [Turnstile](references/turnstile/README.md) |
| **Media & Content** | [Images](references/images/README.md), [Stream](references/stream/README.md), [Browser Rendering](references/browser-rendering/README.md), [Zaraz](references/zaraz/README.md) |
| **Real-Time** | [RealtimeKit](references/realtimekit/README.md), [Realtime SFU](references/realtime-sfu/README.md) |
| **Developer Tools** | [Wrangler](references/wrangler/README.md), [Miniflare](references/miniflare/README.md), [C3](references/c3/README.md), [Observability](references/observability/README.md), [Analytics Engine](references/analytics-engine/README.md), [Web Analytics](references/web-analytics/README.md), [Sandbox](references/sandbox/README.md), [Workerd](references/workerd/README.md), [Workers Playground](references/workers-playground/README.md) |
| **IaC & API** | [Pulumi](references/pulumi/README.md), [Terraform](references/terraform/README.md), [API](references/api/README.md) |
| **Other Services** | [Email Routing](references/email-routing/README.md), [Email Workers](references/email-workers/README.md), [Static Assets](references/static-assets/README.md), [Bindings](references/bindings/README.md), [Cache Reserve](references/cache-reserve/README.md) |

---

## Troubleshooting & Skill Feedback

- **Escalated network access:** If `wrangler deploy` fails due to sandbox network timeouts, DNS errors, or connection resets, ask to rerun with `sandbox_permissions=require_escalated`.
- **Skill feedback:** If the user reports incorrect, outdated, or missing Cloudflare skill guidance, follow [references/skill-feedback.md](references/skill-feedback.md) (scrub all credentials/IDs/internal URLs and get explicit user approval before opening any public GitHub issue).
- **Licenses:** [LICENSE.txt](LICENSE.txt) (OpenAI skills) and [LICENSE-cloudflare-skills.txt](LICENSE-cloudflare-skills.txt) (Cloudflare skills).
