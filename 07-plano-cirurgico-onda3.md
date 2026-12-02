# 07 — Plano Cirúrgico de Execução com `/swarm` (Onda 3)

**Data:** 2026-12-01  
**Status:** Aprovado pelo usuário  
**Pré-requisitos concluídos (`OBSERVED`):** Onda 1 + mitigação de drift + Onda 2 100% `SUPPORTED` (`clearer-engineering-harness@141b21b` `76/76` + `31/31` E2E + `4/4` API, `benchmark-antigravity@4cc3c04` `16/16`, `antigravity-harness-enhancements@7232f12`, `drift-check.sh` `5/5 PASS`).  
**Princípios:** Zero over-engineering (Ponytail v5), Core intocado na Onda 3, isolamento por repositório, zero mutação em `~/.gemini/config/`, e `git push` somente após validação completa da Onda 3.

---

## 1. Escopo Cirúrgico por Pacote / Worker

### Pacote 1 — `antigravity_world` (Worker: `w-gov-3`, `gemini-4-neon-low`)
- **Caminho:** `/home/nandodev/projects/antigravity_world` (não é repo Git).
- **Alteração 1 (`ST-04` — `PARITY-MATRIX.md`):**
  - Materializar [ADR-003-paridade-app-ide-cli.md](ADRs/ADR-003-paridade-app-ide-cli.md) com tabela **Componente × Superfície (`CLI` / `IDE` / `APP Desktop 2.0`)** cobrindo Core e Enhancements, marcando explicitamente `UNKNOWN` para APP Desktop 2.0 sem evidência observada na UI.
  - Incluir checklist determinístico para validação manual do Antigravity Desktop 2.0 (PATH `~/.gemini/antigravity/bin/`, `hooks.json`, `mcp_config.json`, sidebar/plugins, gatilho de revalidação por modelo/cliente).
- **Alteração 2 (`ST-04` — Check `[6/6]` em `scripts/drift-check.sh`):**
  - Expandir `scripts/drift-check.sh` (100% somente leitura, `set -euo pipefail`, `< 2s`) com `[6/6]` (`surface_parity` no JSON):
    1. Executabilidade do binário CLI `agy` (`command -v agy` ou `$HOME/.local/bin/agy`);
    2. Validade JSON de `$HOME/.gemini/antigravity/mcp_config.json` e `$HOME/.gemini/config/mcp_config.json` (ao menos um presente; todo arquivo existente deve ser JSON válido);
    3. Presença de `/home/nandodev/projects/clearer-engineering-harness/clearer-engineering/scripts/ceh_core/api.py`;
    4. Campo explícito `app_desktop_status="UNKNOWN"` (conforme ADR-003).
- **DoD Determinístico:** `bash -n scripts/drift-check.sh`, `time ./scripts/drift-check.sh` (`6/6 PASS`, `< 2s`), `./scripts/drift-check.sh --json | python3 -m json.tool >/dev/null`, e `wc -c PARITY-MATRIX.md`.

---

### Pacote 2 — `benchmark-antigravity` (Worker: `w-benchmark-3`, modelo padrão)
- **Caminho:** `/home/nandodev/projects/benchmark-antigravity`
- **Branch:** criar `dev-wave3-ci` a partir de `dev` (`dev` permanece intacta; sem commit/push).
- **Alteração 1 (`ST-04` — Subcomando `probe parity`):**
  - Adicionar subcomando `probe parity [--ceh-dir <path>] [--out <dir>] [--ci]` em `scripts/probe/cli.py` (stdlib pura, usando `scripts/common/paths.py`, zero `/home/nandodev` literal):
    - Valida paridade de decisão entre payloads **CLI** e **IDE** (`PreToolUse` com `CommandLine`/`command`, `Cwd`/`cwd`, `workspacePaths`) contra `safety-gate.py`/`ceh_core.api` (em subprocesso isolado + `hooks.json` virtualizado em temp dir, sem tocar em `~/.gemini/config/`).
    - Em modo `--ci` (sem repo irmão ou sem `agy`), valida contrato estrutural CLI/IDE e `setup_virtual_home` isolado sem falso FAIL por ausência de `agy` ou `ceh-dir` externo.
    - Marca `app_desktop` como `UNKNOWN (manual checklist in PARITY-MATRIX.md)`.
    - Se `--out` for fornecido, grava `parity-report.json` e `parity-report.md`.
  - Adicionar testes unitários de `probe parity` em `scripts/probe/tests/test_probe_cli.py`.
