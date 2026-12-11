---
name: vercel-deploy
description: "Deploy, manage, and optimize applications on Vercel. Use when the user asks to deploy or push an app live, create a preview or production deployment, deploy via CLI or CI access tokens (`VERCEL_TOKEN`), manage Vercel env vars or domains, or reduce Vercel costs and improve performance (Function Invocations, Build Minutes, Fast Data Transfer, Core Web Vitals, Bot Management, Fluid compute, or observability audits)."
---

# Vercel Deploy & Optimize

End-to-end Vercel lifecycle covering (1) interactive & zero-auth preview/production deployments, (2) headless/CI token-based deployments & project operations, and (3) observability-first post-deploy cost & performance optimization.

## Mode Routing

| User Need | Go To |
|---|---|
| Deploy app, get preview/live URL, link project, or deploy without an account | [Part 1](#part-1-gather-project-state--team-scope) → [Part 2](#part-2-interactive--zero-auth-deployments) |
| Deploy or configure env vars/domains using `VERCEL_TOKEN` (CI/headless) | [Part 3](#part-3-token-based-cli--operations) |
| Audit Vercel bill, slow/expensive routes, caching, CWV, or Observability Plus | [Part 4](#part-4-post-deploy-cost--performance-optimization) |

**Global rules:**
- **Always deploy as preview** unless the user explicitly asks for production.
- **Never curl or fetch the deployed URL** to verify it works after deploying — return the URL directly.
- **Never pass `VERCEL_TOKEN` via `--token`** on the command line (exposes secrets in shell history/process lists); export `VERCEL_TOKEN` in the environment instead.
- **Never modify `.vercel/` files directly**; let the Vercel CLI manage them.

---

## Part 1: Gather Project State & Team Scope

Before deploying interactively, run these four read-only checks:

```bash
# 1. Check for a git remote
git remote get-url origin 2>/dev/null

# 2. Check if locally linked to a Vercel project (either file means linked)
cat .vercel/project.json 2>/dev/null || cat .vercel/repo.json 2>/dev/null

# 3. Check if the Vercel CLI is installed and authenticated
vercel whoami 2>/dev/null

# 4. List available teams (if authenticated)
vercel teams list --format json 2>/dev/null
```

**Safety rule:** Do **not** run `vercel project inspect`, `vercel ls`, or `vercel link` to probe an unlinked directory — without `.vercel/` config they interactively prompt or silently link as a side effect. Only `vercel whoami` (and `command -v vercel`) is safe anywhere.

### Team Selection

- If `.vercel/project.json` or `.vercel/repo.json` exists, its `orgId` already sets the team.
  - `.vercel/project.json` comes from `vercel link` (`projectId`, `orgId`).
  - `.vercel/repo.json` comes from `vercel link --repo` (`orgId`, `remoteName`, `projects` map).
- If unlinked and the user belongs to multiple teams, present team slugs as a bulleted list, ask which team to use, and pass `--scope <team-slug>` on all CLI commands (`vercel link`, `vercel deploy`, `vercel inspect`, etc.). Skip prompting if only one team or personal account exists.

---

## Part 2: Interactive & Zero-Auth Deployments

Choose the path matching the checks from Part 1:

### A. Linked (`.vercel/` exists) + Git Remote → Git Push (Preferred)

1. **Ask before pushing** — never run `git push` without explicit user approval.
2. Commit and push (`git add . && git commit -m "deploy: <summary>" && git push`). Non-production branches create preview deployments; the production branch triggers production.
3. Retrieve the preview URL if authenticated:
   ```bash
   sleep 5
   vercel ls --format json
   ```
   Read `url` from the latest entry in `deployments` (or direct the user to the Vercel dashboard / git commit checks if unauthenticated).

### B. Linked (`.vercel/` exists) + No Git Remote → `vercel deploy`

Use `--no-wait` so builds don't block, and allow up to 10 minutes (`600000ms`) if running synchronously:

```bash
vercel deploy [path] -y --no-wait
# Production (only when explicitly requested):
vercel deploy [path] --prod -y --no-wait
```

Check build status with `vercel inspect <deployment-url>`.

### C. Not Linked + CLI Authenticated → Link, Then Deploy

1. Select team scope (if multiple teams) and inform the user linking will create/connect the Vercel project.
2. Link via repo remote if available (more reliable than folder-name matching):
   ```bash
   vercel link --repo --scope <team-slug>   # if git remote exists
   vercel link --scope <team-slug>          # if no git remote
   ```
3. Deploy via Git Push (Method A) or CLI Deploy (Method B).

### D. Not Linked + CLI Missing or Unauthenticated

- **Interactive environments:** Install (`npm install -g vercel`), run `vercel login`, select team, link, and deploy.
- **Sandboxed / non-interactive environments (no-auth fallback):** Do not ask the user to complete a browser login first. Try either:
  1. **Vercel CLI temporary deploy** (does not work in CI or already-linked directories):
     ```bash
     npx vercel@latest deploy [path] --temporary -y
     ```
     Return: *"Your deployment is ready at [url]. It expires in [time] unless you claim it at [claimUrl]. Don't share the claim link."*
  2. **Bundled claimable deploy script** [scripts/deploy.sh](scripts/deploy.sh) (supports project path or `.tgz`, auto-detects framework from `package.json`, excludes `node_modules`/`.git`/`.env*`, polls until ready, and outputs JSON with `previewUrl` and `claimUrl`):
     ```bash
     bash scripts/deploy.sh [path-or-tarball.tgz]
     ```
     Return: *"Your deployment is ready at [previewUrl]. Claim it at [claimUrl] to manage your deployment."*

### Deployment Troubleshooting

- **Sandboxed network blocks:** Do not escalate `command -v vercel` checks; only rerun the actual deploy command with `sandbox_permissions=require_escalated` after asking/informing the user if needed.
- **claude.ai network egress error:** Instruct the user to allow `*.vercel.com` and `registry.npmjs.org` at `https://claude.ai/settings/capabilities`.

---

## Part 3: Token-Based CLI & Operations

Use when automating deployments or managing projects headlessly via access tokens (`vercel.com/account/tokens`) instead of `vercel login`.

### 1. Locate & Export Credentials

Check in order before asking the user:
1. `printenv VERCEL_TOKEN`
2. `grep '^VERCEL_TOKEN=' .env 2>/dev/null` → `export VERCEL_TOKEN=$(grep '^VERCEL_TOKEN=' .env | cut -d= -f2-)`
3. Any Vercel token variable (often `vca_*`): `grep -i 'vercel' .env 2>/dev/null` → export as `VERCEL_TOKEN`.
4. If none found, ask the user for a token.

Resolve project & team without linking if both `VERCEL_ORG_ID` and `VERCEL_PROJECT_ID` are available (they **must** be set together; setting only one errors):

```bash
export VERCEL_ORG_ID="<org-id>"
export VERCEL_PROJECT_ID="<project-id>"
```

Or extract `<team-slug>` from a Vercel dashboard URL (`https://vercel.com/<team-slug>/<project>`) and pass `--scope <team-slug>`.

### 2. Deploy with Token

- **Quick Deploy (`VERCEL_TOKEN` + `VERCEL_PROJECT_ID` + `VERCEL_ORG_ID`/`--scope`):**
  ```bash
  vercel deploy --scope <team-slug> -y --no-wait
  # Production only when explicitly requested:
  vercel deploy --prod --scope <team-slug> -y --no-wait
  vercel inspect <deployment-url>
  ```
- **Link First (no project ID):** `vercel link --repo --scope <team-slug> -y` (or `--project <name> --scope <team-slug> -y`), then git push (with approval) or `vercel deploy -y --no-wait`.
- **From Remote Repo:** `git clone <repo-url> && cd <repo-name>`, `vercel link --repo --scope <team-slug> -y`, then deploy.

### 3. Env Vars, Logs, Domains & Plans

```bash
# Environment variables (production | preview | development)
echo "value" | vercel env add VAR_NAME --scope <team-slug>
echo "value" | vercel env add VAR_NAME production --scope <team-slug>
vercel env ls --scope <team-slug>
vercel env pull --scope <team-slug>
vercel env rm VAR_NAME --scope <team-slug> -y

# Inspect & logs
vercel ls --format json --scope <team-slug>
vercel inspect <deployment-url> --logs   # build logs (CLI v35+)
vercel logs <deployment-url>             # live runtime logs (add --no-follow for snapshot)

# Domains
vercel domains ls --scope <team-slug>
vercel domains add <domain> --scope <team-slug>            # linked / env-linked
vercel domains add <domain> <project> --scope <team-slug>  # unlinked
```

- **Stripe Projects plan changes:** **Always ask the user before running paid upgrades or downgrades.** Confirm local resource name with `stripe projects status --json` (default `vercel-plan`), then `stripe projects add vercel/pro` / `stripe projects upgrade vercel-plan pro` or `stripe projects downgrade vercel-plan hobby`.
- **Auth / Build troubleshooting:** Verify token with `vercel whoami --scope <team-slug>`, check build failures with `vercel inspect <url> --logs` (missing deps in `package.json`, missing `vercel env add`, or framework override in `vercel.json`).

---

## Part 4: Post-Deploy Cost & Performance Optimization

Run an **observability-first** optimization audit on deployed projects. **Do not inspect source files until `signals.json` exists and a deterministic gate points to a route, file, or setting.** Read [references/doctrine.md](references/doctrine.md) if any rule is unclear and [references/voice.md](references/voice.md) before writing customer-facing output.

### Prerequisites & Framework Support

- Vercel CLI v53+ (`vercel metrics`, `vercel usage`, `vercel contract`, `vercel api`), authenticated (`vercel login`), linked directory (`vercel link` — required by `vercel metrics`), Node.js 20+, and Observability Plus for route-level metrics.
- **Supported:** Next.js (App & Pages Router), SvelteKit, Nuxt. **Limited:** Astro. **Blocked by default:** Hono / Remix / unknown (stop and ask before continuing with `--continue-unsupported-framework`).

### Optimization Pipeline

Create a fresh run directory for every audit (`RUN_DIR="$(mktemp -d -t vercel-optimize-XXXXXX)"`):

1. **Collect, scan, and merge signals** (from linked app dir; keep stdout JSON separate from stderr logs; see [references/data-collection.md](references/data-collection.md) and [lib/queries.mjs](lib/queries.mjs)):
   ```bash
   node scripts/collect-signals.mjs [projectId] > "$RUN_DIR/vercel-signals.json" 2> "$RUN_DIR/collect.stderr"
   node scripts/scan-codebase.mjs <repo-root> > "$RUN_DIR/codebase.json"
   node scripts/merge-signals.mjs "$RUN_DIR/vercel-signals.json" "$RUN_DIR/codebase.json" --out "$RUN_DIR/signals.json"
   ```
   - **Check blockers first:** Inspect `frameworkSupportBlocker`, `observabilityPlusUsable`, and `observabilityPlusBlocker` in `signals.json`.
   - On `PROJECT_SCOPE_UNRESOLVED` / `SCOPE_UNRESOLVED` / `PROJECT_SCOPE_MISMATCH`, stop and ask the user to confirm project name/ID and team slug (never guess from `vercel whoami`).
   - On `payment_required` or `no_oplus_probe`, render [references/observability-plus.md](references/observability-plus.md) verbatim and ask whether to enable Observability Plus or run `--continue-without-observability`. Never silently fall back to code-only mode.
2. **Gate, budget, and reconcile candidates** (see [references/candidates.md](references/candidates.md)):
   ```bash
   node scripts/gate-investigations.mjs "$RUN_DIR/signals.json" > "$RUN_DIR/gate.json"
   node scripts/budget-summary.mjs "$RUN_DIR/gate.json" --format json > "$RUN_DIR/budget-summary.json"
   ```
   - If `shouldAsk` is true, print `exactChatMessage.body` verbatim and ask `questionText`; rerun gate with `--max-candidates <choice>` (default 6, or `12` / `all`) if changed.
   - Deep-dive and deterministically reconcile disproven candidates (`metric_mismatch`, `error_storm`, `deployment_regression`, `scanner_only_no_metric`):
   ```bash
   node scripts/deep-dive.mjs "$RUN_DIR/signals.json" "$RUN_DIR/gate.json" --cwd <project-dir> > "$RUN_DIR/investigation-evidence.json"
   node scripts/reconcile-candidates.mjs "$RUN_DIR/investigation-evidence.json" --gate "$RUN_DIR/gate.json" --out "$RUN_DIR/reconciled-investigation.json"
   ```
3. **Prepare briefs, investigate, and verify:**
   ```bash
   node scripts/prepare-investigation-brief.mjs "$RUN_DIR/signals.json" "$RUN_DIR/reconciled-investigation.json" --list > "$RUN_DIR/briefs-manifest.json"
   mkdir -p "$RUN_DIR/briefs" "$RUN_DIR/sub-agent-outputs"
   node scripts/prepare-investigation-brief.mjs "$RUN_DIR/signals.json" "$RUN_DIR/reconciled-investigation.json" \
     --group <brief.group> --index <brief.index> --out "$RUN_DIR/briefs/<brief.group>-<brief.index>.md"
   ```
   - Investigate 1–2 briefs inline, or fan out 3+ briefs to sub-agents (using `brief.label` as the visible name). Read **only** files named in the brief plus route-local imports; emit JSON matching [references/recommendations.md](references/recommendations.md); cite only URLs in the provided subset from [references/docs-library.json](references/docs-library.json).
   - Collect and verify:
   ```bash
   node scripts/collect-sub-agent-outputs.mjs --manifest "$RUN_DIR/briefs-manifest.json" --out "$RUN_DIR/recommendations.json" "$RUN_DIR/sub-agent-outputs/"
   node scripts/verify-and-regen.mjs "$RUN_DIR/recommendations.json" --signals "$RUN_DIR/signals.json" --repo-root <project-dir> --out "$RUN_DIR/verify.json"
   ```
   - Rerun any `regenPlan` entries with `topFailures` and verify against [references/verification.md](references/verification.md).
4. **Render report and final message** (see [references/scoring.md](references/scoring.md)):
   ```bash
   node scripts/render-report.mjs "$RUN_DIR/verify.json" "$RUN_DIR/gate.json" "$RUN_DIR/signals.json" \
     --project <name> --out "$RUN_DIR/report.md" --message-out "$RUN_DIR/final-message.json"
   ```
   - Print `final-message.json.body` verbatim and stop — never expose internal metrics (`passRate`, `quality`, `sub-agent`, `abstention`, `gate`, `LLM`) or `$N` savings estimates.

### Optimization Guardrails

- Cite verified files with line numbers, observed metric numbers, cost magnitude phrases (never `$N`), and a specific cache policy when recommending caching.
- Keep auth-sensitive paths, errors, fallback responses, geo/device-varying output, and unversioned dynamic URLs dynamic unless proven safe to cache.
- Do not frame Vercel Workflow orchestration endpoints (`/.well-known/workflow/v1/*`) or intentionally long-lived SSE/streaming routes as duration bugs on wall-clock time alone.
- Drop scanner findings marked `COLD-PATH` or `NO-ROUTE-MAPPING` unless `metadata.trafficIndependent === true` (see [references/scanner-patterns.md](references/scanner-patterns.md)).
- Never recommend "verify X is on" for flags already known in `signals.project` (Fluid compute, memory tier, regions, concurrency, timeout).

### Preserved References & Scripts

- Deploy script & assets: [scripts/deploy.sh](scripts/deploy.sh), [LICENSE.txt](LICENSE.txt)
- Optimization core docs: [references/doctrine.md](references/doctrine.md), [references/voice.md](references/voice.md), [references/data-collection.md](references/data-collection.md), [references/observability-plus.md](references/observability-plus.md), [references/candidates.md](references/candidates.md), [references/recommendations.md](references/recommendations.md), [references/verification.md](references/verification.md), [references/scoring.md](references/scoring.md), [references/scanner-patterns.md](references/scanner-patterns.md), [references/docs-library.json](references/docs-library.json), [references/playbooks/README.md](references/playbooks/README.md), [references/support-topics/README.md](references/support-topics/README.md)
- Optimization scripts & lib: [lib/queries.mjs](lib/queries.mjs), [scripts/collect-signals.mjs](scripts/collect-signals.mjs), [scripts/scan-codebase.mjs](scripts/scan-codebase.mjs), [scripts/merge-signals.mjs](scripts/merge-signals.mjs), [scripts/gate-investigations.mjs](scripts/gate-investigations.mjs), [scripts/budget-summary.mjs](scripts/budget-summary.mjs), [scripts/deep-dive.mjs](scripts/deep-dive.mjs), [scripts/reconcile-candidates.mjs](scripts/reconcile-candidates.mjs), [scripts/prepare-investigation-brief.mjs](scripts/prepare-investigation-brief.mjs), [scripts/collect-sub-agent-outputs.mjs](scripts/collect-sub-agent-outputs.mjs), [scripts/verify-and-regen.mjs](scripts/verify-and-regen.mjs), [scripts/render-report.mjs](scripts/render-report.mjs)
