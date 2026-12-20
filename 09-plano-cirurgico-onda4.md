# 09 — Plano Cirúrgico de Execução (Onda 4)

**Data:** 2026-12-18  
**Status:** Onda 4 concluída nos 3 itens ativos (`W4-01`, `W4-02`, `W4-03`); `W4-04` mantido adiado por YAGNI.  
**Pré-requisitos concluídos (`OBSERVED`):**
- Ondas 1–3 `11/11` concluídas ([04-backlog-evolucao.md](04-backlog-evolucao.md)).
- Core (`clearer-engineering-harness` `main @ e3ae2cc`): `78/78` core (`doc-audit 84/84`) + `gemini-decision-2` ativo em `LIVE_API`.
- Enhancements (`antigravity-harness-enhancements` `main @ 89fe7a5`): `34/34` testes + hardening P0 (PR #6/#7, #10/#11) + W4-02 (PR #8/#9) + `graphify 0.9.130`.
- Benchmark (`benchmark-antigravity` `main @ d41028d`): `37/37` pytest + `probe parity --ci PASS` + `F3-08` ao vivo (PR #4–#7).
- Hub (`antigravity_world`): `12/12` testes + `drift-check.sh` `6/6 PASS` (`always_on = 5.466 / 22.000 B`).

---

## 1. Pacotes da Onda 4

### `W4-01` — `benchmark-antigravity`: Eval A/B `gemini-decision-1` vs `gemini-decision-2` + Multimodal — **Concluído (`main @ 9adcb92`)**
- **Repositório:** `/home/nandodev/projects/benchmark-antigravity` (`dev @ 12adac8`, `main @ 9adcb92`, PR #2 e PR #3).
- **Escopo:** Subcomando `probe eval-decision` (`decision_eval.py`) comparando `gemini-decision-1` vs `gemini-decision-2` em 12 casos (`diff-audit`, `claim-audit`, `route`) + smoke test multimodal (PNG), com `--max-cost 0.10` (custo observado: `\$0.001170`).
- **Resultado (`OBSERVED`):**
  - Texto (`12/12`, `100%` acurácia): `gemini-decision-2` mais rápido (`692.02 ms` média / `1020.80 ms` P95 vs `799.99 ms` / `1257.01 ms` no `v1`).
  - Multimodal PNG (`PASS`): `gemini-decision-2` `3.9x` mais rápido (`373.66 ms` vs `1449.02 ms`) e mais calibrado (`is_predominantly_red: 0.9932`, `confidence: 0.9951`).
- **DoD:** `manifest.json` + `report.md` gerados em `benchmarks/models/`, `30/30` `pytest` `PASS` e `probe parity` `PASS`.

### `W4-02` — `antigravity-harness-enhancements`: Resolução de `OPT-005` (`UNKNOWN`) — **Concluído (`main @ f1a1368`)**
- **Repositório:** `/home/nandodev/projects/antigravity-harness-enhancements` (branch `docs/resolve-opt-005` a partir de `main`/`dev`).
- **Escopo:** Auditar registros pré-`v3.0.0` (`CHANGELOG.md`, `README.md`, `HARNESS_DOCUMENTATION.md`) e arquivar formalmente `OPT-005` como `ARQUIVADO (SEM REGISTRO)` em `EXPERIENCE.md`, preservando os fatos históricos de `rtk` e `Headroom` sem inferência.
- **DoD:** zero entradas `UNKNOWN` órfãs em `EXPERIENCE.md`; `34/34` `pytest` `PASS` (e `34/34` `unittest` via `test-runner.sh`); promovido via PR #8 (`-> dev`) e PR #9 (`-> main @ f1a1368`).

### `W4-03` — `antigravity_world`: Revalidação `App v2.42.0` + Plugin Graphify (ADR-003) — **Concluído (`hub-2.42.0`)**
- **Repositório:** `/home/nandodev/projects/antigravity_world` (validado em `2026-12-18` com `ANTIGRAVITY_LS_VERSION=hub-2.42.0` e `agy 1.6.0`).
- **Escopo:** Executar checklist da Seção 3 de [PARITY-MATRIX.md](PARITY-MATRIX.md) no `App v2.42.0`, confirmar que o badge *"Needs review"* não pausou plugins com hooks locais (`clearer-engineering`) e avaliar o plugin parceiro **Graphify** (`antigravity-plugins-partners/plugin/graphify`, descartado por YAGNI frente ao `graphify-mcp 0.9.130` local).
- **DoD:** [PARITY-MATRIX.md](PARITY-MATRIX.md) e [reports/radar/decisions.json](reports/radar/decisions.json) atualizados + `radar-check.py --save-baseline` + `12/12` `unittest` + `drift-check.sh` `6/6 PASS`.

### `W4-04` — `RADAR-02-F2`: Empacotamento Agent Plugins `1.1.0`
- **Status:** **Adiado por YAGNI** enquanto `bootstrap-workstation.sh` atender às estações locais.

---

## 2. Invariantes & Restrições de Segurança

1. Orçamento `always_on` mantido em `5.466 / 22.000 B` (`0 B` adicionados).
2. Execução de `W4-01` e `W4-02` deve ocorrer com o workspace aberto no respectivo repositório (ou com `CEH_ALLOWED_REPOS` explícito), respeitando `CEH WORKSPACE CONFINEMENT`.
3. Zero edição direta em `main` e Pre-Push CI Gate obrigatório (`exit 0`).
