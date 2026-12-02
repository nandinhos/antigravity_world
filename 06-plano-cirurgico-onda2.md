# 06 — Plano Cirúrgico de Execução com `/swarm` (Onda 2)

**Data:** 2026-12-01  
**Status:** Aprovado pelo usuário  
**Pré-requisitos concluídos (`OBSERVED`):** Onda 1 + mitigação de drift 100% `SUPPORTED` (`enhancements@5af2567`, `benchmark@816feb8`, `drift-check.sh` `5/5 PASS`, `test_elo_3_overwrite.py` `11/11 PASS`, Core `run-fast-tests.sh` `13/13 PASS`).  
**Princípios:** Zero over-engineering (Ponytail v5), Zero-Decision Rule (contrato `ceh_core.api` congelado), isolamento físico por repositório, zero `git push` e zero mutação em `~/.gemini/config/`.

---

## 1. Contrato Público Congelado (`ST-02` — `ceh_core.api`)

Para permitir execução paralela segura entre Core (`w-core`) e 3rd-party (`w-enhancements-2`) sem retrabalho, o contrato público do Core fica congelado em `clearer-engineering/scripts/ceh_core/api.py`:

```python
API_VERSION = "1.0"

def evaluate_hook_payload(raw_json: str) -> tuple[dict[str, Any], int]:
    """Avalia payload JSON de PreToolUse via hook_context + ceh_core.engine (fail-closed)."""

def evaluate_command(
    command: str,
    cwd: Path | str | None = None,
    explicit_env: str | None = None,
) -> dict[str, Any]:
    """Avalia comando shell isolado retornando {decision, reason, environment, use_case, command}."""
```

- Reexportado em `clearer-engineering/scripts/ceh_core/__init__.py` (`__all__` incluindo `API_VERSION`, `evaluate_hook_payload`, `evaluate_command`, mantendo `resolve_command_head` e `substitute_positional_args`).
- Retrocompatibilidade obrigatória em `enhancements`: `hooks_dispatcher.py` tenta `ceh_core.api.evaluate_hook_payload` primeiro e cai para `hook_context.handle_hook_lifecycle` + `ceh_core.engine.evaluate` caso rode contra Core antigo (`v2.3.3`).

---

## 2. Escopo Cirúrgico por Pacote / Worker

### Pacote 1 — `clearer-engineering-harness` (Worker: `w-core`, modelo padrão)
- **Caminho:** `/home/nandodev/projects/clearer-engineering-harness`
- **Branch:** criar `dev-wave2-api` a partir de `dev` (`dev` permanece intacta). NÃO fazer commit nem `git push`.
- **Alterações:**
  1. **`.gitignore`:** acrescentar `.venv/` e `*.egg-info/` na seção `# Python`.
  2. **`ST-01` (`pyproject.toml`):** criar `pyproject.toml` mínimo (`uv`, `requires-python = ">=3.10"`, zero dependências de runtime, `[project.optional-dependencies] dev = ["pytest>=8"]`, empacotando `ceh_core`, `adapters` e `hook_context` a partir de `clearer-engineering/scripts`).
  3. **`ST-02` (`clearer-engineering/scripts/ceh_core/api.py` + `__init__.py`):** implementar o contrato congelado acima (reusando `ceh_core.engine` e `hook_context`, sem duplicar regras) e reexportar em `clearer-engineering/scripts/ceh_core/__init__.py`.
  4. **Testes:** criar `clearer-engineering/tests/test_ceh_core_api.py` cobrindo `API_VERSION == "1.0"`, `evaluate_command` (DEV seguro vs PRD destrutivo), `evaluate_hook_payload` (happy path, comando destrutivo `deny`, JSON inválido fail-closed).
- **Proibições:** NÃO alterar `rules/*.md`, `ceh_core/engine.py`, `install.sh`, `safety-gate.py` nem fazer commit/push.
- **DoD Determinístico:**
  - `bash clearer-engineering/tests/run-fast-tests.sh` (`13/13 PASS`, `exit code 0`)
  - `/home/nandodev/.local/bin/uv run --extra dev pytest clearer-engineering/tests/test_ceh_core_api.py -v` (`exit code 0`)
  - `/home/nandodev/.local/bin/uv run python -c "import ceh_core.api as a; assert a.API_VERSION == '1.0'"` (`exit code 0`)
  - `git status --short` e `git branch --show-current` (`dev-wave2-api`).

