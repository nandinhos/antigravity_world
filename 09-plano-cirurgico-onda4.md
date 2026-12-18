# 09 — Plano Cirúrgico de Execução (Onda 4)

**Data:** 2026-12-18  
**Status:** Planejado e aprovado — aguardando execução nos repositórios irmãos (`antigravity-harness-enhancements` e `benchmark-antigravity`, respeitando `CEH WORKSPACE CONFINEMENT`) e rollout `App v2.42.0`.  
**Pré-requisitos concluídos (`OBSERVED`):**
- Ondas 1–3 `11/11` concluídas ([04-backlog-evolucao.md](04-backlog-evolucao.md)).
- Core (`clearer-engineering-harness` `main @ 6e6dab2`): `319/319` testes + `gemini-decision-2` ativo em `LIVE_API`.
- Enhancements (`antigravity-harness-enhancements` `main @ 9a485ef`): `34/34` testes + hardening P0 (PR #6/#7) + `graphify 0.9.130`.
- Hub (`antigravity_world`): `12/12` testes + `drift-check.sh` `6/6 PASS` (`always_on = 5.466 / 22.000 B`).

---

## 1. Pacotes da Onda 4

### `W4-01` — `benchmark-antigravity`: Eval A/B `gemini-decision-1` vs `gemini-decision-2` + Multimodal
- **Repositório:** `/home/nandodev/projects/benchmark-antigravity` (branch `feat/eval-decision-v2` a partir de `dev`).
- **Escopo:** Comparar `CEH_DECISIONS_MODEL=gemini-decision-1` vs `gemini-decision-2` em `diff-audit`, `claim-audit` e `route`, além de smoke test multimodal (classificação de screenshot de UI), com `--max-cost 0.10`.
- **DoD:** `manifest.json` + `report.md` gerados em `benchmarks/models/` e `pytest` `100% PASS`.

### `W4-02` — `antigravity-harness-enhancements`: Resolução de `OPT-005` (`UNKNOWN`) — **Concluído (`main @ f1a1368`)**
- **Repositório:** `/home/nandodev/projects/antigravity-harness-enhancements` (branch `docs/resolve-opt-005` a partir de `main`/`dev`).
- **Escopo:** Auditar registros pré-`v3.0.0` (`CHANGELOG.md`, `README.md`, `HARNESS_DOCUMENTATION.md`) e arquivar formalmente `OPT-005` como `ARQUIVADO (SEM REGISTRO)` em `EXPERIENCE.md`, preservando os fatos históricos de `rtk` e `Headroom` sem inferência.
- **DoD:** zero entradas `UNKNOWN` órfãs em `EXPERIENCE.md`; `34/34` `pytest` `PASS` (e `34/34` `unittest` via `test-runner.sh`); promovido via PR #8 (`-> dev`) e PR #9 (`-> main @ f1a1368`).

### `W4-03` — `antigravity_world`: Revalidação `App v2.42.0` + Plugin Graphify (ADR-003)
- **Repositório:** `/home/nandodev/projects/antigravity_world` (condicionado ao rollout `2.41.3 -> 2.42.0` na estação).
- **Escopo:** Executar checklist da Seção 3 de [PARITY-MATRIX.md](PARITY-MATRIX.md) no `App v2.42.0`, validar badge *"Needs review"* em plugins com hooks locais (`clearer-engineering`) e avaliar plugin parceiro **Graphify** do Marketplace vs `graphify-mcp 0.9.130`.
- **DoD:** [PARITY-MATRIX.md](PARITY-MATRIX.md) e [reports/radar/decisions.json](reports/radar/decisions.json) atualizados + `radar-check.py --save-baseline` + `12/12` `unittest`.

### `W4-04` — `RADAR-02-F2`: Empacotamento Agent Plugins `1.1.0`
- **Status:** **Adiado por YAGNI** enquanto `bootstrap-workstation.sh` atender às estações locais.

---

## 2. Invariantes & Restrições de Segurança

1. Orçamento `always_on` mantido em `5.466 / 22.000 B` (`0 B` adicionados).
2. Execução de `W4-01` e `W4-02` deve ocorrer com o workspace aberto no respectivo repositório (ou com `CEH_ALLOWED_REPOS` explícito), respeitando `CEH WORKSPACE CONFINEMENT`.
3. Zero edição direta em `main` e Pre-Push CI Gate obrigatório (`exit 0`).
