---
name: security-audit
description: "Conduct end-to-end application security audits covering codebase invariant mapping, repository-grounded threat modeling, language/framework security best-practice reviews, sharp-edges API/configuration footgun detection, and git security ownership or bus-factor analysis. Trigger when the user requests a security audit, threat model, security best-practices review, secure-by-default coding guidance, API/config footgun analysis, or sensitive-code ownership/bus-factor mapping. Do not trigger for general code review, style cleanup, or non-security debugging."
---

# Security Audit

A unified four-stage security lifecycle combining context & invariant mapping, repository-grounded threat modeling, language-specific and sharp-edges code review, and git security ownership topology. Enter at the stage matching the request, or run sequentially from Stage 1 to Stage 4 for a comprehensive audit.

| Stage | Goal | Primary Artifacts / Outputs |
|---|---|---|
| **1. Context & Invariant Mapping** | Understand data flows, assumptions, and trust invariants before hunting bugs | Mental/written call-chain & assumption map (`nothing found` gaps, open questions) |
| **2. Threat Modeling** | Enumerate trust boundaries, assets, attacker capabilities, abuse paths, and mitigations | Assumption check-in + `<repo-or-dir-name>-threat-model.md` |
| **3. Code & Sharp-Edges Review** | Write secure-by-default code, spot API/config footguns, or produce a prioritized report | `security_best_practices_report.md` + safe single-finding fixes |
| **4. Ownership & Bus-Factor Topology** | Map people-to-file git history, orphaned sensitive code, and co-change clusters | `ownership-map-out/` CSV/JSON + bounded JSON queries |

> **Specialized deep audits:** For deep domain-specific audits (smart contracts, Solidity/Cairo/Solana, C/C++ memory/firmware, Semgrep/CodeQL rules, or multi-agent function dossiers), use the dedicated Trail of Bits skills in `packs/security-trailofbits/`.

---

## Stage 1: Context & Invariant Mapping

Build understanding, not verdicts. Before naming vulnerabilities, rating severity, or proposing fixes on unfamiliar code, map how the system actually fits together.

### Core Principles

1. **Separate understanding from bug hunting.** When the code counts on an assumption and nothing enforces it, record it plainly and move on — decide exploitability later with the whole picture in hand.
2. **Follow the calls.** Whether a function is safe usually depends on what its callees establish. Never assume a limit, auth check, or validation ran based on a function's name — read every callee and follow **every** path through it (not only the happy path).
3. **Every claim cites a line or becomes an open question.** Cut hedges like "probably", "seems to", or "should be". Cite `path:L45-L60`, or record an explicit open question. An honest list of open questions beats a confident guess that turns out wrong.
4. **Mark unenforced assumptions `nothing found`.** The highest-leverage handoff to threat modeling and code review is an inventory of invariants where the code assumes a property holds and nothing anywhere establishes it.

### Per-Function & Cross-Function Checklist

For security-critical paths (entrypoints, auth/authz, parsers, state transitions, crypto, external calls):

- **Inputs & Trust Levels:** Classify each parameter and implicit input (stored state, caller identity, env, clock) as `untrusted`, `semi-trusted`, or `trusted`.
- **Preconditions & Postconditions:** Document what must hold on entry (and what establishes it) and what state writes, events, or invariants hold on exit.
- **Cross-Function Dependencies:** Track callees (`internal`, `external-source-available`, `external-black-box`), callers and what they assume the function enforces, shared mutable state, and invariant couplings across functions.
- **Disagreements:** Where two components or call paths assume conflicting invariants, quote both rather than quietly reconciling them.

---

## Stage 2: Repository-Grounded Threat Modeling

Deliver an actionable, repo-grounded AppSec threat model anchored to code evidence — never a generic checklist.

### Threat Modeling Workflow

