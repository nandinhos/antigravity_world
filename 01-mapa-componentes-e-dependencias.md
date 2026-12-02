# 01 — Mapa de Componentes, Dependências e Superfícies

**Data:** 2026-11-30  
**Base de evidência:** `OBSERVED` em `/home/nandodev/projects/{clearer-engineering-harness,antigravity-harness-enhancements,benchmark-antigravity}` e `~/.gemini/config/`.

---

## 1. Visão Consolidada dos 3 Repositórios

| Repositório | Caminho Local | Branch / Ref | Papel Atual (`OBSERVED`) | Papel Alvo (*Harness²*) |
| :--- | :--- | :--- | :--- | :--- |
| **Core** (`clearer-engineering-harness`) | `/home/nandodev/projects/clearer-engineering-harness` | `dev` (`v2.3.3-5-gca5332e`) | Plugin global CEH: regras, 6 agentes, 11 skills, `safety-gate.py`, `ceh-stop-guard.py`, `package.py`, `evals/run.sh` | **Compose ($H_0$ Core):** núcleo autônomo e desacoplado |
| **Enhancements** (`antigravity-harness-enhancements`) | `/home/nandodev/projects/antigravity-harness-enhancements` | `dev-security-opt-01-p01` (`2720c1a`) | Camada de otimização/3rd-party: `hooks_dispatcher.py` (`v0.9.4-ponytail`), `context_mode_advisory_router.py`, `scoped_execution_guard.py`, `git_inspect.py`, `bootstrap-workstation.sh`, telemetria estratégica (`telemetry/runs/`) | **Propose (3rd-Party Layer & Library):** extensões desacopladas, candidatos e `EXPERIENCE.md` |
| **Benchmark** (`benchmark-antigravity`) | `/home/nandodev/projects/benchmark-antigravity` | `main` (`v0.13.0`) | Laboratório privado: 22+ campanhas (`E2E-08`, `HOOK-OPT-01..03`, `RULE-OPT-01`, `SECURITY-OPT-01`), HOME virtualizado, snapshots de hooks e relatórios | **Probe (Evals & Benchmarks):** validação isolada A/B, *micro behavioral evals* e regressão |

---

## 2. Mapa de Acoplamento Real em Runtime (`OBSERVED`)

```text
~/.gemini/config/
├── hooks.json                          <-- Gerenciado na prática pelo bootstrap-workstation.sh (Enhancements)
│   ├── unified-guardrails-dispatcher   --> ~/.gemini/config/hooks/hooks_dispatcher.py (cópia de Enhancements)
│   │   ├── Elo 1 (CEH Safety Gate)     --> importlib('hook_context', 'ceh_core.engine')
│   │   │       via sys.path hardcoded:
│   │   │       1) ~/projects/antigravity-clearer-engineering-harness/... (INEXISTENTE localmente)
│   │   │       2) ~/.gemini/config/plugins/clearer-engineering/scripts/  (FALLBACK ativo)
│   │   ├── Elo 1.5 (Container Guard)   --> embutido em hooks_dispatcher.py
│   │   ├── Elo 2 (Scoped Guard)        --> scoped_execution_guard.py (irmão em hooks/)
│   │   └── Elo 3 (Advisory/Overwrite)  --> context_mode_advisory_router.py (irmão em hooks/)
│   ├── context-mode-guard (PostTool)   --> ~/.gemini/antigravity/bin/context-mode (wrapper de Enhancements)
│   ├── ralph-stop-guard (Stop)         --> ~/.gemini/config/hooks/ralph_stop_guard.py (terceiro)
│   └── antigravity-windows-sync (Stop) --> ~/.gemini/config/scripts/sync-antigravity-to-windows.py (Enhancements)
├── plugins/clearer-engineering/        <-- Instalado por install.sh + package.py (Core)
│   └── hooks.json                      <-- Declara ceh-safety-gate e ceh-stop-guard (sobreposto/desativado no global)
├── rules/                              <-- guardrails-safety.md, macos-symlink-resolution.md (Enhancements)
├── skills/                             <-- Mix: sync-telemetry (symlink Enhancements), 7 symlinks ~/.claude/skills/*, bc-*, graphify
└── mcp_config.json                     <-- Sincronizado por bootstrap-workstation.sh (Enhancements)
```

---

## 3. Matriz 3 Repos × 8 Componentes (*Harness²*) × 3 Superfícies

