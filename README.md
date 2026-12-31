# <img src="./docs/img/Antigravity-World.svg" width="36" height="36" alt="Antigravity World" align="absmiddle" /> Antigravity World

> **Language / Idioma:** 🇺🇸 **English** | [🇧🇷 Português (BR)](./README_PT.md)

**Central governance, architecture, official research, and continuous evolution hub for the Antigravity Harness ecosystem.**

![Backlog](https://img.shields.io/badge/Backlog-Waves%201--8%20%C2%B7%20Core%20v2.5.0-10B981?style=flat-square)
![Drift Check](https://img.shields.io/badge/Drift%20Check-9%2F9%20PASS-0EA5E9?style=flat-square)
![CI](https://img.shields.io/badge/GitHub%20Actions-3%2F3%20Code%20Repos%20Green-22C55E?style=flat-square)
![Context Budget](https://img.shields.io/badge/always__on-5.787%20B%20%2F%2022%20KB-6366F1?style=flat-square)

---

## 1. Ecosystem Architecture

The ecosystem is organized into **independent layers per repository**, ensuring the core security harness remains completely autonomous while extensions, benchmarks, and governance evolve without brittle coupling.

![Antigravity Ecosystem Architecture](./assets/architecture-ecosystem.jpg)

| Repository | Role | Active Branch | Contract / Responsibility |
| :--- | :--- | :--- | :--- |
| [**`antigravity_world`**](https://github.com/nandinhos/antigravity_world) | **Governance & Radar** | `main` | ADRs, surface parity matrix, official research sources, and `drift-check.sh` |
| [**`antigravity-clearer-engineering-harness`**](https://github.com/nandinhos/antigravity-clearer-engineering-harness) | **Core ($H_0$ / Compose)** | `main` (`v2.5.0`) / `dev` | Autonomous core: Safety Gate, `SessionStart` snapshot, Head-Tail filter, `ceh-bench`, `ceh_core.api v1.0`, rules, and test suites (`87/87`) |
| [**`antigravity-harness-enhancements`**](https://github.com/nandinhos/antigravity-harness-enhancements) | **3rd-Party (*Propose*)** | `main` *(code)* / `dev-security-opt-01-p01` *(telemetry)* | `hooks_dispatcher.py`, token efficiency (RTK, `context-mode` v2), `EXPERIENCE.md` |
| **`benchmark-antigravity`** *(private)* | **Probe (Evals & A/B)** | `main` *(release)* / `dev` | `uv run probe compare`, `probe parity`, and isolated virtualized HOME testing |

---

## 2. *Propose → Probe → Compose → Memory* Pipeline

Every change starts from a measurable hypothesis, is validated against the clean baseline ($H_0$) in isolation, and records its outcome to prevent *over-scaffolding* as foundation models improve.

![Propose Probe Compose Memory Pipeline](./assets/pipeline-propose-probe-compose.jpg)

| Stage | Owner | Input | Output / Acceptance Gate |
| :--- | :--- | :--- | :--- |
| **1. Propose** | `enhancements` | Telemetry bottlenecks or official release notes | Manifest via `proposals/TEMPLATE.md` (hypothesis + context cost) |
| **2. Probe** | `benchmark` | Baseline ($H_0$) vs Candidate ($H_{cand}$) | `manifest.json` + `report.md` (`uv run probe compare` / `probe parity`) |
| **3. Compose** | `Core` / `enhancements` | Proven net gain with zero regression | Promote to Core ($H_0$) or 3rd-party layer keeping `always_on <= 22 KB` |
| **4. Memory** | `enhancements` / `world` | Approved or rejected outcome | Entry in `EXPERIENCE.md` with **model-version review trigger** |

---

## 3. `/swarm` Workflow, Quality Gates & CI

Multi-repository waves enforce **1 Repository = 1 Owner**, followed by independent read-only verification (`w-verifier`), local pre-push certification (`test-runner.sh`), and zero-cost GitHub Actions pipelines.

![Swarm and CI Workflow](./assets/workflow-swarm-ci.jpg)

### Quick Audit Commands

```bash
# Read-only ecosystem audit (repos, hooks, always_on budget, MCP, and CLI/IDE parity)
./scripts/drift-check.sh --json

# Deterministic A/B comparison and surface parity check (inside benchmark-antigravity)
uv run probe compare --baseline ../antigravity-clearer-engineering-harness/clearer-engineering --candidate ../antigravity-clearer-engineering-harness/clearer-engineering
uv run probe parity
```

> For custom directory layouts, set `ANTIGRAVITY_PROJECTS_DIR` if your repositories are not under `$HOME/projects`.

---

## 4. Official Research Radar (`Google-First`)

Because the Antigravity platform and Gemini models evolve rapidly, **all research and normative updates start strictly from official primary sources** — prioritizing Google's official documentation for hooks, plugins, MCP, sandbox contracts, and release notes (ELNs).

![Official Research Radar Google-First](./assets/research-radar-official.jpg)

| Official Primary Source | What to Track | Direct Link |
| :--- | :--- | :--- |
| **Master Docs Index (LLM-ready)** | Full index of platform `.md` documentation pages | [antigravity.google/llms.txt](https://antigravity.google/llms.txt) |
| **Changelog & Release Notes** | Updates per surface (`App`, `CLI`, `IDE`, `SDK`, `Extensions`) | [antigravity.google/docs/changelog.md](https://antigravity.google/docs/changelog.md) |
| **Hooks, Plugins, Skills, Rules & Sandbox** | `PreToolUse`/`PostToolUse` contracts, `always_on`, MCP, and isolation | [RESEARCH-SOURCES_EN.md](./RESEARCH-SOURCES_EN.md) |
| **Antigravity Python SDK** | Programmatic orchestration, agent leasing, and custom tools | [google-antigravity/antigravity-sdk-python](https://github.com/google-antigravity/antigravity-sdk-python) |
| **Google Gemini API & Models** | Native model capabilities, Gemini Decisions API, and tool calling | [ai.google.dev/gemini-api/docs](https://ai.google.dev/gemini-api/docs) |
| **Model Context Protocol (MCP)** | Official server transport and tool schema specifications | [modelcontextprotocol.io](https://modelcontextprotocol.io/) |

See the complete continuous monitoring protocol in **[RESEARCH-SOURCES_EN.md](./RESEARCH-SOURCES_EN.md)** *(or [Portuguese version](./RESEARCH-SOURCES.md))*.

---

## 5. Documentation Map

| Category | Document | Summary |
| :--- | :--- | :--- |
| **Official Research** | [RESEARCH-SOURCES_EN.md](./RESEARCH-SOURCES_EN.md) · [Português](./RESEARCH-SOURCES.md) | Primary Google Antigravity, Gemini API, MCP sources, and monitoring loop |
| **Surface Parity** | [PARITY-MATRIX.md](./PARITY-MATRIX.md) | `CLI` / `IDE` / `APP Desktop 2.0` matrix + manual Desktop 2.0 checklist *(PT-BR)* |
| **Operational Guide** | [docs/OPERATIONAL-GUIDE.md](./docs/OPERATIONAL-GUIDE.md) | BYOK policy, OAuth compliance, model matrix, `.agents/skills.json`, and context habits (`agy 1.6.4`) *(PT-BR)* |
| **Architecture & Diagnostics** | [01-map](./01-mapa-componentes-e-dependencias.md) · [02-risks](./02-diagnostico-riscos-e-evals.md) · [03-architecture](./03-arquitetura-alvo-e-pipeline.md) | *Harness²* component map, drift diagnostics, and target architecture *(PT-BR)* |
| **Backlog & Waves** | [04-backlog](./04-backlog-evolucao.md) · [05-wave1](./05-plano-cirurgico-swarm.md) · [06-wave2](./06-plano-cirurgico-onda2.md) · [07-wave3](./07-plano-cirurgico-onda3.md) · [08-alignment](./08-plano-alinhamento-harness.md) · [09-wave4](./09-plano-cirurgico-onda4.md) · [10-wave5](./10-plano-cirurgico-onda5.md) · [11-clearer-grill](./11-plano-integracao-clearer-grill.md) · [12-shadow-dual](./12-contrato-ciclos-shadow-dual.md) · [13-shadow-dual-v2](./13-protocolo-shadow-dual-v2-long-horizon.md) | Roadmap (Waves 1–8, Core `v2.5.0`, `W7-05` `HOLD_SHADOW_DUAL`) and surgical wave plans *(PT-BR)* |
| **Decisions (ADRs)** | [ADR-001](./ADRs/ADR-001-fronteira-evals-vs-benchmark.md) · [ADR-002](./ADRs/ADR-002-contrato-hooks-e-safety-gate.md) · [ADR-003](./ADRs/ADR-003-paridade-app-ide-cli.md) · [ADR-004](./ADRs/ADR-004-native-replacement-parity-gate.md) | Evals vs benchmark boundary, Core ↔ 3rd-party contract, surface parity, and native replacement gate *(PT-BR)* |
| **Handoffs & Releases** | [reports/handoffs/](./reports/handoffs/) · [Wave 8 / `v2.5.0`](./reports/handoffs/2026-12-30-handoff-onda8-release-v2.5.0.md) · [Longitudinal](./reports/probe/longitudinal/report.md) | Multi-LLM handoffs and consolidated `SHADOW_DUAL` reports *(PT-BR)* |
| **Automation** | [scripts/drift-check.sh](./scripts/drift-check.sh) | Read-only `9/9` ecosystem health and parity check (human & `--json` output) |
| **Interactive Studio** | [studio/index.html](./studio/index.html) · [presets](./studio/projects/) | Animated CEH Platform / Software Factory diagram with swappable JSON project presets |
| **CEH Live Dashboard** | [dashboard/server.py](./dashboard/server.py) · [UI](./dashboard/index.html) | Real-time feature tracking dashboard for CEH (`python3 dashboard/server.py`) |
| **Radar Check (Read-Only)** | [scripts/radar-check.py](./scripts/radar-check.py) · [reports](./reports/radar/index.html) | On-demand read-only Google-First audit generating dated HTML reports in `reports/radar/` |

---

## 6. Enabling the Gemini Decision 2 Pre-Gate (Opt-In)

The `gemini-decision-2` pre-gate in [scripts/radar-check.py](./scripts/radar-check.py) is opt-in (`--with-decision2`). When `GEMINI_API_KEY` is not set, it falls back safely with `status: "SKIPPED"`.

**1. Set the key for the current terminal session only (recommended — not written to history or disk):**

```bash
read -rs -p "Paste your GEMINI_API_KEY: " GEMINI_API_KEY && export GEMINI_API_KEY && echo -e "\nOK (variable set for this session)"
```

**2. Optional persistent local file outside Git (`chmod 600`):**

```bash
(umask 077 && mkdir -p ~/.config/antigravity && touch ~/.config/antigravity/gemini.env && chmod 600 ~/.config/antigravity/gemini.env && read -rs -p "Paste your GEMINI_API_KEY: " _k && printf 'export GEMINI_API_KEY=%q\n' "$_k" > ~/.config/antigravity/gemini.env && unset _k && echo -e "\nSaved to ~/.config/antigravity/gemini.env (0600)")
```

To load in a new session: `source ~/.config/antigravity/gemini.env`.

**3. Run and inspect only the pre-gate output:**

```bash
python3 scripts/radar-check.py --with-decision2 --no-html --json | python3 -c "import sys,json; print(json.dumps(json.load(sys.stdin)['decision2_pregate'], indent=2, ensure_ascii=False))"
```

- **Valid outputs:** `noul` and `confidence` strictly within `[0.0, 1.0]` (out-of-range values fail safely with `ERROR` and `items: []`).
- **Priority bands (3):** `RELEVANT` (`noul >= 0.70`), `UNCERTAIN` (`confidence < 0.75`), and `LOW_PRIORITY` (otherwise).
- **Security:** never paste API keys into chats, commits, or versioned files.

---

## 7. Standard Local Shell Aliases (Optional)

To standardize terminal shortcuts for CEH and the `gemini-decision-2` pre-gate, add the block below to `~/.bashrc` (outside the CEH-managed aliases block):

```bash
cat <<'EOF' >> ~/.bashrc

# BEGIN ANTIGRAVITY LOCAL ALIASES
alias ceh-decide='python3 ~/.gemini/config/plugins/clearer-engineering/scripts/ceh_decisions.py'
alias ceh-branches='bash ~/.gemini/config/plugins/clearer-engineering/scripts/setup-branches.sh'
alias gemini-env='source ~/.config/antigravity/gemini.env'
alias radar-d2='source ~/.config/antigravity/gemini.env && python3 ~/projects/antigravity_world/scripts/radar-check.py --with-decision2'
# END ANTIGRAVITY LOCAL ALIASES
EOF
bash -n ~/.bashrc && source ~/.bashrc
```

| Alias | Purpose |
| :--- | :--- |
| `ceh-decide` | Runs the System One decision engine (`ceh_decisions.py`). |
| `ceh-branches` | Runs the CEH branch setup script (`setup-branches.sh`). |
| `gemini-env` | Loads `GEMINI_API_KEY` from `~/.config/antigravity/gemini.env` into the current session. |
| `radar-d2` | Loads `gemini.env` and runs `radar-check.py --with-decision2` (accepts extra flags, e.g., `radar-d2 --no-html`). |

> **Note (`v2.5.0`):** the `ceh-bench` alias (offline read-only analysis and comparison of `transcript*.jsonl`) is already shipped by `config/aliases.sh` in Core `clearer-engineering-harness` (reload with `source ~/.bashrc` or `source ~/.zshrc`).