1. **Collect or infer inputs:** Identify repo root / in-scope paths, intended usage, deployment model, internet exposure, auth expectations, and out-of-scope components. Use [references/prompt-template.md](references/prompt-template.md) for the structured repository summary prompt and exact output contract.
2. **Scope and extract the system model:** Identify primary components, data stores, external integrations, runtime mode (server, CLI, library, worker), and entrypoints. Strictly separate **runtime behavior** from **CI/build/dev tooling** and **tests/examples**. Never claim a component or control without repo evidence.
3. **Derive trust boundaries, assets, and entry points:**
   - Map trust boundaries as concrete edges (`source -> destination`) noting data types, protocol/channel, auth/encryption, validation, and rate limiting.
   - Catalog assets driving risk (credentials, PII, integrity-critical state, availability-critical resources, build artifacts, tenant isolation). See [references/security-controls-and-assets.md](references/security-controls-and-assets.md) for asset and control categories.
   - Enumerate entry points (HTTP/RPC endpoints, upload surfaces, parsers/decoders, job triggers, admin tooling, logging/error sinks).
4. **Calibrate attacker capabilities:** Define realistic attacker capabilities from exposure and usage, plus explicit **non-capabilities** to avoid inflated severity.
5. **Enumerate threats as abuse paths:** Prefer multi-step attacker stories tied to impacted assets and boundaries (exfiltration, privilege escalation, integrity compromise, DoS). Keep threats focused, concrete, and high quality (`TM-001`, `TM-002`, ...).
6. **Prioritize risk explicitly:** Assign qualitative likelihood and impact (`low`/`medium`/`high`) with 1–2 sentence justifications, derive overall priority (`critical`/`high`/`medium`/`low`) adjusted for existing controls, and note which assumptions govern the ranking.
   - *High:* pre-auth RCE, auth bypass, cross-tenant access, sensitive data exfiltration, key/token theft, config/model integrity compromise, sandbox escape.
   - *Medium:* targeted DoS of critical components, partial data exposure, measurable rate-limit bypass, log/metrics poisoning affecting detection.
   - *Low:* low-sensitivity info leaks, noisy DoS with easy mitigation, unlikely preconditions.
7. **Validate assumptions before finalizing (required):** Present 3–6 key assumptions and ask **1–3 targeted questions** to resolve missing service context (owner/environment, scale, deployment model, authn/authz, exposure, data sensitivity, multi-tenancy). Wait for user response; if the user declines or cannot answer, proceed with explicit assumptions and mark conditional conclusions.
8. **Recommend concrete mitigations & focus paths:** Separate existing mitigations (with repo evidence) from recommended mitigations tied to specific boundaries/components, plus detection ideas and 2–30 repo-relative focus paths for manual review.
9. **Quality check & output:** Confirm all entrypoints and trust boundaries are covered, runtime vs. CI/dev is separated, and output closely follows [references/prompt-template.md](references/prompt-template.md) (including a compact `flowchart TD`/`LR` Mermaid diagram). Write the final Markdown report to `<repo-or-dir-name>-threat-model.md`.

---

## Stage 3: Code & Sharp-Edges Security Review

Combine language/framework-specific secure coding guidance with misuse-resistant API and configuration auditing.

### 3A. Language & Framework Security Best Practices

1. **Identify ALL languages and frameworks in scope** (both frontend and backend — never audit only one side of a web app). Inspect the repo to confirm if unclear.
2. **Load all matching guides** from `references/`:
   - Go: [references/golang-general-backend-security.md](references/golang-general-backend-security.md)
   - JavaScript / TypeScript Frontend: [references/javascript-general-web-frontend-security.md](references/javascript-general-web-frontend-security.md), [references/javascript-typescript-react-web-frontend-security.md](references/javascript-typescript-react-web-frontend-security.md), [references/javascript-typescript-vue-web-frontend-security.md](references/javascript-typescript-vue-web-frontend-security.md), [references/javascript-jquery-web-frontend-security.md](references/javascript-jquery-web-frontend-security.md)
   - JavaScript / TypeScript Backend: [references/javascript-express-web-server-security.md](references/javascript-express-web-server-security.md), [references/javascript-typescript-nextjs-web-server-security.md](references/javascript-typescript-nextjs-web-server-security.md)
   - Python Backend: [references/python-fastapi-web-server-security.md](references/python-fastapi-web-server-security.md), [references/python-django-web-server-security.md](references/python-django-web-server-security.md), [references/python-flask-web-server-security.md](references/python-flask-web-server-security.md)
   - If the frontend framework is unspecified for a web app, read [references/javascript-general-web-frontend-security.md](references/javascript-general-web-frontend-security.md). If no reference guide matches the stack, apply standard language security principles and explicitly note when generating a report that stack-specific reference guidance was unavailable.
