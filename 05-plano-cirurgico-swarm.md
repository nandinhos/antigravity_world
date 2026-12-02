# 05 — Plano Cirúrgico de Execução com `/swarm` (Onda 1 + Onda 2)

**Data:** 2026-12-01  
**Status:** Aprovado pelo usuário  
**Princípios:** Zero over-engineering (Ponytail v5), 100% orientado a evidências (`OBSERVED`), execução determinística com custo controlado de tokens e isolamento estrito por repositório.

---

## 1. Decisões-Chave de Minimalismo (Anti-Over-Engineering)

1. **Fronteira Física = Zero Conflito:** os 3 repositórios de código + `antigravity_world` são diretórios separados. Cada worker do `/swarm` é dono exclusivo de **1 único repositório**.
2. **Core Intocado na Onda 1 (`OBSERVED`):** `QW-01` a `QW-04` e `ST-03` **não exigem nenhuma alteração em `clearer-engineering-harness`**. Não instanciar worker para o Core na Onda 1 zera risco de regressão no $H_0$ e economiza tokens.
3. **Sem Refatoração de Histórico Morto (`OBSERVED`):** no `benchmark-antigravity`, 25 scripts contêm `/home/nandodev`, mas grande parte são campanhas encerradas (`e2e_04..07`) e snapshots imutáveis. Parametrizamos **apenas os 6 scripts ativos/reutilizáveis** via 1 helper stdlib (`scripts/common/paths.py`).
4. **Economia Real de `always_on` Sem Mexer no Core (`OBSERVED`):** a carga total atual é `22.798 B` (`19.612 B` Core + `3.186 B` Enhancements). Enxugar apenas `enhancements/rules/guardrails-safety.md` (`1.876 B` → $\le 1.000\text{ B}$) reduz o total para $\le 21.900\text{ B}$ mantendo o Core intocado.
5. **Verificação Determinística Obrigatória:** nenhum worker pode declarar "pronto" sem `COMMAND` + `EXIT CODE 0` + `RESULT` observados, auditados ao final pelo `w-verifier` (somente leitura).
6. **Zero Mutação em `~/.gemini/config/` e Zero `git push`:** todas as alterações permanecem locais até validação final.

---

## 2. Escopo Cirúrgico da Onda 1 (Quick Wins + Isolamento Base)

### Pacote 1 — `antigravity-harness-enhancements` (Worker: `w-enhancements`)
- **Caminho:** `/home/nandodev/projects/antigravity-harness-enhancements`
- **Branch atual (`OBSERVED`):** `dev-security-opt-01-p01` (**preservar integralmente** `telemetry/runs/*.jsonl` sem reverter nem commitar).
- **Alteração 1 (`QW-01` — Desacoplamento de path):**
  - **Arquivo:** `hooks/hooks_dispatcher.py` (linhas 35–43).
  - **Problema `OBSERVED`:** linha 36 usa `DEV_CEH_SCRIPTS = Path.home() / "projects" / "antigravity-clearer-engineering-harness" / "clearer-engineering" / "scripts"` (inexistente localmente).
  - **Patch cirúrgico:** resolver `CEH_SCRIPTS` na ordem determinística:
    1. Variável de ambiente `CEH_PLUGIN_DIR` (se definida e existente, usando `<CEH_PLUGIN_DIR>/scripts` ou `<CEH_PLUGIN_DIR>`),
    2. `~/.gemini/config/plugins/clearer-engineering/scripts` (plugin instalado),
    3. Sem path hardcoded de `~/projects/`.
  - **NÃO tocar:** regexes de segurança em `scoped_execution_guard.py` e `context_mode_advisory_router.py`.
- **Alteração 2 (`QW-03` — Remoção de duplicação `always_on`):**
  - **Arquivo:** `rules/guardrails-safety.md` (atualmente `1.876 B`, 24 linhas).
  - **Patch cirúrgico:** remover itens duplicados já cobertos pelo Core (`security-policy.md`, `git-safety.md`, `AGENTS.md`), mantendo apenas o delta exclusivo 3rd-party (Laravel/Sail/DB incremental, referência ao `hooks_dispatcher.py` e regra de Chat Masking). Meta: $\le 1.000\text{ B}$.
- **DoD Determinístico:**
  - `python3 -m py_compile hooks/hooks_dispatcher.py` (`exit code 0`)
  - Teste de execução/importação com `CEH_PLUGIN_DIR` customizado e com fallback padrão (`exit code 0`)
  - `wc -c rules/guardrails-safety.md` ($\le 1000\text{ B}$)
  - `git status --short` confirmando que `telemetry/runs/` não foi alterado.

---