---

### Pacote 2 — `antigravity-harness-enhancements` (Worker: `w-enhancements-2`, modelo padrão)
- **Caminho:** `/home/nandodev/projects/antigravity-harness-enhancements`
- **Branch:** permanecer em `dev-security-opt-01-p01` (preservar integralmente `telemetry/runs/*.jsonl`). NÃO fazer commit nem `git push`.
- **Alterações:**
  1. **`.gitignore`:** acrescentar `*.egg-info/`.
  2. **`ST-01` (`pyproject.toml`):** criar `pyproject.toml` mínimo (`uv`, `requires-python = ">=3.10"`, zero dependências de runtime, `[project.optional-dependencies] dev = ["pytest>=8"]`, `package = false` em `[tool.uv]`).
  3. **`ST-02` (`hooks/hooks_dispatcher.py`):** atualizar `_ensure_safety_gate()` e o Elo 1 para preferir `ceh_core.api.evaluate_hook_payload(raw_json)` quando disponível, mantendo fallback transparente para `hook_context.handle_hook_lifecycle` + `ceh_core.engine.evaluate` para retrocompatibilidade com versões anteriores do Core.
  4. **`GV-02` (`EXPERIENCE.md` + `proposals/TEMPLATE.md`):**
     - Criar `EXPERIENCE.md` (formato *Harnessing-level recursion*: ID, Hipótese, Componente *Harness²*, Modelo/Versão testado, Evidência/Resultado, Status, Gatilho de revisão) migrando as 5 entradas históricas reais (`OPT-002`, `OPT-003`, `OPT-005`, `HOOK-OPT-03`, `RULE-OPT-01`) extraídas exclusivamente de `CHANGELOG.md` / docs locais (`OBSERVED`).
     - Criar `proposals/TEMPLATE.md` (template objetivo de 1 página para novos candidatos `Propose`).
- **Proibições:** NÃO alterar `rules/guardrails-safety.md`, `scoped_execution_guard.py`, `context_mode_advisory_router.py`, `telemetry/runs/*.jsonl` nem `~/.gemini/config/`; NÃO fazer commit/push.
- **DoD Determinístico:**
  - `python3 -m py_compile hooks/hooks_dispatcher.py` (`exit code 0`)
  - Teste em Python comprovando tanto o caminho novo (`ceh_core.api.evaluate_hook_payload`) quanto o fallback legado (`hook_context` + `ceh_core.engine`) (`exit code 0`)
  - `/home/nandodev/.local/bin/uv run python -c "import sys; sys.path.insert(0, 'hooks'); import hooks_dispatcher as d; print(d.DISPATCHER_VERSION)"` (`exit code 0`)
  - `git status --short` confirmando `telemetry/runs/` intacto.

---

### Pacote 3 — `benchmark-antigravity` (Worker: `w-benchmark-2`, modelo padrão)
- **Caminho:** `/home/nandodev/projects/benchmark-antigravity`
- **Branch:** permanecer em `dev-probe-hygiene`. NÃO fazer commit nem `git push`.
- **Alterações:**
  1. **`.gitignore`:** acrescentar `.venv/` e `*.egg-info/`.
  2. **`ST-01` (`pyproject.toml`):** criar `pyproject.toml` mínimo (`uv`, `requires-python = ">=3.10"`, zero dependências de runtime, `[project.optional-dependencies] dev = ["pytest>=8"]`, `[project.scripts] probe = "scripts.probe.cli:main"`).
  3. **`GV-01` (`scripts/probe/__init__.py` + `scripts/probe/cli.py`):**
     - CLI `probe compare --baseline <path> --candidate <path> [--suite deterministic|e2e] [--runs N] [--max-cost USD] [--out DIR]` (stdlib pura, usando `scripts/common/paths.py`, zero `/home/nandodev` literal).
     - Modo padrão `deterministic` (Camada 1 gratuita, `cost_usd = 0.0`): compara `baseline` vs `candidate` (bytes `rules/*.md`, presença de `scripts/ceh_core/api.py`, matriz determinística via `safety-gate.py --check` / `ceh_core.api` sem tocar em `~/.gemini/config/`), gravando `manifest.json` aderente aos 8 campos obrigatórios de `telemetry/schemas/run-manifest.schema.json` e `report.md` com tabela A/B.
     - Modo `e2e`: valida parâmetros e delega para `scripts/benchmarks/run_e2e_08_smoke_test.py`.
  4. **Testes:** criar `scripts/probe/tests/test_probe_cli.py` validando `--help`, execução `compare --suite deterministic` em diretório temporário, conformidade com `run-manifest.schema.json`, geração de `report.md` e validação de argumentos inválidos (`--max-cost -1` ou path inexistente).
