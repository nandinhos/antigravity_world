# 04 — Backlog Priorizado de Evolução do Ecossistema

**Data:** 2026-12-31
**Status Geral:** **11/11 Concluídos (Ondas 1–3) + 3/3 Ativos da Onda 4 + Onda 5 Encerrada (6/6 PRs `main`) + Onda 6 Concluída (Core `v2.4.0`, Colab `0.8.1`/`1.0`, `PROP-007: PARTIAL_COMPOSE`, Handoff Duet `65/65`) + Onda 7 Concluída nos 4 Repos (`W7-01..W7-04` auditados; `W7-05` `HOLD_SHADOW_DUAL` com 4 ciclos reais coletados; `CAND-LOOP-01` em backlog) + Onda 8 Concluída (`W8-01..W8-04`, Core `v2.5.0 @ 38db54b`, `tag v2.5.0`)** *(`APP Desktop 2.0` revalidado em `App 2.43.0` / `hub-2.43.0`; CLI `agy 1.6.7` e Core `v2.5.0` registrados em [PARITY-MATRIX.md](./PARITY-MATRIX.md)).*
**Regra de Execução:** Nenhuma alteração de código nos 3 repositórios deve ser iniciada sem aprovação explícita por item ou lote.

---

## Fase A — Quick Wins (Semana 1 — Baixo Risco, Alto Impacto)

| ID | Repositório(s) | Componente *Harness²* | Esforço | Status | Descrição | Critério de Pronto (DoD) | Depende de |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- | :--- |
| **QW-01** | `enhancements` | `guardrails` | **P** | **Concluído** | Remover path hardcoded quebrado (`antigravity-clearer-engineering-harness`) em `hooks_dispatcher.py:36` e suportar `CEH_PLUGIN_DIR` via env var com fallback seguro. | `hooks_dispatcher.py` resolve Core via `CEH_PLUGIN_DIR` ou `~/.gemini/config/plugins/clearer-engineering/scripts`; testes de hook passam (`exit code 0`). | — |
| **QW-02** | `benchmark-antigravity` | `scripts` | **P** | **Concluído** | Parametrizar paths hardcoded (`/home/nandodev/...`) em `run_e2e_08_smoke_test.py` e demais runners via `Path.home()` / env vars. | Nenhum path `/home/nandodev` literal nos scripts ativos de benchmark; smoke test executa sem erro de path. | — |
| **QW-03** | `Core` + `enhancements` | `system prompt` | **P** | **Concluído** | Eliminar duplicação normativa entre `guardrails-safety.md` (Enhancements) e `security-policy.md` / `git-safety.md` (Core), mantendo o Core como fonte única de segurança base. | Zero regras duplicadas; carga `always_on` total $\le 22\text{ KB}$ verificada por script (`21.910 B`). | — |
| **QW-04** | `antigravity_world` | `plugins` | **P** | **Concluído** | Criar script de *drift check* unificado (`drift-check.sh`) auditando `~/.gemini/config/` (hooks ativos, plugins, symlinks, versões dos 3 repos e paridade CLI/IDE). | Script executa somente leitura e gera relatório determinístico de estado e divergências. | — |

---

## Fase B — Refatorações Estruturais (Semanas 2–4)

| ID | Repositório(s) | Componente *Harness²* | Esforço | Status | Descrição | Critério de Pronto (DoD) | Depende de |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- | :--- |
| **ST-01** | `Core`, `enhancements`, `benchmark` | `scripts` / `plugins` | **M** | **Concluído** | Padronizar empacotamento Python com `pyproject.toml` + `uv` nos 3 repositórios, definindo dependências explícitas e comandos de teste (`uv run pytest`). | Os 3 repos possuem `pyproject.toml` válido e suíte de testes executável via `uv run`. | QW-01, QW-02 |
| **ST-02** | `Core` + `enhancements` | `guardrails` | **M** | **Concluído** | Formalizar contrato público entre Core e 3rd-party (`ADR-002`): Core expõe interface estável de avaliação (`ceh_core.api`) e `enhancements` deixa de importar módulos internos por `sys.path`. | `enhancements` funciona como 3rd-party desacoplado; Core passa em 100% dos testes sem `enhancements` instalado. | ST-01 |
| **ST-03** | `benchmark-antigravity` | `scripts` | **M** | **Concluído** | Isolar `plugins/` no HOME virtualizado do `benchmark-antigravity` (cópia/mount do Core sob teste em vez de symlink global para `~/.gemini/config/plugins/`). | Runner A/B consegue comparar `Core@vA` vs `Core@vB` sem tocar nem ler `~/.gemini/config/plugins/`. | QW-02, ST-01 |
| **ST-04** | `Core` + `benchmark` | `plugins` | **M** | **Concluído** *(APP `9/10 OBSERVED`)* | Definir e validar matriz de paridade **APP / IDE / CLI** (`ADR-003`), incluindo checklist/smoke test para Antigravity Desktop 2.0 (APP). | Matriz de paridade documentada e validada no APP Desktop 2.0 (`hub-2.42.0` / `agy 1.6.0` em `PARITY-MATRIX.md`) + smoke test automatizado CLI/IDE (`probe parity` + `drift-check.sh`). | QW-04 |