### Pacote 2 — `benchmark-antigravity` (Worker: `w-benchmark`)
- **Caminho:** `/home/nandodev/projects/benchmark-antigravity`
- **Branch:** criar `dev-probe-hygiene` a partir de `main` (`v0.13.0`), mantendo `main` limpa.
- **Alteração 1 (`QW-02` — Parametrização cirúrgica):**
  - **Novo arquivo mínimo:** `scripts/common/paths.py` (~35 linhas, stdlib pura) expondo:
    - `REAL_HOME = Path(os.environ.get("BENCHMARK_REAL_HOME", str(Path.home())))`
    - `WORKSPACE_DIR = Path(os.environ.get("BENCHMARK_ROOT", str(Path(__file__).resolve().parents[2])))`
    - `CEH_REPO_DIR = Path(os.environ.get("CEH_REPO_DIR", str(REAL_HOME / "projects" / "clearer-engineering-harness")))`
    - `ENHANCEMENTS_REPO_DIR = Path(os.environ.get("ENHANCEMENTS_REPO_DIR", str(REAL_HOME / "projects" / "antigravity-harness-enhancements")))`
    - `AGY_BIN = Path(os.environ.get("AGY_BIN", str(REAL_HOME / ".local/bin/agy")))`
  - **Migrar apenas os 6 scripts ativos:**
    1. `scripts/benchmarks/run_e2e_08_smoke_test.py`
    2. `scripts/benchmarks/run_e2e_08_benchmark.py`
    3. `scripts/benchmarks/run_hook_opt_03_overwrite_comparison.py`
    4. `scripts/benchmarks/run_security_opt_01_p01_validation.py`
    5. `scripts/hooks/tests/test_elo_3_overwrite.py`
    6. `scripts/collectors/harness_telemetry_collector.py`
  - **NÃO tocar:** snapshots (`hooks_dispatcher_baseline.py`, `hooks_dispatcher_p0_snapshot.py`) nem runners históricos encerrados (`e2e_04..07`).
- **Alteração 2 (`ST-03` — Isolamento real de `plugins/` no HOME virtualizado):**
  - **Arquivos:** `scripts/benchmarks/run_e2e_08_smoke_test.py` (função `setup_virtual_home`, linhas 99–103) e `scripts/benchmarks/run_e2e_08_benchmark.py`.
  - **Patch cirúrgico:** aceitar parâmetro opcional `ceh_plugin_override: Optional[Path] = None`; quando fornecido, montar `config_dir / "plugins" / "clearer-engineering"` isolado em vez de linkar `~/.gemini/config/plugins` inteiro.
- **DoD Determinístico:**
  - `grep -n "/home/nandodev"` nos 6 scripts migrados retorna **0 ocorrências**
  - `pytest scripts/hooks/tests/test_elo_3_overwrite.py` (`11/11 PASS`, `exit code 0`)
  - `python3 -m py_compile` nos 6 scripts + `scripts/common/paths.py` (`exit code 0`).

---

### Pacote 3 — `antigravity_world` (Worker: `w-gov`)
- **Caminho:** `/home/nandodev/projects/antigravity_world`
- **Alteração (`QW-04` — Drift Check Unificado Somente Leitura):**
  - **Novo arquivo:** `scripts/drift-check.sh` (Bash estrito `set -euo pipefail`, zero mutação, suporte opcional a `--json`).
  - **Checagens determinísticas:**
    1. Existência, branch e `git describe` dos 3 repositórios;
    2. Ausência de path hardcoded quebrado em `hooks_dispatcher.py`;
    3. Soma de bytes `always_on` (Core `rules/*.md` + Enhancements `rules/*.md`), falhando se $> 22.000\text{ B}$;
    4. Estado de `~/.gemini/config/hooks.json` e presença dos wrappers em `~/.gemini/antigravity/bin/`;
    5. Detecção de symlinks quebrados em `~/.gemini/config/skills/`.
- **DoD Determinístico:**
  - `bash -n scripts/drift-check.sh` (`exit code 0`)
  - `./scripts/drift-check.sh` executa em $< 2\text{s}$ com saída estruturada.

---

### Pacote 4 — Verificação Independente (Worker: `w-verifier`, Somente Leitura)
Executa **após** os 3 workers da Onda 1 concluírem:
1. `bash /home/nandodev/projects/clearer-engineering-harness/clearer-engineering/tests/run-fast-tests.sh`
2. `pytest /home/nandodev/projects/benchmark-antigravity/scripts/hooks/tests/test_elo_3_overwrite.py`
3. `/home/nandodev/projects/antigravity_world/scripts/drift-check.sh`
4. `git diff --stat` e `git diff --check` nos repositórios alterados.
5. Consolida tabela final de evidências (`SUPPORTED` / `UNSUPPORTED`) para o Coordenador.

---

## 3. Topologia Enxuta do `/swarm` (Onda 1)

| Worker | Repositório Alvo | Modo | Modelo Sugerido | Escopo Fechado |
| :--- | :--- | :--- | :--- | :--- |
| **`coordinator`** | `/home/nandodev/projects/antigravity_world` | Orquestrador | Padrão (herdado) | Despacha Onda 1 em paralelo, aciona `w-verifier`, consolida evidências |
| **`w-enhancements`** | `antigravity-harness-enhancements` | Escrita | Padrão (herdado) | `QW-01` (`hooks_dispatcher.py`) + `QW-03` (`guardrails-safety.md`) |
| **`w-benchmark`** | `benchmark-antigravity` | Escrita | Padrão (herdado) | `QW-02` (`scripts/common/paths.py` + 6 scripts) + `ST-03` (isolamento `plugins/`) |
| **`w-gov`** | `antigravity_world` | Escrita | Leve/econômico (`flash`) | `QW-04` (`scripts/drift-check.sh`) |
| **`w-verifier`** | Todos (somente leitura) | Verificação | Leve/econômico (`flash`) | Suítes determinísticas + `drift-check.sh` + `git diff --check` |

---

## 4. Onda 2 (Somente Após Validar Onda 1)

1. **`ST-01` (`Core`, `enhancements`, `benchmark`):** adicionar `pyproject.toml` mínimo (`uv`) nos 3 repositórios.
2. **`ST-02` (`Core` + `enhancements`):** expor interface pública estável no Core (`ceh_core.api`) para consumo 3rd-party.
3. **`GV-01` + `GV-02`:** comando unificado `uv run probe compare` no `benchmark-antigravity` + `EXPERIENCE.md` em `enhancements`.
