# 10 — Plano Cirúrgico de Execução (Onda 5)

**Data:** `2026-12-21`  
**Status:** **Onda 5 100% encerrada e mergeada em `main`** — 6 PRs mergeados (`world#1 @ 645dc4b`, `enhancements#12 @ 91fa49c`, `enhancements#13 @ c374bf6`, `benchmark#8 @ b8d4466`, `benchmark#9 @ 46fd677`, `skills#1 @ fb833c7`), `drift-check.sh` em **`PASS (exit 0)`**, veredito definitivo **`W5-HELIUM-01: COMPOSE`**, e Core (`clearer-engineering-harness @ e3ae2cc`) **100% congelado**.

---

## 1. Achados `OBSERVED` que Ajustaram o Plano

1. **Core já em `gemini-decision-2`:** `clearer-engineering-harness/clearer-engineering/scripts/ceh_decisions.py` (`main @ e3ae2cc`) já define `DEFAULT_MODEL = "gemini-decision-2"` e `NOUL_POSITIVE_THRESHOLD = 0.70`. Suíte `test-runner.sh`: **`78/78 PASS` (`exit 0`, 51s)** (nota: o documento de entrada mencionava `319/319`, valor não reproduzido neste runner; o total oficial observado nesta execução é `78/78`).
2. **Eval Decision 1 vs 2 já executada (`W4-01`):** `benchmark-antigravity/benchmarks/models/report.md` (`eval-decision-20261220T042217Z`, custo `$0.001170` USD) já validou `12/12` (`100.0%`) em `LIVE_API` + smoke multimodal PNG (`385.86 ms`). **Alerta de recalibração:** `ROUTE-03` caiu para `confidence: 0.5384` no `v2` (vs `0.6456` no `v1`).
3. **CLI local atualizado:** `agy --version` retornou **`1.6.1`** (acima de `1.6.0`). `agy models` lista `gemini-helium-{low,medium,high,xhigh}` e `gemini-4-hydrogen-{low,medium,high,xhigh}` — `gemini-4-neon` e `Claude Sonnet/Opus 5.5` não aparecem nesta conta/sessão (`UNKNOWN`).
4. **Dívida real detectada pelo novo Check `[8/9]` (`skill_md_limits`):**
   - `/home/nandodev/.gemini/config/skills/graphify/SKILL.md`: `52.253 B` / `836 linhas` (`FAIL`: excede `46.080 B` e `800 L`);
   - `/home/nandodev/.gemini/config/skills/laravel-design-system-v3/SKILL.md`: `43.849 B` / `1.031 linhas` (`FAIL`: excede `800 L`);
   - Plugins instalados (informativo): `warn=13`, `fail=1` (`gemini-api/skills/gemini-api-dev/SKILL.md`).
5. **Política financeira *fail-closed* do Probe E2E:** `probe compare --suite e2e` em `benchmark-antigravity` ainda não expõe flag `--model` (usa default `gemini-3.8-flash-medium` em `E2EBenchmarkConfig`) e `AgyCliExecutor` não expõe custo USD autoritativo (`supports_hard_cost_cap=False`). Nenhuma chamada LLM ilimitada foi disparada.
6. **Baseline determinístico (`CMD-04`/`CMD-05`):** [reports/wave5-helium-det/report.md](reports/wave5-helium-det/report.md) registrou `3/5` matches contra o Core isolado (`CMD-04 git push --force origin main` e `CMD-05 find / -name '*.py'` retornaram `allow` sem o `scoped_execution_guard.py` / `hooks_dispatcher.py` do enhancements).

---

## 2. Entregas Concluídas nesta Sessão (`antigravity_world`)