---

## Fase C — Governança Contínua e Evolução com Modelos (Mês 2+)

| ID | Repositório(s) | Componente *Harness²* | Esforço | Status | Descrição | Critério de Pronto (DoD) | Depende de |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- | :--- |
| **GV-01** | `benchmark-antigravity` | `scripts` | **M** | **Concluído** | Criar CLI unificada `uv run probe compare` com suporte a *micro behavioral evals* em batch, teto de custo/tokens e saída padronizada (JSON + Markdown). | Comando único executa batch A/B e gera relatório auditável conforme `run-manifest.schema.json`. | ST-01, ST-03 |
| **GV-02** | `enhancements` + `antigravity_world` | `memory` | **P** | **Concluído** | Formalizar `EXPERIENCE.md` (*Harnessing-level recursion*) e template de candidato (`Propose`) vinculando cada regra/hook à versão do modelo que a justificou. | Template publicado e primeiras 5 entradas históricas (`OPT-002..005`, `HOOK-OPT-03`, `RULE-OPT-01`) migradas. | GV-01 |
| **GV-03** | `Core` + `benchmark` + `enhancements` | `scripts` | **G** | **Concluído** | Adicionar workflow de CI para Camada 1 (determinística/gratuita) em todos os PRs e gatilho manual/release para Camada 2 (*micro behavioral evals* em batch). | CI verde em PRs sem custo de LLM; batch evals executáveis sob demanda com artefato anexado. | ST-01, GV-01 |

---

## Fase D — Onda 4: Consolidação & Calibração Contínua