3. **Operate in the requested mode:**
   - **Secure-by-default coding:** Apply the loaded guidance to all new code.
   - **Passive critical detection:** While writing or editing code, flag high-impact/critical vulnerabilities and offer to fix them.
   - **Full security report:** Write a prioritized Markdown report to `security_best_practices_report.md` (or a user-specified path) with an executive summary, severity-ordered sections, numeric finding IDs, a one-sentence impact statement for critical findings, and **exact file paths + line numbers**. Summarize findings and output location directly to the user.
4. **Overrides & Safe Fixes:**
   - Respect documented project overrides when intentional (note them neutrally and suggest documenting the rationale).
   - Fix **one finding at a time** after user review. Check whether existing code relies on insecure behavior so fixes don't introduce regressions; add concise comments explaining why the secure pattern is required; run configured tests and commit cleanly per project conventions.
5. **Cross-Stack Baseline Rules:**
   - **Public resource IDs:** Avoid small auto-incrementing IDs exposed externally; prefer UUIDv4 or random hex identifiers to prevent enumeration and volume inference.
   - **TLS, Secure Cookies, and HSTS:** Local dev often lacks TLS (terminated at a proxy in production). Do not report missing TLS in dev code as a bug; gate `Secure` cookie flags via an env/config toggle so local non-TLS dev isn't broken; avoid blanket HSTS recommendations unless TLS lifecycle is fully controlled.

### 3B. Sharp-Edges API & Configuration Audit

Evaluate whether APIs, libraries, and configuration schemas follow **"the pit of success"** — secure usage must be the path of least resistance. Reject rationalizations like *"it's documented"*, *"advanced users need flexibility"*, *"nobody would do that"*, or *"it's just a config option"*.

Probe security-relevant interfaces across **6 footgun categories**:

1. **Algorithm / Mode Selection Footguns:** Parameters like `algorithm`, `mode`, `cipher`, or `hash_type` that let callers or untrusted input (e.g., JWT `"alg": "none"` or RS256→HS256 key confusion) downgrade or disable cryptography. Fix: hardcode safe defaults or restrict to safe high-level APIs.
2. **Dangerous Defaults (Zero / Empty / Null Semantics):** Numeric lifetimes/timeouts/attempts where `0` or `-1` means infinite or bypasses checks; empty strings `"" == ""` matching stored secrets; `null` keys skipping signature verification; boolean flags defaulting insecurely.
3. **Primitive vs. Semantic APIs:** Raw `bytes`/`string`/`[]byte` parameters for distinct concepts (key, nonce, ciphertext, signature) that can be swapped without type errors, or identical-looking comparisons (`==` vs constant-time `hmac.Equal`).
4. **Configuration Cliffs:** Unvalidated constructor parameters or config schemas where one typo (`verify_ssl: fasle`) or combination (`bypass_auth_for_health_checks: true` with `health_check_path: "/"`) silently disables security.
5. **Silent Failures:** Verification functions returning booleans (easy to ignore) instead of throwing/returning explicit errors, empty `catch` blocks, or fallback defaults masking parse/verification failures.
6. **Stringly-Typed Security:** Permissions, roles, scopes, SQL, commands, or URLs built by string concatenation instead of typed enums/sets or parameterized builders.

**Analysis loop:** Map choice points → probe `0`, `""`, `null`, `-1`, type swaps, defaults, and error paths → stress-test against three adversaries (**The Scoundrel** controlling config, **The Lazy Developer** copy-pasting the first example, **The Confused Developer** swapping parameters) → reproduce misuse to confirm real impact (`Critical`: default/obvious usage insecure; `High`: easy misconfiguration breaks security; `Medium`: unusual misconfig; `Low`: deliberate misuse).

---

## Stage 4: Git Security Ownership & Bus-Factor Topology

Analyze git history to build a people-to-file security ownership map, compute bus factor on sensitive files, surface orphaned sensitive code, detect hidden owners, and cluster files by commit co-change.

### Requirements

- Python 3 and `networkx` (`pip install networkx`; community detection is enabled by default).

### Workflow