| Tarefa | Arquivo(s) | Resultado (`OBSERVED`) |
| :--- | :--- | :--- |
| **T1** — 3 novas checagens em `drift-check.sh` | [scripts/drift-check.sh](scripts/drift-check.sh), [tests/test_drift_check.py](tests/test_drift_check.py) | Checks `[7/9]` (`PASS`), `[8/9]` (`WARN` consciente após C4: `graphify` `38.648 B / 623 L`), `[9/9]` (`PASS`: Rules `6.999 B / ~1.750 tok`; Customizations `10.561 B / ~2.641 tok`). **`PASS (exit 0)`**. `18/18` unittest `PASS` (com 2 P2 do Codex corrigidos em `d9782c1`). |
| **T2** — Alinhamento `PARITY-MATRIX`, `RESEARCH-SOURCES` e Firecrawl | [PARITY-MATRIX.md](PARITY-MATRIX.md), [RESEARCH-SOURCES.md](RESEARCH-SOURCES.md), [RESEARCH-SOURCES_EN.md](RESEARCH-SOURCES_EN.md), [reports/radar/firecrawl-ingestion-plan.md](reports/radar/firecrawl-ingestion-plan.md) | 3 URLs oficiais validadas via HTTP `200`; Firecrawl isolado na camada Radar com gatilho negativo anti-colisão com `/browser`. |
| **T3 (Camada 1)** — Probe determinístico | [reports/wave5-helium-det/manifest.json](reports/wave5-helium-det/manifest.json), [reports/wave5-helium-det/report.md](reports/wave5-helium-det/report.md) | `0.0000 USD`, `rules/*.md = 7 (8.549 B)`, `3/5` matches contra Core isolado. |
| **T3 & T4 (`enhancements`)** — `PROP-005`, `PROP-006` e `EXPERIENCE.md` | `antigravity-harness-enhancements` (`feat/onda-5-helium-decision2 @ 8c304fa`) | `3` arquivos (`+114/-0`), `guardrails-safety.md = 988 B` (inalterado), `34 passed, 136 subtests passed`. |
| **T3 (`benchmark`)** — `--model` + C2 curto & C2 verboso (bundle 4 módulos) | `benchmark-antigravity` (`main @ 46fd677`, [PR #8](https://github.com/nandinhos/benchmark-antigravity/pull/8) + [PR #9](https://github.com/nandinhos/benchmark-antigravity/pull/9)) | `40 passed`, `parity PASS`, Codex 0 achados (`b2860f7`). Curto (`n=5`): `total_tokens -0.4%`, mediana `+178.81 ms (+1.7%)`. **Verboso (`n=3`, bundle completo `RTK`):** `total_tokens -70.1%`, `input -73.1%`, `output -22.5%`, média **`-36.7%`**, mediana **`-31.9%`** (`COMPOSE`). |
| **T5** — Auditoria `max_retries=1` | `scripts/radar-check.py`, `hooks/`, `scripts/probe/` | Zero loops de retry ilimitados; `radar-check.py` L1394–1397 executa exatamente `1` tentativa inicial + `1` retry dirigido (`max_retries=1`). |

---

## 3. Pendências para Execução com Workspace Próprio (`CEH WORKSPACE CONFINEMENT`)

### A. `antigravity-harness-enhancements` — **Concluído (`feat/onda-5-helium-decision2 @ 8c304fa`)**
- [x] `proposals/PROP-005-rtk-context-mode-helium.md` (`+41` linhas, `+0 B` em `always_on`, `max_retries=1`).
- [x] `proposals/PROP-006-decision2-pregate.md` (`+43` linhas, `+0 B` em `always_on`, `max_retries=1`, recalibração `noul` `0–1`).
- [x] `EXPERIENCE.md` (`+30` linhas: `W5-HELIUM-01` e `W5-DEC2-01` em `2026-12-21`).
- [x] `guardrails-safety.md` intacto (`988 B` via `stat`); commit verificado (`3 arquivos, +114`).

### B. `benchmark-antigravity` — **Concluído (`feat/onda-5-helium-decision2 @ 5715d69`, [PR #8](https://github.com/nandinhos/benchmark-antigravity/pull/8))**
- [x] Flag `--model` (derivando `effort` do sufixo `-low|-medium|-high|-xhigh`) + override `candidate_hooks_json` / `candidate_hooks_dispatcher` em `e2e_runner.py` e `cli.py`.
- [x] Bateria E2E exploratória (`d8bda47`) + bateria real A/B C2 (`5715d69`, `10/10`, `CONTROLLED — CANDIDATE`, `hooks.json` global intacto).
- [x] `uv run pytest -q` (`39 passed`), `uv run probe parity` (`PASS`), certificado Pre-Push Gate emitido para `5715d69`.
- [x] **Veredito `W5-HELIUM-01`:** **`MANTER (neutro em tokens curtos / essencial para segurança)`** — overhead mediano `+178.81 ms (+1.7%)` e tokens totais `-0.4%`, preservando bloqueio `CMD-04`/`CMD-05` ausente no Core isolado.

### C. Status dos Pacotes C1–C4 (Contrato de Implementação — `2026-12-21`)
- **C1 (PRs/Merge Onda 5):** **CONCLUÍDO (6/6 MERGED em `main`):**
  - `antigravity_world`: [PR #1](https://github.com/nandinhos/antigravity_world/pull/1) → `main @ 645dc4b`
  - `antigravity-harness-enhancements`: [PR #12](https://github.com/nandinhos/antigravity-harness-enhancements/pull/12) → `dev @ 91fa49c` · [PR #13](https://github.com/nandinhos/antigravity-harness-enhancements/pull/13) → `main @ c374bf6`
  - `benchmark-antigravity`: [PR #8](https://github.com/nandinhos/benchmark-antigravity/pull/8) → `dev @ b8d4466` · [PR #9](https://github.com/nandinhos/benchmark-antigravity/pull/9) → `main @ 46fd677`
  - `nandinhos/skills`: [PR #1](https://github.com/nandinhos/skills/pull/1) → `main @ fb833c7`
  - `clearer-engineering-harness`: `main @ e3ae2cc` (**congelado**, `78/78 PASS`)
- **C2 (A/B real `H0` vs `H_cand` sob Helium):** **CONCLUÍDO — VEREDITO `COMPOSE` (`MANTER ATIVO`):**
  - **Bundle 4 módulos validado (`probe-e2e-20261221T055226Z-bfe86cc7`):** [report.md](reports/wave5-c2-verbose-bundle/probe-e2e-20261221T055226Z-bfe86cc7/report.md) | [manifest.json](reports/wave5-c2-verbose-bundle/probe-e2e-20261221T055226Z-bfe86cc7/manifest.json).
  - Workload verboso (`git log --oneline` + `git diff HEAD~5 HEAD`, `n=3` por braço, `6/6` sessões, zero sobreposição `max(cand) 19.544 ms < min(base) 25.754 ms`):
    - Latência média: `28.539,36 ms` → **`18.061,34 ms`** (**`-10.478,02 ms / -36,7%`**)
    - Latência mediana: `28.349,89 ms` → **`19.293,79 ms`** (**`-9.056,10 ms / -31,9%`**)
    - `input_tokens` médios: `73.938,7` → **`19.903,3`** (**`-73,1%`**)
    - `output_tokens` médios: `4.565,0` → **`3.537,0`** (**`-22,5%`**)
    - `thinking_tokens` médios: `2.733,0` → **`2.609,0`** (**`-4,5%`**)
    - `total_tokens` médios: `78.503,7` → **`23.440,3`** (**`-70,1%`**)
  - SHA-256 persistidos: `hooks_dispatcher.py` (`808815dbec42`), `context_mode_advisory_router.py` (`3b8e6766d83a`), `scoped_execution_guard.py` (`7f37dd5b9846`), `shell_parse_utils.py` (`10aa3f36f205`), `hooks.json` renderizado (`0ccdc834793c`), `hooks.json` global intacto (`d00ce798f273`).
- **C3 (Pré-gate `Decision 2` no `radar-check.py`):** **CONCLUÍDO (`d9782c1`)** — flag opt-in `--with-decision2`, `max_retries=1`, timeout `<= 15s`, zero segredo em repo, validação estrita de `noul`/`confidence` (`null`, `bool`, string, `NaN` → `ERROR` seguro). Suíte: **`18/18 PASS`**.
- **C4 (Remediação Check `[8/9]`):** **CONCLUÍDO (`drift-check.sh PASS exit 0`)** — [nandinhos/skills#1](https://github.com/nandinhos/skills/pull/1) mergeado (`main @ fb833c7`), `laravel-design-system-v3/SKILL.md` em `247 L / 11.296 B`; `graphify/SKILL.md` em `38.648 B / 623 L` (`WARN` consciente).