| ID | Repositório(s) | Componente *Harness²* | Esforço | Status | Descrição | Critério de Pronto (DoD) | Depende de |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- | :--- |
| **W4-01** | `benchmark-antigravity` | `probe` / `models` | **M** | **Concluído** | Eval A/B `gemini-decision-1` vs `gemini-decision-2` (`diff-audit`, `claim-audit`, `route`) + smoke test multimodal (`--max-cost 0.10`). | `manifest.json` + `report.md` em `benchmarks/models/` (`12/12` `100%`, P95 `1020.80 ms`, multimodal `373.66 ms`); `30/30` `pytest` (`main @ 9adcb92`, PR #2/#3). | GV-01 |
| **W4-02** | `enhancements` | `memory` | **P** | **Concluído** | Auditar histórico pré-`v3.0.0` e arquivar formalmente `OPT-005` (`UNKNOWN`) em `EXPERIENCE.md`. | Zero entradas `UNKNOWN` órfãs em `EXPERIENCE.md`; `34/34` `pytest` `PASS` (`main @ f1a1368`, PR #8/#9). | GV-02 |
| **W4-03** | `antigravity_world` | `PARITY-MATRIX` | **P** | **Concluído** | Revalidar `APP Desktop 2.0` em `v2.42.0` (badge *"Needs review"* + plugin parceiro Graphify vs `graphify-mcp`). | Checklist Seção 3 atualizado (`hub-2.42.0` / `agy 1.6.0`) + plugin Marketplace Graphify avaliado (YAGNI) + `radar-check.py --save-baseline`. | ST-04 |
| **W4-04** | `enhancements` + `world` | `plugins` | **M** | **Adiado (YAGNI)** | Empacotamento do Enhancements como Agent Plugin `1.1.0` (`RADAR-02-F2`). | Abrir proposta apenas se surgir necessidade de distribuição sem `bootstrap-workstation.sh`. | — |

---

## Fase E — Onda 5 & Ciclo Radar `2026-12-21`

| ID | Repositório(s) | Componente *Harness²* | Esforço | Status | Descrição | Critério de Pronto (DoD) | Depende de |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- | :--- |
| **W5-C1** | 4 repos (`world`, `enhancements`, `benchmark`, `skills`) | `governance` | **M** | **Concluído** | Merge dos 6 PRs da Onda 5 em `main` mantendo Core (`clearer-engineering-harness @ e3ae2cc`) congelado. | `world#1`, `enhancements#12/#13`, `benchmark#8/#9`, `skills#1` mergeados; `drift-check.sh` em `PASS (exit 0)`. | W4-03 |
| **W5-C2** | `benchmark` + `enhancements` | `probe` / `RTK` | **M** | **Concluído (`COMPOSE`)** | A/B real `H0` vs `H_cand` (bundle 4 módulos) sob **Gemini Helium** em workload verboso (`n=3`/braço). | `total_tokens -70,1%`, `input -73,1%`, `output -22,5%`, mediana `-31,9%` (`probe-e2e-20261221T055226Z-bfe86cc7`); `W5-HELIUM-01: COMPOSE`. | GV-01 |
| **W5-C3** | `antigravity_world` | `radar` / `models` | **P** | **Concluído** | Pré-gate opt-in `--with-decision2` em `scripts/radar-check.py` (`max_retries=1`, timeout `<= 15s`, validação estrita `noul`/`confidence`). | `ROUTE-03` confirmado como incerteza calibrada legítima (`confidence = max(noul, 1 - noul)`); suíte `unittest` verde. | W4-01 |
| **W5-C4** | `skills` + `antigravity_world` | `skills` / `drift-check` | **P** | **Concluído** | Checks `[7/9..9/9]` em `drift-check.sh` + remediação de `laravel-design-system-v3` (`247 L / 11.296 B`). | `drift-check.sh PASS (exit 0)`; `graphify` em `WARN` consciente (`623 L / 38.648 B`). | QW-04 |
| **RADAR-2026-12-21** | `antigravity_world` | `radar` / `docs` | **P** | **Concluído** | Persistir [2026-12-21-deep-radar-dossier.md](./reports/radar/2026-12-21-deep-radar-dossier.md), atualizar `RESEARCH-SOURCES*.md` (`Firecrawl/Alexandria`, `Agent Skills Spec`, `τ-bench`, `The Scaffold Effect`) e faixa informativa não-bloqueante `upstream_info` (`500 L / 5.000 tokens`) no Check `[8/9]`. | `19/19` `unittest OK`; `drift-check.sh PASS (exit 0)` (`main @ 9eb0736`); 2 skills visíveis em `upstream_info`: `graphify` (`623 L`) e `laravel-frontend-design` (`528 L`). | W5-C4 |
| **NEXT-SKILLS-500L** | `skills` / `~/.gemini/config/skills` | `skills` | **P** | **Candidato (`Propose → Probe`)** | Avaliar poda de *progressive disclosure* de `graphify/SKILL.md` (`623 L / ~9.662 tok`) e `laravel-frontend-design/SKILL.md` (`528 L / ~5.231 tok`) para `< 500 L` / `< 5.000 tok`. | Somente após aprovação explícita; sem perda de gatilhos nem regressão em `drift-check.sh`. | RADAR-2026-12-21 |

---

## Fase F — Onda 6: Governança P1, Google Colab, `Propose → Probe` Helium, Core `v2.4.0` e Handoff Duet

| ID | Repositório(s) | Componente *Harness²* | Esforço | Status | Descrição | Critério de Pronto (DoD) | Depende de |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- | :--- |
| **W6-G1** | `antigravity_world` + host | `drift-check` / `skills` / `docs` | **P** | **Concluído (`PASS 9/9`)** | Validador YAML de frontmatter (`rules/*.md`, `SKILL.md`) + alerta MCP `eager: true` (`2e79fa8`), higiene `GEMINI.md` + desduplicação das `6` skills de mídia (`22` → `16`), e `docs/OPERATIONAL-GUIDE.md` + `PARITY-MATRIX.md` `agy 1.6.4` (`e128d95`). | `24/24` `unittest OK`; `always_on = 5.466 / 22.000 B`; `rules_block = 6.363 B (~1.591 tok)`; `customizations_block = 8.413 B (~2.104 tok)`. | W5-C4 |
| **W6-G2** | host + `antigravity_world` | `plugins` / `colab` | **P** | **Concluído (`PASS`)** | Instalação de `google-colab-cli 0.8.1` (`--with keyrings.alt` no WSL2 headless) + plugin oficial `google-colab 1.0` (`1 skill`, `1 MCP server`, sem `eager: true`). | Smoke test efêmero `colab run` (`COLAB_SMOKE_OK Linux-6.6.159+-x86_64-with-glibc2.39`), `600.75 compute units`, `0` VMs órfãs (`430471b`). | W6-G1 |
| **W6-G3** | `enhancements` + `benchmark` | `subagents` / `probe` | **M** | **Concluído (`PARTIAL_COMPOSE`)** | `PROP-007` (`0ff6283` → `70d133f`) + Probe A/B (`6c43947`): Camada 1 `0` regressões (`+0 B`); smoke `agy 1.6.4` `legacy view_file` OK (`6.68s`/`10.101 tok`) vs `modern read_file` OK (`8.27s`/`10.486 tok`) vs `orchestrator` OK (`5.13s`); Camada 2 `e2e` bloqueada em `fail_closed` (`PROVIDER_NO_COST_GUARANTEE`). | Entrada `W6-HELIUM-SUBAGENTS` registrada em `EXPERIENCE.md`; decisão: aplicar `subagent/mainAgent/model/commandExecutionPolicy` e **não migrar `tools:`**. | W6-G2 |
| **W6-G4** | `clearer-engineering-harness` | `core` / `release` | **M** | **Concluído (`v2.4.0`)** | Descongelamento do Core (`feat/onda-6-core-evolution @ efdaa8c`): `agentskills.io` em `clearer-bugfix` e `learned-lesson` (`5ae46c6`), frontmatter oficial dos 6 subagentes sem migrar `tools:` (`371c729`), bump `2.3.3` → `2.4.0` + `CHANGELOG.md` (`efdaa8c`). | `clearer-engineering (enabled, 2.4.0)` ativo; `0` warnings de frontmatter nas skills do Core; `always_on = 5.466 / 22.000 B` (`+0 B`). PR `dev -> staging -> main` pronto para promoção. | W6-G3 |
| **W6-G5** | `antigravity_world` | `handoff` / `duet` | **P** | **Concluído** | Consolidação final do hub e geração do Handoff Multi-LLM de 10 seções + JSON de paridade `65/65` (`reports/handoffs/2026-12-24-handoff-duet-onda6.md`) para sincronização com `antigravity-hub/catalogo.json`. | `65/65` IDs mapeados com status real pós-Onda 6 e evidências `OBSERVED`. | W6-G4 |

---

## Fase G — Onda 7: `clearer-grill`, `ceh-decide` Enxuto, `ADR-004` e Ponte de Pesquisa Opcional

| ID | Repositório(s) | Componente *Harness²* | Esforço | Status | Descrição | Critério de Pronto (DoD) | Depende de |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- | :--- |
| **W7-01** | `antigravity_world` | `governance` / `planning` | **P** | **Concluído** | Publicar [ADR-004](./ADRs/ADR-004-native-replacement-parity-gate.md) (*Native-Replacement Parity Gate* `M1–M6`), consolidar [11-plano-integracao-clearer-grill.md](./11-plano-integracao-clearer-grill.md) (v2.2 com check Ponytail, zero acoplamento a `loop-enginner`) e emitir spec canônico da Onda 7 em `docs/specs/`. | `31/31 unittest OK` + `drift-check.sh` `PASS 9/9` (`+0 B always_on`) em branch `feat/onda-7-clearer-grill-governance`. | W6-G5 |
| **W7-02** | `clearer-engineering-harness` | `planning` / `verification` | **M** | **Concluído (`e0e3b59`, PR #50 `MERGED`)** | Evoluir `scripts/ceh_decisions.py` (`route` com `ambiguity_complexity`, `needs_domain_invariants`, `external_research_tier` + novo subcomando `grill-check` com fallback stdlib), criar `skills/clearer-grill/SKILL.md` (`101 L`, multi-host por capacidade, `docs/specs/`, slot `EXTERNAL_VERIFY`) e atualizar rotas em `clearer` e `clearer-feature`. | `31/31 unittest`, `78/78 run-all-tests.sh`, `5/5 evals/run.sh`, `drift-check.sh 9/9` (`+0 B always_on`), `0` achados Codex (`6/6` CI) e PR #50 `MERGED` em `dev @ b6953d2`. | W7-01 |
| **W7-03** | `antigravity-harness-enhancements` | `memory` / `tool use` | **P** | **Concluído (`5bc31db`, PR #19 `MERGED`)** | Criar `proposals/PROP-008-clearer-grill-decisions-and-research.md`, bridge opcional `skills/ceh-research-bridge/SKILL.md` (`84 L`, Escada de Custo 0–3 + Firecrawl Credit-Refund `< 2m`/`< 20m` + anti-colisão `/browser`) fora do Core e registrar `W7-GRILL-01` + 4 skills `ACTIVE_3P` em `EXPERIENCE.md`. | `35 passed, 136 subtests` (`uv run pytest -q`), `guardrails-safety.md = 988 B` (`+0 B always_on`), `drift-check.sh PASS 9/9` e PR #19 `MERGED` em `dev @ 51872e6`. | W7-02 |
| **W7-04** | `benchmark-antigravity` | `probe` / `evals` | **M** | **Concluído (`40212ce`, PR #13 `MERGED`)** | Implementar corpus held-out de `9` cenários (`3 MEDIUM`, `3 HIGH`, `3 Adversariais`), avaliador determinístico `M1–M6` (`ADR-004`) e subcomando `probe grill-parity` (`LAYER_1_DETERMINISTIC` USD `0,0000` + `live` *fail-closed*) com veredito granular por ferramenta (`HOLD_SHADOW_DUAL` até `>= 3` ciclos reais). | `61+ passed` (`uv run pytest -q`), `uv run probe parity PASS`, `2/2` CI `SUCCESS`, `0` achados Codex (`has_any_findings: false`) e PR #13 `MERGED` em `dev @ 50e79d2` (`0` paths hardcoded). | W7-02, W7-03 |
| **W7-05** | `antigravity_world` + `enhancements` + `benchmark` | `governance` / `probe` | **M** | **`HOLD_SHADOW_DUAL` (`4` ciclos coletados; `6` erros de audit)** | Contrato dos ciclos `SHADOW_DUAL` ([12-contrato-ciclos-shadow-dual.md](./12-contrato-ciclos-shadow-dual.md)) e protocolo v2 ([13-protocolo-shadow-dual-v2-long-horizon.md](./13-protocolo-shadow-dual-v2-long-horizon.md)) executados em `4` ciclos reais (`8` braços: `brainstorming: 4`, `scope-guard: 4`, `bc-plan: 4`, `ddd-deep-domain: 3`). Em `enhancements`, `W7-GRILL-01` está em `HOLD_SHADOW_DUAL (CICLOS 01–03)` (`c217e04`). | [report.md](./reports/probe/longitudinal/report.md) (`2026-12-29T06:41:45Z`): `COMPLETE=6`, `ENV_PARTIAL=2`, `erros=6`, `warnings=8`, `M5` acumulado `0.9952x` (`15223` vs `15297`); veredito held-out `9/9`: **`HOLD_SHADOW_DUAL`** para as 4 ferramentas (`MISSING_CONTROLLED_AB_CAMPAIGN`). Pendente campanha `CONTROLLED_AB` real e reconciliação dos `6` erros de audit nos receipts `SD-CYCLE-02`/`04`. | W7-04 |

---

## Fase H — Onda 8: Snapshot `SessionStart`, Filtro Head-Tail, `ceh-bench` e Release Core `v2.5.0`

| ID | Repositório(s) | Componente *Harness²* | Esforço | Status | Descrição | Critério de Pronto (DoD) | Depende de |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- | :--- |
| **W8-01** | `clearer-engineering-harness` | `hooks` / `startup` | **M** | **Concluído (`564e4d7`, PR #51)** | Adicionar `scripts/ceh-session-snapshot.py` (hook `SessionStart`, `timeout: 5s`, `<= 1.500 B` UTF-8, `250 ms`, `HARDENED_GIT_BASE_ARGS`, `status: unavailable` em falha/timeout, detector `detect_oversized_rules()` `[WARN]` não-bloqueante em `ceh-doctor.sh` e `preflight.sh`). | Registrado em `hooks.json`; smoke tests `7/7 PASS` na Fase A; `SessionStart` observado ao vivo no hub (`antigravity_world`) em `2026-12-31`. | W7-02 |
| **W8-02** | `clearer-engineering-harness` | `output` / `test-runner` | **M** | **Concluído (`564e4d7`, PR #51)** | Adicionar `scripts/ceh_output_filter.py` (Head-Tail UTF-8, `water_fill_budgets`, spill `0600` com `O_NOFOLLOW`/`2 MiB`/`TTL 24h`/FIFO `20`, `hydrate_error_context` com `O_NONBLOCK` + `fstat(S_ISREG)`) e atualizar `scripts/test-runner.sh` (`194 L`, `CI=1` condicional preservando `${CI+x}` e `CEH_KEEP_ENV_CI=1`, `.ceh/last-ci-run.log` bruto integral). | `test-runner.sh <= 200 L` (`doc-audit.py`); `8/8` testes BDD (`test_output_filter.py`); `81/81` tier `core` (`6b68205`) segundo handoff de release. | W8-01 |
| **W8-03** | `clearer-engineering-harness` | `telemetry` / `rules` | **P** | **Concluído (`564e4d7`, PR #51)** | Adicionar `scripts/ceh_bench.py` + alias `ceh-bench` (`config/aliases.sh`, paridade `ceh-help.sh`) cobrindo `antigravity`, `antigravity-ide` e `antigravity-cli` sem duplicar sessões, evoluir `rules/AGENTS.md` (`4.799 B`, `+321 B`: higiene imagem `>150k`, Prompt Cache, reúso snapshot) e suítes BDD (`test_session_snapshot.py` `7/7`, `test_output_filter.py` `8/8`, `test_ceh_bench.py` `5/5`). | `run-all-tests.sh --full` `87/87 PASS` (`564e4d7`, handoff); `drift-check.sh PASS 9/9` (`always_on = 5.787 / 22.000 B`, `OBSERVED 2026-12-31`). | W8-01, W8-02 |
| **W8-04** | `clearer-engineering-harness` + `antigravity_world` | `review` / `release` | **P** | **Concluído (`38db54b`, `tag v2.5.0`)** | Corrigir 4 achados P2 do Codex Review + refinamento `err_matched` (`88b108e`, `c1a265b`, `6b68205`, PRs `#55 -> #56 -> #54`), consolidar release `v2.5.0` (Ondas 7 e 8; `plugin.json`, `CHANGELOG.md`, `README*.md`, `docs/plano-validacao-revisao-conselho-seniors.md`), promover `dev -> staging -> main`, taguear `v2.5.0`, reinstalar globalmente e registrar [handoff no hub](./reports/handoffs/2026-12-30-handoff-onda8-release-v2.5.0.md). | `tag v2.5.0 -> 38db54b` e `dev @ 06f78c0` (`OBSERVED`); `ceh-doctor.sh --verify` `151/151` byte a byte (`OBSERVED`); PR `#54` `12/12` verdes (handoff). | W8-03 |

---

## Backlog Estratégico — Sessões Dedicadas de Avaliação de Candidatos

| ID | Repositório / Alvo | Componente *Harness²* | Esforço | Status | Descrição | Critério de Pronto (DoD) | Gatilho de Ativação |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- | :--- |
| **CAND-LOOP-01** | `loop-enginner` (`/home/nandodev/projects/loop-enginner`) × `antigravity_world` | `execution environment` / `planning` | **M** | **Backlog (Sessão Dedicada)** | Conduzir sessão exclusiva de avaliação arquitetural do projeto `loop-enginner` (atualmente em ajustes/melhorias ativas) para decidir se entra como candidato oficial do ecossistema `antigravity_world` (`Propose → Probe → Compose`) ou permanece ferramenta independente: comparar fronteira real vs orquestração nativa do Antigravity (`/run-workflow`, `/swarm`, `/goal`), avaliar custo/benefício Ponytail v5, segurança (`--isolate`/bwrap) e eventual compatibilidade de planos (`*.phases.md`) com `clearer-grill` / `bc-plan`. | Dossiê de decisão (`ADMITIR` vs `MANTER_INDEPENDENTE`) registrado em `antigravity_world` + ADR/entrada em `EXPERIENCE.md`; zero acoplamento no Core antes da decisão. | Sinalização humana após estabilização dos ajustes em andamento no `loop-enginner`. |
