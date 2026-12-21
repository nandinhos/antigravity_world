# 10 — Plano Cirúrgico de Execução (Onda 5)

**Data:** `2026-12-21`  
**Status:** Concluído no workspace autorizado (`antigravity_world`, branch `feat/onda-5-helium-decision2-v242`). Escritas em `antigravity-harness-enhancements` e `benchmark-antigravity` bloqueadas pelo guardrail `CEH WORKSPACE CONFINEMENT` (workspace ativo único). Core (`clearer-engineering-harness`) mantido **100% congelado**.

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
| **T1** — 3 novas checagens em `drift-check.sh` | [scripts/drift-check.sh](scripts/drift-check.sh), [tests/test_drift_check.py](tests/test_drift_check.py) | Checks `[7/9]` (`PASS`), `[8/9]` (`FAIL` real em 2 skills), `[9/9]` (`PASS`: Rules `6.999 B / ~1.750 tok`; Customizations `10.512 B / ~2.628 tok`). `JSON_VALID_OK`. `16/16` unittest `PASS`. |
| **T2** — Alinhamento `PARITY-MATRIX`, `RESEARCH-SOURCES` e Firecrawl | [PARITY-MATRIX.md](PARITY-MATRIX.md), [RESEARCH-SOURCES.md](RESEARCH-SOURCES.md), [RESEARCH-SOURCES_EN.md](RESEARCH-SOURCES_EN.md), [reports/radar/firecrawl-ingestion-plan.md](reports/radar/firecrawl-ingestion-plan.md) | 3 URLs oficiais validadas via HTTP `200`; Firecrawl isolado na camada Radar com gatilho negativo anti-colisão com `/browser`. |
| **T3 (Camada 1)** — Probe determinístico | [reports/wave5-helium-det/manifest.json](reports/wave5-helium-det/manifest.json), [reports/wave5-helium-det/report.md](reports/wave5-helium-det/report.md) | `0.0000 USD`, `rules/*.md = 7 (8.549 B)`, `3/5` matches contra Core isolado. |
| **T3 & T4 (`enhancements`)** — `PROP-005`, `PROP-006` e `EXPERIENCE.md` | `antigravity-harness-enhancements` (`feat/onda-5-helium-decision2 @ 8c304fa`) | `3` arquivos (`+114/-0`), `guardrails-safety.md = 988 B` (inalterado), `34 passed, 136 subtests passed`. |
| **T3 (`benchmark`)** — `--model` + baseline E2E A/A (`Helium` vs `Hydrogen`) | `benchmark-antigravity` (`feat/onda-5-helium-decision2 @ d8bda47`) | `cli.py` + `test_probe_cli.py` (`+89/-9`) + artefatos `wave5-helium-e2e/` (`23` arq, `+2531/-9`), `38 passed`, `parity PASS`. `Helium` vs `Hydrogen` (`n=6` cada): saída `-8.1%`, thinking `-7.8%`, total `-5.1%`, mediana `-5.3%`; variância A/A intra-modelo `~4.874 ms` (não mede `H0` vs `H_cand`). |
| **T5** — Auditoria `max_retries=1` | `scripts/radar-check.py`, `hooks/`, `scripts/probe/` | Zero loops de retry ilimitados; `radar-check.py` L1394–1397 executa exatamente `1` tentativa inicial + `1` retry dirigido (`max_retries=1`). |

---

## 3. Pendências para Execução com Workspace Próprio (`CEH WORKSPACE CONFINEMENT`)

### A. `antigravity-harness-enhancements` — **Concluído (`feat/onda-5-helium-decision2 @ 8c304fa`)**
- [x] `proposals/PROP-005-rtk-context-mode-helium.md` (`+41` linhas, `+0 B` em `always_on`, `max_retries=1`).
- [x] `proposals/PROP-006-decision2-pregate.md` (`+43` linhas, `+0 B` em `always_on`, `max_retries=1`, recalibração `noul` `0–1`).
- [x] `EXPERIENCE.md` (`+30` linhas: `W5-HELIUM-01` e `W5-DEC2-01` em `2026-12-21`).
- [x] `guardrails-safety.md` intacto (`988 B` via `stat`); commit verificado (`3 arquivos, +114`).

### B. `benchmark-antigravity` — **Commitado (`feat/onda-5-helium-decision2 @ d8bda47`); A/B real `H0` vs `H_cand` pendente**
- [x] Flag `--model` (derivando `effort` do sufixo `-low|-medium|-high|-xhigh`) em `scripts/probe/cli.py` + testes em `test_probe_cli.py` (`+89/-9`).
- [x] Bateria E2E exploratória `gemini-helium-high` vs `gemini-4-hydrogen-high` (`benchmarks/wave5-helium-e2e/summary.md`, `hooks.json` global intacto).
- [x] `uv run pytest -q` (`38 passed`) e `uv run probe parity` (`PASS`).
- [x] Commit `d8bda47` verificado (`23` arquivos, `+2531/-9`, working tree limpa).
- [ ] **Veredito `W5-HELIUM-01`:** reclassificar para **`MODELO VALIDADO / HARNESS A/B PENDENTE`** (não `COMPOSE`), pois a bateria rodou A/A sobre o mesmo Core (`variância A/A = 14.794,69 vs 9.920,27 ms`), sem isolar `RTK` / `context-mode v2` ON vs OFF.

### C. Status dos Pacotes C1–C4 (Contrato de Implementação — `2026-12-21`)
- **C1 (PRs/Merge Onda 5):** PR de `antigravity_world` (`feat/onda-5-helium-decision2-v242`) aberto via `gh pr create` (ver seção final). `antigravity-harness-enhancements` (`8c304fa`, CI `ci.yml`) e `benchmark-antigravity` (`d8bda47`, CI `ci.yml`) ficam prontos para push/PR nos respectivos workspaces.
- **C2 (A/B real `H0` vs `H_cand` sob Helium):** **BLOQUEADO POR ARQUITETURA** em `benchmark-antigravity/scripts/probe/e2e_runner.py` (L523–L556) — `setup_isolated_e2e_home()` nunca projeta `~/.gemini/config` e sempre escreve `hooks.json` executando **apenas** `{virtual_plugin_dir}/scripts/safety-gate.py`, sem carregar `hooks_dispatcher.py`, `rtk` ou `context-mode v2`. Exige evolução dedicada em `e2e_runner.py` dentro de `benchmark-antigravity` antes de gastar cota E2E.
- **C3 (Pré-gate `Decision 2` no `radar-check.py`):** **CONCLUÍDO** — flag opt-in `--with-decision2`, `max_retries=1` (teto imposto em código), timeout `<= 15s`, zero segredo em repo (`GEMINI_API_KEY` via env), fallback `SKIPPED`/`ERROR`, limiares `noul >= 0.70` e alerta `confidence < 0.75`. Suíte: **`17/17 PASS`**.
- **C4 (Remediação Check `[8/9]`):** **FORA DO WORKSPACE (`CEH WORKSPACE CONFINEMENT`)** — ambos os arquivos vivem em `~/.gemini/config/skills/` (já possuem pastas `references/`). Atenção: `graphify/SKILL.md` (`52.253 B / 836 L`) é versionado por `.graphify_version` (pode ser sobrescrito ao atualizar `graphify`); `laravel-design-system-v3/SKILL.md` (`43.849 B / 1.031 L`) pode ser fatiado com segurança movendo seções para `references/`.
