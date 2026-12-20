# 08 — Diagnóstico Comparativo e Plano de Alinhamento do Harness

**Data:** 2026-12-10  
**Status:** Concluído e realinhado em `fernando-casa` em 2026-12-20 (`Core main @ e3ae2cc` com `78/78` core + `doc-audit 84/84`; `Enhancements main @ 89fe7a5` com `34/34` testes + hardening P0 PR #10/#11; `Benchmark main @ d41028d` com `37/37` pytest PR #4-#7; `Hub` com `12/12` testes; `always_on = 5.466 / 22.000 B` / `5.3 KB`).  
**Princípios:** Modo Ponytail (menor diff funcional e seguro, zero *over-engineering*), preservação integral de `telemetry/runs/*.jsonl` e manutenção das decisões descartadas/adiadas (`RADAR-02-F2` e `RADAR-03`) em [reports/radar/decisions.json](reports/radar/decisions.json).

### Escopo de Evidência

- **`OBSERVED` (auditado diretamente):**
  - `antigravity_world` (`main @ 90d7323`, `10/10` testes unitários aprovados em `tests/`).
  - `antigravity-clearer-engineering-harness` (`main @ f2e83bf`, `staging @ 769605e`, `dev @ 3647aa6`, `dev-security-opt-01-p01 @ 81f3243`).
  - `antigravity-harness-enhancements` (`main @ c1faf88`, `dev @ d548aec`, `dev-security-opt-01-p01 @ 8c92c7d`).
  - Telemetria operacional em `telemetry/runs/*.jsonl` (`fernando-casa` até `2026-12-10`; `fernando-trabalho` até `2026-12-07`).
- **`UNKNOWN` / Limites desta sessão remota:**
  - Runtime físico `~/.gemini/config/` nas workstations locais (`fernando-casa` e `fernando-trabalho`).
  - Repositório privado `benchmark-antigravity` (`Resource not accessible by integration` nesta integração).
  - Permissão de escrita restrita apenas a `antigravity_world` até que `antigravity-harness-enhancements` seja anexado aos recursos do projeto.

---

## 1. Comparação: Hub Central (`antigravity_world`) × Harness Atual

### 1.1 Descoberta Principal — *Split-Brain* em `antigravity-harness-enhancements`

A camada 3rd-party (`antigravity-harness-enhancements`) encontra-se dividida entre duas branches divergentes: `dev-security-opt-01-p01` está **31 commits à frente e 27 commits atrás** de `main`.

| Componente / Capacidade | Referência no Hub (`antigravity_world`) | `enhancements:main` (`c1faf88`, 04/12) | `enhancements:dev-security-opt-01-p01` (`8c92c7d`, 10/12) | Diagnóstico |
| :--- | :--- | :--- | :--- | :--- |
| **`HOOK-OPT-04` + Telemetria `stage`** (`hooks_dispatcher.py` com `elo3_1..elo3_3` + `context_mode_advisory_router.py` com `shlex`, `--comments`, `--replace`, pipelines compostos) | Pressuposto ativo ([PARITY-MATRIX.md](PARITY-MATRIX.md), [scripts/radar-check.py](scripts/radar-check.py)) | **Presente** (`hooks_dispatcher.py`: `51.865 B`; `context_mode_advisory_router.py`: `18.653 B`) | **Ausente** (`49.124 B` / `12.745 B`, sem `stage` nem `shlex`) | **Divergente** |
| **Fixes Sync WSL-Windows** (SQLite WAL, deadline, parser JS — `2c72af2`, `9c071df`, `0e16b79`) + `tests/test_sync_antigravity_to_windows.py` + `tests/test_sync_telemetry.py` | — | **Presente** (`sync-antigravity-to-windows.py` atualizado + suítes de teste) | **Ausente** (versão antiga `359` linhas, sem testes de sync) | **Divergente** |
| **Templates e Bootstrap resiliente** (`templates/gemini-orchestrator.agent.md`, `AGENTS.md`, `bootstrap-workstation.sh` com `set -euo pipefail`) | Documentado em [01-mapa-componentes-e-dependencias.md](01-mapa-componentes-e-dependencias.md) | **Presente** | **Ausente** (`bootstrap-workstation.sh` usa `set -e` antigo e referencia template inexistente na branch) | **Divergente** |
| **`RULE-OPT-02` (`RADAR-01`)**: `rules/macos-symlink-resolution.md` migrado para `trigger: glob` | **Implementado** (`-1.310 B`; total `20.600 / 22.000 B`, folga `1.400 B`) | **Ausente** (ainda `always_on` $\to$ `21.910 B`, folga `90 B`) | **Presente** (`c1d9ad5`, 10/12) | **Divergente** |
| **`RADAR-02-F1`**: `uv tool install "graphifyy[mcp]" --force` em `bootstrap-workstation.sh` | **Implementado** ([decisions.json](reports/radar/decisions.json)) | **Ausente** (`uv tool install graphifyy` sem extra `[mcp]`) | **Presente** (`b40f5f7`, 10/12) | **Divergente** |
| **`EXPERIENCE.md` (6 entradas com `RULE-OPT-02`)** | **6 entradas** ([PARITY-MATRIX.md](PARITY-MATRIX.md)) | **5 entradas** (`9.164 B`, sem `RULE-OPT-02`) | **6 entradas** (`10.899 B`) | **Divergente** |
| **Telemetria operacional (`telemetry/runs/*.jsonl`)** | Consumida por [scripts/radar-check.py](scripts/radar-check.py) | Parada em 14/11 | Atualizada até `2026-12-10` | **Divergente** |
| **`SETUP_WORK_MACHINE.md`** | Sem paths literais pessoais + `graphifyy[mcp]` | `graphifyy` sem `[mcp]` e path literal `/home/nandodev/.gemini/antigravity/bin/graphify-mcp` | `graphifyy` sem `[mcp]` e path literal `/home/nandodev/.gemini/antigravity/bin/graphify-mcp` | **Desatualizado** |

#### Evidência nas Workstations via Telemetria (`OBSERVED`)

- **`fernando-casa` (`2026-12-10-fernando-casa.jsonl`):** eventos gravam `"stage": "elo3_1" | "elo3_3"` (runtime recebeu código da `main`/`dev` + ajustes locais de 10/12).
- **`fernando-trabalho` (`2026-12-07-fernando-trabalho.jsonl`):** eventos **não possuem `"stage"`** — executa versão antiga do `hooks_dispatcher.py` (sem `HOOK-OPT-04`, sem `RULE-OPT-02` e sem `graphifyy[mcp]`).
- **Risco atual:** rodar `bootstrap-workstation.sh` a partir de `main` perde `RULE-OPT-02` e `graphifyy[mcp]`; rodar a partir de `dev-security-opt-01-p01` faz downgrade perdendo `HOOK-OPT-04`, fixes de SQLite WAL e `templates/gemini-orchestrator.agent.md`.

### 1.2 Estado do Core (`antigravity-clearer-engineering-harness`)

| Aspecto | Hub (`antigravity_world`) | Core Atual (`main @ f2e83bf`) | Diagnóstico |
| :--- | :--- | :--- | :--- |
| **Versão e Contrato API** | `ceh_core.api v1.0`, `pyproject.toml` (`uv`) | `v2.3.3`, `ceh_core.api v1.0` (`API_VERSION = "1.0"`), fallback *fail-closed* por host (PR #33) | **Alinhado** |
| **Orçamento `always_on` Core** | `19.612 B` | `19.612 B` (7 arquivos `.md` em `clearer-engineering/rules/`) | **Alinhado** |
| **Testes e CI** | Citado como `76/76` em `dev` | **`81/81` PASS**, CI verde em `main`, `staging` e `dev` | **Core mais novo que o README do hub** |
| **Itens Radar adiados** | `RADAR-02-F2` (Agent Plugins 1.1.0) e `RADAR-03` (OTel) adiados/descartados | Intocado (conforme decisão Ponytail) | **Alinhado** |
| **Branch legada** | — | `dev-security-opt-01-p01` (`81f3243`, `v2.3.0`, 24 commits atrás de `main`) | **Resíduo antigo** |

### 1.3 Pequenos Drifts Internos no Próprio Hub (`antigravity_world`)

1. [README_PT.md](README_PT.md) e [README.md](README.md): listam Core em `dev` (`76/76`) em vez de `main` (`81/81`) e apontam Enhancements para a branch divergida `dev-security-opt-01-p01`.
2. [04-backlog-evolucao.md](04-backlog-evolucao.md): registra `APP Desktop 2.0` como `UNKNOWN` em `ST-04`, contradizendo [PARITY-MATRIX.md](PARITY-MATRIX.md) (`9/10 OBSERVED` em `hub-2.39.0`).
3. [studio/projects/evolucao-harness.json](studio/projects/evolucao-harness.json): exibe `always_on = 21.9 KB / 22.0 KB` e `76/76` em vez de `20.6 KB / 22.0 KB` e `81/81`.
4. [scripts/radar-check.py](scripts/radar-check.py): ainda emite achado `ALTA` dizendo que `PARITY-MATRIX hoje marca APP Desktop 2.0 como UNKNOWN` sem consultar [PARITY-MATRIX.md](PARITY-MATRIX.md).
5. [reports/radar/decisions.json](reports/radar/decisions.json): cita hashes pré-rebase (`ae17357`, `749e23f`, `d79532d`) em vez dos SHAs efetivos no GitHub (`c1d9ad5`, `b40f5f7`, `1cbc4b7`).

---

## 2. Plano de Implementação em 4 Fases (Ponytail Mode)

### Fase 1 — Unificar `antigravity-harness-enhancements` *(Prioridade Alta)*

- **Base:** abrir branch de trabalho a partir de `main` (`c1faf88`), que concentra `HOOK-OPT-04`, fixes SQLite WAL, `templates/gemini-orchestrator.agent.md`, `AGENTS.md`, `set -euo pipefail` e as 3 suítes de testes.
- **Portar cirurgicamente os ganhos validados de 10/12 (`dev-security-opt-01-p01`):**
  1. `rules/macos-symlink-resolution.md` $\to$ migrar para `trigger: glob` (`RULE-OPT-02`, reduzindo `always_on` total para `20.600 / 22.000 B`).
  2. `bootstrap-workstation.sh` $\to$ atualizar instalação do Graphify para `uv tool install "graphifyy[mcp]" --force` (`RADAR-02-F1`), preservando `set -euo pipefail` e o bloco de Health Check da `main`.
  3. `EXPERIENCE.md` $\to$ incorporar a 6ª entrada (`RULE-OPT-02`).
  4. `SETUP_WORK_MACHINE.md` $\to$ atualizar instrução para `uv tool install "graphifyy[mcp]"` e substituir `/home/nandodev/.gemini/antigravity/bin/graphify-mcp` por `$HOME/.gemini/antigravity/bin/graphify-mcp`.
  5. `tests/test_hooks_dispatcher_contract.py` $\to$ adicionar asserções verificando `trigger: glob` em `rules/macos-symlink-resolution.md` e `graphifyy[mcp]` em `bootstrap-workstation.sh`.
- **Sincronização de branches (`dev`, `main` e branch de telemetria):**
  - Promover via PR `feature -> dev -> main`.
  - Alinhar `dev-security-opt-01-p01` (ou migrar para branch dedicada de telemetria conforme decisão do usuário) preservando integralmente `telemetry/runs/*.jsonl`.
- **Verificação:** `python3 -m py_compile hooks/*.py scripts/sync-antigravity-to-windows.py`, `uv run --extra dev pytest tests/ -v` e GitHub Actions CI verde.

### Fase 2 — Sincronizar Metadados e Radar no Hub (`antigravity_world`)

- Atualizar [README_PT.md](README_PT.md) e [README.md](README.md) (Core `main` / `81/81`, Enhancements na branch canônica unificada).
- Atualizar [04-backlog-evolucao.md](04-backlog-evolucao.md) (`ST-04` validado `9/10 OBSERVED` em `hub-2.39.0`) e [studio/projects/evolucao-harness.json](studio/projects/evolucao-harness.json) (`20.6 KB / 22.0 KB`, `81/81`).
- Ajustar [scripts/radar-check.py](scripts/radar-check.py) para inspecionar [PARITY-MATRIX.md](PARITY-MATRIX.md) antes de marcar `APP Desktop 2.0` como `UNKNOWN`, com cobertura em [tests/test_radar_check.py](tests/test_radar_check.py).
- Corrigir os hashes de evidência em [reports/radar/decisions.json](reports/radar/decisions.json) (`ae17357` $\to$ `c1d9ad5`, `749e23f` $\to$ `b40f5f7`, `d79532d` $\to$ `1cbc4b7`).
- **Verificação:** `python3 -m unittest discover -s tests -v` (`100% PASS`) e `bash -n scripts/drift-check.sh`.

### Fase 3 — Higiene no Core (`antigravity-clearer-engineering-harness`) *(Opcional)*

- **Zero alteração de código** (`v2.3.3` + `ceh_core.api v1.0` já em `main`, `81/81` verde).
- Opcional: remover a branch antiga `dev-security-opt-01-p01` (`81f3243`, `v2.3.0`) para eliminar ruído histórico.

### Fase 4 — Aplicar no Runtime Local das Workstations (`fernando-casa` e `fernando-trabalho`)

Após concluir as Fases 1 e 2, executar localmente nas duas máquinas:

```bash
# 1. Core (H0) — detecta antigravity-clearer-engineering-harness (trabalho) ou clearer-engineering-harness (casa)
CORE_DIR="$HOME/projects/antigravity-clearer-engineering-harness"
[ -d "$CORE_DIR" ] || CORE_DIR="$HOME/projects/clearer-engineering-harness"
git -C "$CORE_DIR" checkout main && git -C "$CORE_DIR" pull origin main
bash "$CORE_DIR/install.sh"

# 2. Enhancements (3rd-party unificado)
git -C ~/projects/antigravity-harness-enhancements checkout main && git -C ~/projects/antigravity-harness-enhancements pull
bash ~/projects/antigravity-harness-enhancements/bootstrap-workstation.sh

# 3. Auditoria final de conformidade
git -C ~/projects/antigravity_world pull
~/projects/antigravity_world/scripts/drift-check.sh
```

**Critério de aceite esperado:** `drift-check.sh` com `6/6 PASS`, `always_on = 20.600 / 22.000 B`, `hooks_dispatcher.py` com `stage`/`HOOK-OPT-04`, e `graphify-mcp` ativo.

### Comandos para sincronizar em qualquer estação (`fernando-casa` / `fernando-trabalho`)

```bash
# 1. Atualizar hub central e Core (6e6dab2+)
git -C ~/projects/antigravity_world pull --ff-only origin main
CORE_DIR="$HOME/projects/antigravity-clearer-engineering-harness"
[ -d "$CORE_DIR" ] || CORE_DIR="$HOME/projects/clearer-engineering-harness"
git -C "$CORE_DIR" checkout main && git -C "$CORE_DIR" pull --ff-only origin main
bash "$CORE_DIR/install.sh"

# 2. Atualizar Enhancements unificado (f1a1368+) e provisionar runtime local
git -C ~/projects/antigravity-harness-enhancements fetch --all
git -C ~/projects/antigravity-harness-enhancements checkout main && git -C ~/projects/antigravity-harness-enhancements pull --ff-only origin main
bash ~/projects/antigravity-harness-enhancements/bootstrap-workstation.sh

# 3. Atualizar Benchmark (opcional, se clonado na estação: 12adac8 / 9adcb92+)
[ -d ~/projects/benchmark-antigravity/.git ] && git -C ~/projects/benchmark-antigravity pull --ff-only

# 4. Validar conformidade 6/6 PASS
~/projects/antigravity_world/scripts/drift-check.sh
```

---

## 3. Handoff para Sessão Local (Pós-Reinício)

### Estado Atual Certificado em `fernando-casa` (2026-12-18)

- **`antigravity_world`:** `main` (`drift-check.sh` `6/6 PASS`, `12/12` testes unitários OK, suporte automático a `antigravity-clearer-engineering-harness` e `benchmark-antigravity` opcional).
- **`clearer-engineering-harness`:** `main @ 6e6dab2` (`v2.3.3-37-g6e6dab2`, `ceh_core.api v1.0`, `319 passed / 171 subtests`, `gemini-decision-2` ativo em `LIVE_API`, instalado em `~/.gemini/config/plugins/clearer-engineering`).
- **`antigravity-harness-enhancements`:** `main @ f1a1368` (hardening P0 PR #6/#7 + `W4-02` `OPT-005` arquivado em `EXPERIENCE.md`, `Unified Guardrails Dispatcher v0.9.4-ponytail`, `34 passed / 120 subtests`, `HOOK-OPT-04`, fixes SQLite WAL, `RULE-OPT-02` `trigger: glob`, `graphifyy[mcp] 0.9.130`, instalado em `~/.gemini/config/`), com `dev-security-opt-01-p01` dedicada à telemetria contínua.
- **`benchmark-antigravity`:** `dev @ 12adac8` / `main @ 9adcb92` (`W4-01`: `probe eval-decision` A/B + multimodal PNG, `30/30` `pytest`).
- **Orçamento `always_on`:** `5.466 / 22.000 B` (`4.478 B` Core + `988 B` Enhancements, folga de `16.534 B`).
- **Gatilho ADR-003 (`OBSERVED`):** `App 2.42.0` (`hub-2.42.0`) e CLI `agy 1.6.0` validados em 2026-12-18 (`PARITY-MATRIX.md`).

### Estado da Onda 4

1. **`W4-01` (Eval A/B `gemini-decision-1` vs `gemini-decision-2` + Multimodal):** **Concluído** (`main @ 9adcb92`, `12/12` `100%`, multimodal `373.66 ms` / `0.9951`, `30/30` `pytest`).
2. **`W4-02` (`OPT-005` em `EXPERIENCE.md`):** **Concluído** (`main @ f1a1368`, arquivado como `ARQUIVADO (SEM REGISTRO)`, `34/34` `pytest`).
3. **`W4-03` (Validação `App v2.42.0` pós-rollout):** **Concluído** (`hub-2.42.0` / `agy 1.6.0`, sem bloqueio de *"Needs review"*, plugin parceiro Graphify descartado por YAGNI frente ao `graphify-mcp 0.9.130`).
4. **`W4-04` (`RADAR-02-F2` — Agent Plugins `1.1.0`):** **Adiado por YAGNI** enquanto `bootstrap-workstation.sh` atender às 2 estações.

### O que exige reinício do Antigravity

- **Efeito imediato (sem reiniciar):** hooks Python (`hooks_dispatcher.py`, `ceh_core.api`) rodam por subprocesso a cada tool call e já estão valendo.
- **Exige reinício:** regras `always_on` / `trigger: glob`, servidores MCP (`graphify-mcp`, `context-mode`), subagentes (`gemini-orchestrator`) e o plugin `clearer-engineering v2.3.3` são carregados na inicialização da sessão/cliente. Reinicie o Antigravity Desktop/IDE (e execute `source ~/.bashrc` no terminal) antes de abrir a nova conversa local para carregar o contexto limpo de `5.466 B`.

### Prompt de Handoff (copiar e colar na nova conversa local em `~/projects/antigravity_world`)

```text
Acabei de alinhar todo o ecossistema do harness nesta estação e reiniciei o Antigravity.
Leia o arquivo `08-plano-alinhamento-harness.md` e execute `./scripts/drift-check.sh` para confirmar `6/6 PASS` e validar que o runtime atual (always_on = 5.466 / 22.000 B, hooks HOOK-OPT-04 + P0 v0.9.4, MCP graphify-mcp 0.9.130 e Core main @ 6e6dab2 com gemini-decision-2) está ativo nesta sessão local.
```
