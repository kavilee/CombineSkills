---
name: architecture-diagram
description: Generate high-clarity visual architecture diagrams, system blueprints, data-flow/sequence diagrams, and printable codebase Architecture Learning Cards from real codebases or design documents. Use when asked to visualize a repository's architecture, explain a system visually, or create a printable architecture study card.
metadata:
  source: Original skill inspired by ArcadeAI/blueprint-mcp prompt & workflow patterns
---

# Architecture Diagram & Learning Card Generator

Produce accurate, information-dense architecture visuals and printable study cards grounded directly in the target codebase or design spec—without requiring an external diagram MCP server.

---

## Step 1: Ground in Real Code or Docs First

Never invent components, services, or flows. Before drafting any diagram:
1. Inspect the repository structure (root manifests, `src/`, `packages/`, entrypoints, config files).
2. Identify the actual **layers, modules, class/function names, protocols, external dependencies, and data stores**.
3. Trace real control flow and data flow (e.g., request lifecycle, auth handshake, ETL pipeline, or state graph).
4. Summarize the verified facts as a structured outline before writing the visual prompt.

---

## Step 2: Choose Diagram Archetype & Layout

Select the archetype that best matches the user's goal:

| Archetype | When to Use | Structural Layout |
|---|---|---|
| **Layered System Blueprint** | Explaining platform/enterprise architecture | 3–5 horizontal or vertical layers (e.g., Users → Client → AI/Service Layer → Runtime/Core → Infra) with nested module boxes |
| **Architecture Learning Card** | Onboarding or printable codebase study sheet | 4–6 distinct grid panels covering Core Abstractions, Lifecycle/Execution, Storage/State, Repo Layout, and Capabilities |
| **Sequence / Auth / Request Flow** | Documenting OAuth, webhooks, or multi-service calls | Left-to-right actors/services with numbered directional callouts (`1. Request`, `2. Verify`, `3. Callback`) |
| **Data / ETL Pipeline** | Showing ingestion, transforms, and sinks | Left-to-right stage columns with explicit formats/schemas on connecting arrows |

---

## Step 3: Draft a High-Density Structured Prompt

Whether rendering via an image generation tool (`image-generator` subagent, `gemini-api` / Nano Banana) or converting to Mermaid/SVG, specify **every box, label, and arrow explicitly** so the generator does not hallucinate filler text:

- **Visual Style:** Technical whiteboard / engineering blueprint aesthetic, clean crisp lines, generous padding, muted low-saturation palette (slate gray, soft blue, muted purple, warm orange/amber accents on light/off-white background).
- **Typography & Legibility:** Monospace fonts for code identifiers, package names, and class names; high text-to-background contrast; crystal-clear, perfectly spelled labels.
- **Format & Resolution:** `16:9` landscape aspect ratio (`2K` default, `4K` for printable multi-panel learning cards).

### Template A: Layered System Blueprint

```text
Create a clean 16:9 technical architecture diagram in a muted whiteboard style (slate gray, soft blue, muted purple, warm orange accents, clean sans-serif headings, monospace font for technical terms).

Title: "<System Name> — System Architecture"

Organize into <N> distinct layers from top to bottom:
- LAYER 1 (<Layer Name>): <Exact component boxes>
- LAYER 2 (<Layer Name>): <Exact component boxes>
- LAYER 3 (<Core Box Name>, large container):
  - Left subsection (<Name>): <Exact modules/services>
  - Right subsection (<Name>): <Exact adapters/integrations>
- LAYER 4 (<Infrastructure / Persistence>): <Exact databases, queues, external APIs>

Data flow arrows (clearly labeled):
- <Source> -> <Target> ("<label: e.g., Authenticated RPC>")
- <Source> -> <Target> ("<label: e.g., Async Job / Events>")

All text must be crystal clear, accurately spelled, and legible with high contrast. 2K resolution.
```

### Template B: Codebase Architecture Learning Card (Printable)

```text
Create a 16:9 information-dense, printable Architecture Learning Card for "<Project Name>" in a technical whiteboard style with muted colors (blue, gray, purple, green, orange), clean section headers, and monospace fonts for code symbols.

Organize into 6 clearly framed sections:
1. Core Components: <Verified classes/modules and their 1-line roles>
2. Primary Workflow: <Step-by-step lifecycle, e.g., Define -> Build -> Compile -> Execute>
3. Execution Model: <Concurrency, scheduling, or request-handling diagram>
4. State & Persistence: <Stores, checkpoints, caching, or schema boundaries>
5. Repository Structure: <Key directories and package layout>
6. Key Capabilities: <4–6 bulleted engineering highlights>

Ensure crisp alignment, zero overlapping labels, high contrast, and 4K print-ready legibility.
```

---

## Step 4: Render & Visually Verify

1. **Choose the right renderer:**
   - **High-density visual blueprint / printable learning card:** Generate an image using the available image-generation tool (e.g., `image-generator` subagent or `gemini-api` CLI / Nano Banana) and save it cleanly in the workspace (or requested output path).
   - **Editable inline documentation diagram:** When the user asks for Markdown/GitHub-native diagrams, emit Mermaid (`flowchart`, `sequenceDiagram`, `erDiagram`) from the same verified outline instead.
2. **Mandatory Visual QA (for generated images):**
   - Inspect the output image directly (`read_file` on the PNG/WebP).
   - Check three gates: (a) **no garbled or misspelled module names**, (b) **accurate arrow directions and layer containment**, and (c) **no hallucinated components**.
   - If text or containment is wrong, tighten the box count or simplify labels and regenerate once before delivering.