1. **Build the ownership map** from the target repository root using [scripts/run_ownership_map.py](scripts/run_ownership_map.py) (wraps [scripts/build_ownership_map.py](scripts/build_ownership_map.py)):
   ```bash
   python scripts/run_ownership_map.py \
     --repo . \
     --out ownership-map-out \
     --since "12 months ago" \
     --emit-commits
   ```
   - Defaults: author identity, author date, merge commits excluded, Dependabot excluded, common glue files (lockfiles, `.github/*`, editor config) excluded from co-change clustering.
   - Useful flags: `--identity committer`, `--date-field committer`, `--include-merges`, `--cochange-max-files`, `--cochange-exclude "**/Kbuild"`, `--no-default-cochange-excludes`, `--no-default-author-excludes`, `--author-exclude-regex`, `--no-communities`, `--graphml`, `--sensitive-config path/to/sensitive.csv` (`# pattern,tag,weight`, e.g., `**/auth/**,auth,1.0`).
   - Outputs in `ownership-map-out/`: `people.csv` (includes commit timezone offsets), `files.csv`, `edges.csv`, `cochange_edges.csv`, `summary.json`, `communities.json`, `cochange.graph.json` (or `ownership.graph.json`), optional `commits.jsonl` and `.graphml`.
2. **Query bounded JSON slices** with [scripts/query_ownership.py](scripts/query_ownership.py) without loading full graphs into context:
   ```bash
   python scripts/query_ownership.py --data-dir ownership-map-out summary --section orphaned_sensitive_code
   python scripts/query_ownership.py --data-dir ownership-map-out summary --section hidden_owners
   python scripts/query_ownership.py --data-dir ownership-map-out summary --section bus_factor_hotspots
   python scripts/query_ownership.py --data-dir ownership-map-out files --tag auth --bus-factor-max 1
   python scripts/query_ownership.py --data-dir ownership-map-out people --sort sensitive_touches --limit 10
   python scripts/query_ownership.py --data-dir ownership-map-out cochange --file path/to/file --min-jaccard 0.05 --limit 20
   python scripts/query_ownership.py --data-dir ownership-map-out community --id 3
   ```
3. **Track maintainer churn over time** with [scripts/community_maintainers.py](scripts/community_maintainers.py):
   ```bash
   python scripts/community_maintainers.py \
     --data-dir ownership-map-out \
     --file crypto/tls/handshake.rs \
     --since 2025-01-01 \
     --bucket quarter \
     --top 5
   ```
   Supports `--touch-mode file`, `--window-days 90`, `--weight recency --half-life-days 180`, `--min-share 0.1`, `--ignore-author-regex '(bot|dependabot)'`.
4. **Graph persistence & CODEOWNERS check:** Load CSVs into Neo4j using [references/neo4j-import.md](references/neo4j-import.md), and compare `summary.json` against `CODEOWNERS` to highlight ownership drift and unreviewed sensitive hotspots.

---

## Preserved References & Scripts

- Threat modeling: [references/prompt-template.md](references/prompt-template.md), [references/security-controls-and-assets.md](references/security-controls-and-assets.md)
- Language/framework guides: [golang-general-backend-security.md](references/golang-general-backend-security.md), [javascript-general-web-frontend-security.md](references/javascript-general-web-frontend-security.md), [javascript-typescript-react-web-frontend-security.md](references/javascript-typescript-react-web-frontend-security.md), [javascript-typescript-vue-web-frontend-security.md](references/javascript-typescript-vue-web-frontend-security.md), [javascript-jquery-web-frontend-security.md](references/javascript-jquery-web-frontend-security.md), [javascript-express-web-server-security.md](references/javascript-express-web-server-security.md), [javascript-typescript-nextjs-web-server-security.md](references/javascript-typescript-nextjs-web-server-security.md), [python-fastapi-web-server-security.md](references/python-fastapi-web-server-security.md), [python-django-web-server-security.md](references/python-django-web-server-security.md), [python-flask-web-server-security.md](references/python-flask-web-server-security.md)
- Ownership scripts & graph import: [scripts/run_ownership_map.py](scripts/run_ownership_map.py), [scripts/build_ownership_map.py](scripts/build_ownership_map.py), [scripts/query_ownership.py](scripts/query_ownership.py), [scripts/community_maintainers.py](scripts/community_maintainers.py), [references/neo4j-import.md](references/neo4j-import.md)
- License: [LICENSE.txt](LICENSE.txt)