- **Proibições:** NÃO tocar nos 19 scripts históricos nem em snapshots; NÃO tocar em `~/.gemini/config/`; NÃO fazer commit/push.
- **DoD Determinístico:**
  - `/home/nandodev/.local/bin/uv run probe compare --help` (`exit code 0`)
  - `/home/nandodev/.local/bin/uv run --extra dev pytest scripts/hooks/tests/test_elo_3_overwrite.py scripts/probe/tests/test_probe_cli.py -v` (`100% PASS`, `exit code 0`)
  - `grep -rn "/home/nandodev" scripts/probe/ pyproject.toml` (`0` ocorrências).

---

### Pacote 4 — Verificação Integrada Independente (Worker: `w-verifier-2`, somente leitura, `gemini-4-neon-low`)
Executa **após** os 3 workers concluírem:
1. `bash /home/nandodev/projects/clearer-engineering-harness/clearer-engineering/tests/run-fast-tests.sh` (`13/13 PASS`)
2. `/home/nandodev/.local/bin/uv run --extra dev pytest` em `clearer-engineering-harness` (`test_ceh_core_api.py`) e em `benchmark-antigravity` (`test_elo_3_overwrite.py` + `test_probe_cli.py`)
3. **Integração real cross-repo `ST-02`:** executar `antigravity-harness-enhancements/hooks/hooks_dispatcher.py` com `CEH_PLUGIN_DIR=/home/nandodev/projects/clearer-engineering-harness/clearer-engineering` comprovando consumo efetivo de `ceh_core.api` (`API_VERSION == "1.0"`) em comando seguro e comando destrutivo (`deny`)
4. **Execução real `GV-01`:** `/home/nandodev/.local/bin/uv run probe compare --baseline /home/nandodev/projects/clearer-engineering-harness/clearer-engineering --candidate /home/nandodev/projects/clearer-engineering-harness/clearer-engineering --suite deterministic --out /tmp/probe-wave2-verify` validando `manifest.json` contra `run-manifest.schema.json` e presença de `report.md`
5. `/home/nandodev/projects/antigravity_world/scripts/drift-check.sh` (`5/5 PASS`)
6. `git diff --stat`, `git diff --check` e `git status --short` nos 3 repositórios + auditoria das proibições + tabela final `SUPPORTED` / `UNSUPPORTED`.

---

## 3. Topologia do `/swarm` (Onda 2)

| Worker | Repositório Alvo | Branch | Modelo | Escopo Fechado |
| :--- | :--- | :--- | :--- | :--- |
| **`w-core`** | `clearer-engineering-harness` | `dev-wave2-api` *(nova)* | Padrão | `ST-01` (`pyproject.toml`) + `ST-02` (`ceh_core.api` + testes) |
| **`w-enhancements-2`** | `antigravity-harness-enhancements` | `dev-security-opt-01-p01` | Padrão | `ST-01` (`pyproject.toml`) + `ST-02` (`hooks_dispatcher.py`) + `GV-02` (`EXPERIENCE.md` + template) |
| **`w-benchmark-2`** | `benchmark-antigravity` | `dev-probe-hygiene` | Padrão | `ST-01` (`pyproject.toml`) + `GV-01` (`uv run probe compare` + testes) |
| **`w-verifier-2`** | Todos *(somente leitura)* | — | `gemini-4-neon-low` | Suítes completas + integração cross-repo `ST-02` + `probe compare` + `drift-check.sh` |
