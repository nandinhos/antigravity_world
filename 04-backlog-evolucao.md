# 04 — Backlog Priorizado de Evolução do Ecossistema

**Data:** 2026-12-18
**Status Geral:** **11/11 Concluídos (Ondas 1–3) + 3/3 Ativos da Onda 4 Concluídos** *(`APP Desktop 2.0` revalidado em `App 2.42.0` / `hub-2.42.0` / `agy 1.6.0` conforme [PARITY-MATRIX.md](./PARITY-MATRIX.md)).*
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
| **ST-04** | `Core` + `benchmark` | `plugins` | **M** | **Concluído** *(APP `9/10 OBSERVED`)* | Definir e validar matriz de paridade **APP / IDE / CLI** (`ADR-003`), incluindo checklist/smoke test para Antigravity Desktop 2.0 (APP). | Matriz de paridade documentada e validada no APP Desktop 2.0 (`hub-2.41.3` / `agy 1.6.0` em `PARITY-MATRIX.md`) + smoke test automatizado CLI/IDE (`probe parity` + `drift-check.sh`). | QW-04 |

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