| Componente *Harness²* | Core (`clearer-engineering`) | 3rd-Party (`enhancements`) | Probe (`benchmark-antigravity`) | APP | IDE | CLI | Diagnóstico |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`system prompt`** | `rules/AGENTS.md` + 6 policies (`always_on`), `profiles/clearer-harness.agent.md` | `rules/guardrails-safety.md`, `rules/macos-symlink-resolution.md`, `AGENTS.md` | `benchmarks/rules/` (`RULE-OPT-01`: compactação 40 KB → 22,8 KB) | `UNKNOWN` (sem verificação automatizada) | Carrega `rules/` globais + plugin | Carrega via plugin/aliases | **Over-scaffolding + Duplicação** (regras de segurança repetidas entre Core e Enhancements) |
| **`guardrails`** | `scripts/safety-gate.py`, `scripts/ceh_core/`, `scripts/ceh-stop-guard.py`, `hooks.json` | `hooks/hooks_dispatcher.py`, `scoped_execution_guard.py`, `context_mode_advisory_router.py` | `benchmarks/security/`, `benchmarks/hooks/`, `scripts/hooks/tests/test_elo_3_overwrite.py` | `UNKNOWN` | Ativo via `~/.gemini/config/hooks.json` | Ativo via `~/.gemini/config/hooks.json` | **Acoplamento Implícito** (`hooks_dispatcher.py` importa `ceh_core.engine` via `sys.path` hardcoded) |
| **`memory`** | Skill `learned-lesson` | `telemetry/runs/*.jsonl` (telemetria estratégica de melhoria) | `docs/RUN-LOG.md`, `docs/DECISION-LOG.md`, `experiments/{active,completed,rejected}` | `UNKNOWN` | MCP `dev-memory` (externo) | MCP `dev-memory` (externo) | **Fragmentado** (falta `EXPERIENCE.md` canônico unificado para *Harnessing-level recursion*) |
| **`tool guidance`** | `rules/AGENTS.md` (RTK, Graphify, zero-zombie) | `hooks/context_mode_advisory_router.py` (`allow + overwrite` RTK/bound), `.mcp.json` | `benchmarks/context-mode/`, `benchmarks/hooks/` (`HOOK-OPT-03`) | `UNKNOWN` | Ativo via regras + Elo 3 | Ativo via regras + Elo 3 | **OK com Drift potencial** (Elo 3 depende de `rtk` e wrappers em `~/.gemini/antigravity/bin/`) |
| **`subagents`** | 6 agentes (`architect`, `evidence-auditor`, `implementer`, `investigator`, `reviewer`, `test-engineer`) | `templates/gemini-orchestrator.agent.md` | `benchmarks/harness/` | `UNKNOWN` | Carrega 6 agentes do plugin + 2 globais (`bc-harness`, `gemini-orchestrator`) | Carrega via plugin | **OK** (Core bem definido; agentes extras vivem fora do plugin) |
| **`skills`** | 11 skills (`clearer*`, `conselho-seniores`, `learned-lesson`) | `skills/sync-telemetry/` (symlink), `.agents/skills/graphify/` | N/A | `UNKNOWN` | Carrega 11 do plugin + globais + symlinks `~/.claude/skills/*` | Carrega via plugin | **Mix externo** (`~/.gemini/config/skills/` mistura 4 origens distintas) |
| **`scripts`** | 20+ scripts (`ceh-doctor.sh`, `ceh-drift.sh`, `diff-audit.sh`, `ceh_decisions.py`, `package.py`, `adapters/`) | `git_inspect.py`, `sync_telemetry.sh`, `sync-antigravity-to-windows.py`, `bootstrap-workstation.sh` | `scripts/benchmarks/*.py`, `scripts/collectors/`, `scripts/analysis/` | `UNKNOWN` | Invocados por hooks/skills | Invocados por aliases (`ceh*`) | **Falta empacotamento Python** (nenhum dos 3 repos possui `pyproject.toml`) |
| **`plugins`** | `plugin.json` (`v2.3.3`), `tools/package.py` (`antigravity`, `muse`, `claude-code`) | Sem `plugin.json` (instalação imperativa via `bootstrap-workstation.sh`) | `configurations/snapshots/` | `UNKNOWN` | 8 plugins ativos em `~/.gemini/config/plugins/` | `agy plugin validate` | **Assimetria** (Core é plugin formal; Enhancements é script imperativo que sobrescreve configs globais) |

---

## 4. Mapa de Entrypoints por Superfície (APP / IDE / CLI)

| Superfície | Como Carrega Hoje (`OBSERVED` / `UNKNOWN`) | Divergências / Riscos |
| :--- | :--- | :--- |
| **CLI (`agy`)** | `install.sh` injeta aliases em `~/.bashrc`/`~/.zshrc` e instala o plugin em `~/.gemini/config/plugins/clearer-engineering`; `~/.gemini/config/hooks.json` intercepta `PreToolUse`, `PostToolUse` e `Stop`; wrappers em `~/.gemini/antigravity/bin/` resolvem `context-mode` e `graphify`. | Superfície mais testada pelo `benchmark-antigravity` (via `~/.local/bin/agy`). |
| **IDE (Antigravity IDE)** | Carrega regras `always_on` do plugin + `~/.gemini/config/rules/`, skills, subagentes, `mcp_config.json` e `hooks.json`. | Carrega regras e hooks de **ambos** os repos simultaneamente; ordem de execução `install.sh` vs `bootstrap-workstation.sh` altera `hooks.json`. |
| **APP (Antigravity Desktop 2.0)** | **`UNKNOWN`** — `package.py` empacota apenas o alvo genérico `antigravity` sem distinguir APP vs IDE vs CLI; `benchmark-antigravity/benchmarks/comparisons/` prevê comparativo IDE vs Desktop 2.0, mas ainda não há smoke test automatizado de paridade APP. | Alto risco de *drift* silencioso em PATH (`~/.gemini/antigravity/bin/`), hooks e MCP servers. |