- **Alteração 2 (`GV-03` — `.github/workflows/ci.yml`):**
  - Job 1 (`layer1-deterministic`, `push`/`pull_request` em `dev`/`main` + `workflow_dispatch`): `py_compile` dos 6 scripts ativos + `scripts/common/` + `scripts/probe/`, `grep` anti-`/home/nandodev`, `uv run --extra dev pytest scripts/probe/tests/test_probe_cli.py -v`, e `uv run probe parity --ci --out /tmp/probe-parity-ci`.
  - Job 2 (`layer2-probe-dispatch`, `workflow_dispatch`): `uv run probe compare --suite deterministic` sobre fixture sintética + upload de `manifest.json`/`report.md`.
- **Proibições:** não tocar nos 19 scripts históricos/snapshots, Core ou `~/.gemini/config/`.
- **DoD Determinístico:** `uv run probe parity --help`, `uv run probe parity --out /tmp/test-parity-local`, `uv run probe parity --ci --ceh-dir /tmp/nonexistent-ci-dir`, `uv run --extra dev pytest scripts/hooks/tests/test_elo_3_overwrite.py scripts/probe/tests/test_probe_cli.py -v` (`100% PASS`), YAML válido e zero `/home/nandodev` literal nos fontes.

---

### Pacote 3 — `antigravity-harness-enhancements` (Worker: `w-enhancements-3`, modelo padrão)
- **Caminho:** `/home/nandodev/projects/antigravity-harness-enhancements`
- **Branch:** permanecer em `dev-security-opt-01-p01` (preservar `telemetry/runs/*.jsonl`; sem commit/push).
- **Alteração 1 (`GV-03` — `tests/test_hooks_dispatcher_contract.py`):**
  - Suite `unittest` 100% autocontida (sem `~/.gemini/config/` e sem Core instalado) validando: `_resolve_ceh_scripts()`, consumo `ceh_core.api.evaluate_hook_payload`, fallback legado, adapter Elo 3 `context-mode hook --agent gemini` (mockado), ausência de strings legadas em `hooks/hooks_dispatcher.py` e orçamento `rules/guardrails-safety.md <= 1000` B.
- **Alteração 2 (`GV-03` — `.github/workflows/ci.yml`):**
  - Triggers: `push` (`dev`, `main`, `dev-*`), `pull_request` (`dev`, `main`), `workflow_dispatch`.
  - Job `layer1-deterministic`: `py_compile hooks/*.py`, `wc -c rules/guardrails-safety.md <= 1000`, e `uv run --extra dev pytest tests/test_hooks_dispatcher_contract.py -v`.
- **Proibições:** não tocar em `rules/`, `hooks/*.py`, `telemetry/runs/*.jsonl` nem `~/.gemini/config/`.
- **DoD Determinístico:** `py_compile` + `uv run --extra dev pytest tests/test_hooks_dispatcher_contract.py -v` (`exit 0`), YAML válido e `telemetry/runs/` preservado.

---

### Pacote 4 — Verificação Integrada Independente (Worker: `w-verifier-3`, somente leitura, `gemini-4-neon-low`)
Executa após os 3 workers concluírem:
1. `bash -n .../drift-check.sh && .../drift-check.sh` (`6/6 PASS`) + `--json | python3 -m json.tool`
2. `uv run probe parity` e `uv run probe parity --ci --ceh-dir /tmp/nonexistent-ci-dir`
3. `uv run --extra dev pytest` em `benchmark-antigravity` e `antigravity-harness-enhancements`
4. Validação sintática e estrutural dos 2 novos `.github/workflows/ci.yml`
5. `bash .../clearer-engineering/tests/run-fast-tests.sh` (`13/13 PASS`)
6. Auditoria de `git diff --check`, `git status --short` e proibições → tabela final `SUPPORTED` / `UNSUPPORTED`.
