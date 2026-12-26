# Official Research & Evolution Sources (`Google-First`)

> **Language / Idioma:** 🇺🇸 **English** | [🇧🇷 Português (BR)](./RESEARCH-SOURCES.md) · [← Back to README](./README.md)

This hub governs a rapidly evolving AI-assisted engineering ecosystem. To prevent normative *drift*, duplicate work (*over-scaffolding*), or assumption-driven rules, **all technical research must start strictly from official primary sources** — prioritizing the Google Antigravity and Google Gemini documentation, where canonical specifications and release notes (ELNs) live.

> **Evidence Rule:** claims about CLI, IDE, Desktop App, Hooks, Skills, MCP, or Model capabilities only become `OBSERVED` after inspecting the official primary source or verifying execution locally.

---

## 1. Official Google Antigravity Sources

Every documentation page on `antigravity.google` provides a raw Markdown mirror (`.md` suffix), ideal for compact and auditable agent retrieval:

| Official Source (URL) | Scope / Contents | When to Consult | Impacted *Harness²* Component |
| :--- | :--- | :--- | :--- |
| [`antigravity.google/llms.txt`](https://antigravity.google/llms.txt) | Full index of all documentation pages | Before searching new topics or verifying live URLs | All (`antigravity_world`) |
| [`antigravity.google/docs/changelog.md`](https://antigravity.google/docs/changelog.md) | Release notes by surface (`Antigravity App`, `Antigravity CLI`, `IDE Extensions`, `Antigravity SDK`, `Antigravity IDE`) | On every client or model update to spot breaking changes or native features | `PARITY-MATRIX.md`, `EXPERIENCE.md`, `drift-check.sh` |
| [`antigravity.google/docs/getting-started.md`](https://antigravity.google/docs/getting-started.md) | Platform overview and surface setup | Onboarding or validating PATH/installation changes | `Core`, `bootstrap` |
| [`antigravity.google/docs/hooks.md`](https://antigravity.google/docs/hooks.md) | Hook lifecycle (`PreToolUse`, `PostToolUse`, `Stop`, JSON schema, exit codes) | When evolving `safety-gate.py`, `hooks_dispatcher.py`, or `ceh-stop-guard.py` | `guardrails`, `hooks` |
| [`antigravity.google/docs/plugins.md`](https://antigravity.google/docs/plugins.md) | `plugin.json` structure, installation, and plugin lifecycle | When packaging Core or testing isolation in `setup_virtual_home` | `plugins`, `ST-03` |
| [`antigravity.google/docs/skills.md`](https://antigravity.google/docs/skills.md) | `SKILL.md` format, discovery, and progressive loading | When creating/migrating skills or checking symlinks in `~/.gemini/config/skills/` | `skills`, `drift-check.sh` |
| [`antigravity.google/docs/rules.md`](https://antigravity.google/docs/rules.md) | `always_on` loading, global/workspace scopes, and precedence | When auditing context budget (`always_on <= 22,000 B`) | `system prompt`, `rules/` |
| [`antigravity.google/docs/mcp.md`](https://antigravity.google/docs/mcp.md) | `mcp_config.json` format, eager/lazy servers, and resources | When auditing `context-mode`, `dev-memory`, `graphify`, or `mcp_config.json` | `mcp`, `drift-check.sh` |
| [`antigravity.google/docs/build-mcp-servers.md`](https://antigravity.google/docs/build-mcp-servers.md) | Building custom MCP servers (`stdio` / `Streamable HTTP`; legacy HTTP+SSE unsupported), OAuth PKCE/CIMD/DCR, lazy loading, and default timeouts (5m/3m) | When building/integrating custom MCP servers or auditing transport/auth | `mcp`, `plugins` |
| [`antigravity.google/docs/permissions.md`](https://antigravity.google/docs/permissions.md) | Agent permissions, approvals, and safety boundaries | When calibrating `ALLOW / ASK / DENY` or `PreToolUse` contracts | `guardrails` |
| [`antigravity.google/docs/sandbox.md`](https://antigravity.google/docs/sandbox.md) | Terminal, network, and filesystem isolation | When verifying containers, subshells, or `CEH WORKSPACE CONFINEMENT` | `guardrails`, `sandbox` |
| [`antigravity.google/docs/workspace-trust.md`](https://antigravity.google/docs/workspace-trust.md) | Restricted Mode, folder/worktree trust, and preservation of global configs (`~/.gemini/config/`) | When validating hooks/MCPs in untrusted repos and symlink normalization | `guardrails`, `hooks`, `mcp` |
| [`antigravity.google/docs/sidecars.md`](https://antigravity.google/docs/sidecars.md) | Auxiliary panes and sidecars (including Swarm UI) | When integrating `swarm_pane`, `plan.json`, or UI panes | `APP Desktop 2.0`, `IDE` |
| [`antigravity.google/docs/browser.md`](https://antigravity.google/docs/browser.md) | Browser automation and UI testing *(canonical path after redirect from `/docs/ide/browser.md`)* | When building visual E2E evals or UI verification flows | `browser`, `benchmark` |
| [`antigravity.google/docs/cli/hub/`](https://antigravity.google/docs/cli/hub/) | Antigravity CLI reference hub (commands, `settings.json`, sandbox, and extensions) | When auditing CLI parity or headless execution flags | `CLI`, `PARITY-MATRIX.md` |
| [`antigravity.google/support`](https://antigravity.google/support) | Official troubleshooting & support *(no `.md` mirror)* | Diagnosing Desktop/IDE/CLI client issues | `APP / IDE / CLI` |
| [`github.com/google-antigravity/antigravity-sdk-python`](https://github.com/google-antigravity/antigravity-sdk-python) | Official Python SDK (orchestration, agent leasing, custom tools) | When evolving `probe` or programmatic Python automations | `scripts`, `benchmark` |

---

## 2. Complementary Official Sources (Models, Protocol & Tooling)

| Technology | Official Source | Purpose in the Ecosystem |
| :--- | :--- | :--- |
| **Google Gemini API & Models** | [`ai.google.dev/gemini-api/docs`](https://ai.google.dev/gemini-api/docs) *(via `gemini-api-docs` MCP)* | Native capabilities (`thinking`, `function-calling`, `structured-outputs`, `context-caching`), Gemini Decisions API (`ceh_decisions.py`), and context limits |
| **Gemini Helium in Antigravity** *(2026-12-18)* | [`antigravity.google/blog/gemini-helium-in-google-antigravity/`](https://antigravity.google/blog/gemini-helium-in-google-antigravity/) *(HTTP `200`)* | Official Helium executor release (`Index v5.1: 55` at *Extra High*, `>40%` fewer output tokens, `-54%` file re-reads vs Hydrogen); anti-*over-scaffolding* review trigger (`EXPERIENCE.md`) |
| **Gemini Decision 2** *(2026-12-15)* | [`blog.google/.../gemini-decision-2/`](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-decision-2/) · [`aistudio.google.com/docs/decisions-api`](https://aistudio.google.com/docs/decisions-api) *(HTTP `200`)* | `Decision Index v2.1: 79` (vs `66` v1), `120–170 ms`, `noul` `0–1`, *spread-aware* `score`, `$0.10/1M` input / `$0` output, up to `1,000` questions/call; candidate pre-gate for `radar-check.py` and `benchmark-antigravity` rubrics |
| **Firecrawl *(Radar layer — NOT Core)*** | [`reports/radar/firecrawl-ingestion-plan.md`](./reports/radar/firecrawl-ingestion-plan.md) · [`2026-12-21-deep-radar-dossier.md`](./reports/radar/2026-12-21-deep-radar-dossier.md) | Batch docs scraping into clean Markdown (cloud or local) and Alexandria lookups (`agentskills-io`, `github-com`) to feed `reports/radar/` and `references/` — **explicit negative trigger:** must not collide with interactive `/browser` workflows |
| **Agent Skills Specification** | [`agentskills.io/specification`](https://agentskills.io/specification#progressive-disclosure) | Upstream *progressive disclosure* standard for `SKILL.md` (`< 500 lines` and `< 5,000 tokens` recommended); reference for calibrating Check `[8/9]` |
| **Canonical Evals & Harness References** | [`τ-bench` (arXiv `2406.12045`)](https://arxiv.org/abs/2406.12045) · [`The Scaffold Effect` (arXiv `2607.22585`)](https://arxiv.org/abs/2607.22585) | Multi-run stability methodology (`pass^k`) and scaffold token/cost impact reference for `benchmark-antigravity` |
| **Google DeepMind — Model Cards & Evals** | [`deepmind.google/models/model-cards/`](https://deepmind.google/models/model-cards/) · [`models/gemini/`](https://deepmind.google/models/gemini/) · [`research/evals/`](https://deepmind.google/research/evals/) | Model-version review triggers (`EXPERIENCE.md`), safety boundaries, and eval methodology reference (`benchmark-antigravity`) |
| **Gemini Platform (formerly Vertex AI)** | [`docs.cloud.google.com/gemini/platform`](https://docs.cloud.google.com/gemini/platform) | Enterprise reference for Model Garden, large-scale evaluation, and model tuning (not hosted in Gemini API docs) |
| **Model Context Protocol (MCP)** | [`modelcontextprotocol.io`](https://modelcontextprotocol.io/) | Official stdio/SSE transport specs, tool schemas, and MCP resources |
| **Python Packaging (`uv`)** | [`docs.astral.sh/uv`](https://docs.astral.sh/uv/) | `pyproject.toml` standard, reproducible lockfiles (`uv.lock`), and isolated runs (`uv run`) |
| **Deterministic CI/CD** | [`docs.github.com/en/actions`](https://docs.github.com/en/actions) | Zero-LLM-cost Layer 1/2 workflows and Ubuntu/macOS test matrices |

> **Official routing note:** `ai.google.dev/gemini-api/docs` redirects to `aistudio.google.com/docs`, and `cloud.google.com/vertex-ai/docs` consolidated into `docs.cloud.google.com/gemini/platform` (the sole official home for tuning; `/tuning` under Gemini API docs returns 404).

---

## 3. Continuous Research & Update Loop (*Anti-Over-Scaffolding*)

1. **Mandatory Research Triggers:**
   - New release entry in [`changelog.md`](https://antigravity.google/docs/changelog.md) (`Antigravity App`, `Antigravity CLI`, `IDE Extensions`, `Antigravity SDK`, `Antigravity IDE`);
   - Gemini model generation upgrade (e.g., native shell conciseness or tool-use improvement making a hook/rule obsolete);
   - Local drift flagged by [scripts/drift-check.sh](./scripts/drift-check.sh) or `uv run probe parity`.
2. **Auditable Decision Flow (`Propose → Probe → Compose`):**
   - **Consult:** read the primary official spec from Section 1/2 (record URL and date).
   - **Propose:** open a candidate in `antigravity-harness-enhancements` via `proposals/TEMPLATE.md` (or an ADR in `ADRs/` if cross-repo).
   - **Probe:** validate with `uv run probe compare` / `probe parity` and deterministic tests before promoting to Core ($H_0$).
   - **Record:** document both promotions and **retirements** in `EXPERIENCE.md`, and update [PARITY-MATRIX.md](./PARITY-MATRIX.md).
