# 11 — Plano de Integração Nativa: `clearer-grill` (v2.1 — Validado & Refinado)

- **Data:** 2026-12-28 *(v1: 2026-12-27 → v2.1: pós-revisão das 6 questões + auditoria Ponytail + compatibilidade `loop-enginner`)*
- **Status:** **Aprovado para Execução Sequencial (Onda 7: `W7-01` → `W7-04`)**
- **Escopo:** `clearer-engineering` (`v2.4.0` → `v2.5.0`), `antigravity-harness-enhancements`, `benchmark-antigravity` e `antigravity_world`
- **ADRs Vinculados:** [ADR-001](ADRs/ADR-001-fronteira-evals-vs-benchmark.md), [ADR-002](ADRs/ADR-002-contrato-hooks-e-safety-gate.md), [ADR-003](ADRs/ADR-003-paridade-app-ide-cli.md), [ADR-004](ADRs/ADR-004-native-replacement-parity-gate.md)
- **Objetivo:** Internalizar no CLEARER Engineering Harness (CEH) uma camada nativa de entrevista adaptativa e especificação verificável (`clearer-grill` + `ceh-decide` + specs versionáveis em `docs/specs/` com loop de `learned-lesson` e suporte opt-in a planos multi-fase compatíveis com `loop-enginner`), mantendo desacoplamento rigoroso de ferramentas externas até prova numérica (`ADR-004`).

---

## 1. Contexto, Evidências `OBSERVED` e Achados Críticos

1. **`bc-plan` herdado do `bc-harness` (`OBSERVED`):** reside fora do CEH em `~/.gemini/config/skills/bc-plan/` (`specifier.md`, `clarifier.md`, `planner.md`), acoplado ao pipeline `ralph-control` (`PHASES.md`, `bc:run`), com o `clarifier` só rodando após `SPEC.md` existir.
2. **`/grill-me` nativo do Antigravity (`OBSERVED`):** listado no catálogo de sessão e em [PARITY-MATRIX.md](PARITY-MATRIX.md#L54); é comando exclusivo do usuário no host (não invocável autonomamente por agente).
3. **Achado Crítico de Segurança `G9/AL1` (`OBSERVED`):** o guardrail `[CEH CERTIFICATE INTEGRITY - G9/AL1]` bloqueia qualquer escrita de agente dentro de `.ceh/` (território reservado a certificados `last-ci-run.json`, `last-evals-run.json`, `radar-baseline.json`). Por isso, **é proibido armazenar specs em `.ceh/specs/`**; o local canônico versionável passa a ser **`docs/specs/<YYYY-MM-DD>-<slug>.md`**.
4. **Confinamento de Workspace (`OBSERVED`):** `hooks_dispatcher.py` impõe `[CEH WORKSPACE CONFINEMENT]`, impedindo escrita fora do workspace ativo da sessão. Logo, a Onda 7 executa em **1 sessão dedicada por repositório** na sequência `antigravity_world` (`W7-01`) → `clearer-engineering-harness` (`W7-02`) → `antigravity-harness-enhancements` (`W7-03`) → `benchmark-antigravity` (`W7-04`).
5. **Contrato Real do `loop-enginner` (`OBSERVED` em `/home/nandodev/projects/loop-enginner/`):**
   - Fork agnóstico do ralph-loop com 4 gates mecânicos (G0 término, G1 escrita, G2 testes, G3 verificador independente somente-leitura) e `1` commit por fase;
   - Aceita **qualquer caminho explícito** (`loop-enginner run docs/specs/YYYY-MM-DD-slug.phases.md`), sem copiar para `.loop-enginner/` nem acoplar o projeto ao wrapper;
   - Contrato de formato (`templates/PHASES.example.md` e `docs/GUIA-USO-PORTATIL.md`): headings `## Phase N: <Título>` (N inteiro positivo único sem zeros à esquerda; título sem `|` ou tab; `### Phase N.M:` sub-fase; qualquer outro `## ` encerra a fase), ao menos 1 checkbox `- [ ]` por fase descrito pelo **estado verificável no repositório** (arquivo/conteúdo/teste, pois o Gate 3 só lê), fases **autocontidas** (cada fase abre sessão nova) e zero menção a runtime do wrapper no trabalho de domínio.
6. **Observação sobre Firecrawl (`OBSERVED`):** plugin `firecrawl` (`v1.8.0`) instalado em `~/.gemini/config/plugins/firecrawl/`, porém tools `firecrawl_*` não estavam expostas em `<mcp_servers>` durante esta auditoria — prova prática de que o Core ($H_0$) **nunca** deve depender de Firecrawl, operando com fallback gracioso para `search_web` e mantendo o Firecrawl isolado na camada 3rd-party/Radar ([firecrawl-ingestion-plan.md](reports/radar/firecrawl-ingestion-plan.md)).
7. **Testes Congeladores e Frontmatter do Core (`OBSERVED` em `clearer-engineering/tests/`):**
   - `test_content_schema.py`: exige `name == dir_name`, `description` string não vazia, proíbe `version` no top-level (usar `metadata.version`), exige `compatibility` como string `<= 500` caracteres e valida que toda referência `/clearer-*` em agentes/skills resolve para `skills/<nome>/SKILL.md` existente;
   - `test_ceh_decisions.py`: valida `LIVE_API` mock, override `CEH_DECISIONS_MODEL`, escalada `confidence < 0.75` (Invariante 7), `FALLBACK_OFFLINE`, permissão `0600` na telemetria e os 5 invariantes herméticos de `ADR 003` (`CRITERIA.md §5`).

---

## 2. Consolidação das 6 Decisões Arquiteturais + Check de Over-Engineering (Ponytail v5)

### 2.1 Granularidade Adaptativa Proporcional à Complexidade (Ponto 1)
Antes de qualquer pergunta vigora a **Regra Zero (*Codebase-First + Memória*)**: consultar código (`OBSERVED file:line`), `docs/specs/` recentes e `dev-memory` (`memory_search` ou `.dev-memory/learned-lessons.jsonl`). O que já é verificável gera **0 perguntas**.

| Faixa do Nó | Classificação (`ambiguity_complexity`) | Condição Estrutural | Granularidade por Turno | Formato Obrigatório |
| :--- | :--- | :--- | :--- | :--- |
| **Nível A — Crítico / Poda** | `HIGH_ARCHITECTURAL` | Arquitetura, schema, auth/segurança, contrato público, invariante de domínio, ou `confidence < 0.75` | **Estritamente `1` pergunta** (*Single-Node Lock*) | Espaço fechado (2–4 opções) + 1ª `(Recommended)` + impacto `A vs B` |
| **Nível B — Fronteira Ortogonal** | `MEDIUM_BRANCH` | Decisões independentes entre si (`independent(Q1, Q2) == true`, resposta de Q1 não altera Q2) | **`1` a `2` perguntas** (rebaixa para `1` se houver acoplamento) | Opções fechadas + recomendação por pergunta |
| **Nível C — Paramétrico Folha** | `LOW_PARAMETRIC` | Parâmetros folha ortogonais ou confirmação de exclusões/defaults `OBSERVED` | **Micro-lote de até `3` perguntas** | Defaults pré-preenchidos para aceite rápido ou ajuste |

- **Tetos anti-loop:** `LOW = 0` turnos · `MEDIUM (LIGHT) = 0–2` turnos · `HIGH (FULL) = até 5` turnos + `1` passada adversarial do Clarifier.
- **Critério objetivo de convergência:** `unresolved_blocking_nodes == 0`, `needs_clarification_markers == 0` e `ceh-decide grill-check` retornando `spec_ready == true` com `min_confidence >= 0.75`.

### 2.2 Integração `ceh_decisions.py` + Auditoria Ponytail Anti-Over-Engineering (Ponto 2)

Aplicando a **Escada Ponytail v5** sobre os engates propostos no `ceh_decisions.py`:

| Mudança Proposta | Auditoria Ponytail v5 | Veredito Final |
| :--- | :--- | :--- |
| **Evoluir `ceh-decide route`** (`clearer-grill` + `ambiguity_complexity` + `needs_domain_invariants`) | **Aprovado (Degrau 2 — Reúso):** roda no mesmo passe único de `~150 ms` (`0` chamadas extras) e conecta complexidade → granularidade (Ponto 1). | **IMPLEMENTAR** |
| **Novo subcomando `ceh-decide grill-check`** (5 perguntas atômicas sobre prontidão da spec) | **Aprovado (Degrau 7 — Verificação determinística):** serve simultaneamente como gate de saída da entrevista (Invariante 6) e como métrica `M3` no Probe A/B (`ADR-004`). | **IMPLEMENTAR** |
| **Novo subcomando separado `ceh-decide research-route`** | **REJEITADO por YAGNI (Degrau 1):** duplicaria parser/CLI/round-trip para decisão sob demanda (~10% das sessões). | **CONSOLIDAR EM `route`** via 1 pergunta atômica adicional `external_research_tier` (`LOCAL_ONLY \| NATIVE_FREE \| DEEP_EXTERNAL \| BROWSER_UI`) no mesmo passe único! |

> `// shortcut: teto = 3 ciclos reais exigindo roteamento de pesquisa isolado no meio da conversa fora do route; gatilho = extrair external_research_tier para subcomando dedicado research-route.`

#### Contrato Determinístico de Saída no `ceh_decisions.py` (Python detém o controle — Invariante 6)
- **`run_route(prompt_text)`** passa a avaliar 6 perguntas atômicas no mesmo prefill (`risk_dial`, `target_skill` incluindo `clearer-grill`, `has_business_ambiguity`, `ambiguity_complexity`, `needs_domain_invariants`, `external_research_tier`) e calcula em código:
  - `grill_mode`: `FULL | LIGHT | SKIP`
  - `recommended_granularity`: `ATOMIC_1 | ORTHOGONAL_2 | PARAMETRIC_3 | NONE`
  - `activate_domain_invariants`: `bool` (`needs_domain_invariants.noul >= 0.70`)
  - `recommended_research_tier`: `LOCAL_ONLY | NATIVE_FREE | DEEP_EXTERNAL | BROWSER_UI`
  - `confirm_before_external_spend`: `bool` (`True` se `recommended_research_tier == "DEEP_EXTERNAL"` e `confidence < 0.75`)
- **`run_grill_check(spec_text)`** avalia 5 perguntas atômicas univariadas:
  1. `has_unresolved_ambiguity` (`noul`) — falha se `>= 0.70`
  2. `has_explicit_out_of_scope` (`noul`) — falha se `< 0.70`
  3. `has_verifiable_rigid_criteria` (`noul`) — falha se `< 0.70`
  4. `mixes_implementation_into_rigid` (`noul`) — falha se `>= 0.70`
  5. `has_internal_contradiction` (`noul`) — falha se `>= 0.70`
  - Emite `spec_ready: bool`, `blocking_defects: list[str]`, `low_confidence_flags: list[str]` e `exit code 0/1` (com fallback determinístico 100% stdlib no `_deterministic_fallback_evaluator` + saída `--human` em pt-BR).

### 2.3 Artefato Versionável, Loop de Lições Aprendidas & Plus `loop-enginner` (Ponto 3)
1. **Artefato Principal Versionável:** **`docs/specs/<YYYY-MM-DD>-<slug>.md`** (obrigatório em `grill_mode == FULL`; opcional em `LIGHT`; omitido em `SKIP`).
   - Compatível como prova `SUPPORTED` com SHA-256 no `evidence-report.sh`; `0 B` em `always_on` e `Customizations`.
   - **4 Blocos canônicos:** (1) Contexto `OBSERVED`; (2) Tabela da *Design Tree* (nó, complexidade, decisão escolhida, alternativas rejeitadas + motivo, evidência); (3) Contrato Congelado (`RIGID`, `FLEXIBLE`, `FORA DE ESCOPO`, `INVARIANTS` condicionais, Clarifier `Q-XX` + veredito `grill-check` / `ponytail-check`, trilha externa de créditos quando usada); (4) **Fechamento Pós-Entrega & Lições Aprendidas** (resultado do `evidence-report.sh`, desvios da Zero-Decision Rule, acertos, erros descobertos e vínculo com `learned-lesson` → `dev-memory` / `.dev-memory/learned-lessons.jsonl` e `EXPERIENCE.md`).
2. **Cartão de Aprovação na IDE:** `implementation_plan.md` com `RequestFeedback: true` referencia o spec versionado sem duplicar texto.
3. **Plus Opt-In — Compatibilidade Neutra com Planos Multi-Fase (`loop-enginner` / Orquestração Longa):**
   - **Somente** quando a entrega exigir múltiplas fases autônomas longas (opt-in explícito ou `HIGH` multi-fase), o `clearer-grill` emite o arquivo irmão **`docs/specs/<YYYY-MM-DD>-<slug>.phases.md`** seguindo estritamente o contrato neutro observado em `loop-enginner`:
     - Headings `## Phase N: <Título>` (N inteiro positivo único, sem `|` ou tab; sub-fases `### Phase N.M:`);
     - Cada fase **autocontida** (objetivo, contexto/caminhos, referência ao spec, limites, comando de teste);
     - Cada checkbox `- [ ]` escrito pelo **estado verificável no repositório** (arquivo, símbolo, teste — compatível com o Gate 3 somente-leitura);
     - Zero dependência de runtime do `loop-enginner` (utilizável tanto via orquestração nativa do Antigravity quanto via `loop-enginner run docs/specs/<YYYY-MM-DD>-<slug>.phases.md` ou humano).

### 2.4 Desacoplamento Quantitativo de Ferramentas Externas (Ponto 4 — [ADR-004](ADRs/ADR-004-native-replacement-parity-gate.md))
- Ferramentas em avaliação (`ACTIVE_3P` → `SHADOW_DUAL` → `RETIRED_BY_NATIVE`): `brainstorming`, `scope-guard`, `bc-plan`, `ddd-deep-domain`.
- **Nenhuma** é removida antes de `>= 3` ciclos reais + campanha Probe A/B (`benchmark-antigravity`) atingir **`6/6` nas métricas `M1–M6`** definidas em [ADR-004](ADRs/ADR-004-native-replacement-parity-gate.md), com avaliação **individual por ferramenta**.
- Com o plus `*.phases.md` compatível com `loop-enginner`, até a dependência histórica do `PHASES.md` do `bc-plan` passa a ter substituto nativo testável sem regressão.

### 2.5 Arquitetura Multi-Host Agnóstica por Capacidades (Ponto 5)
- **Camada 1 (Núcleo Semântico Agnóstico):** `clearer-grill/SKILL.md` usa 4 primitivas abstratas (`ELICIT_NODE`, `VERIFY_DECISION`, `PERSIST_SPEC`, `CHECKPOINT_PLAN`) sem nomes de tool hardcoded no fluxo de negócio.
- **Camada 2 (*Capability-Based Binding* em 3 Níveis):**
  1. **UI Estruturada Nativa** (Antigravity IDE/APP `ask_question` + `RequestFeedback`, Claude Code `AskUserQuestion`);
  2. **Turno Interativo em Texto** (`agy` CLI interativo, Muse, DSH, Hermes — bloco Markdown padronizado `[A] (Recomendado)`, `[B]`, `[C]`, impacto, evidência);
  3. **Headless / Batch / CI** (`agy -p`, Probe — *fail-closed* sem hang: em `LIGHT` sem conflito registra `[ASSUMED_RECOMMENDED]`; em `FULL` ou bifurcação bloqueante grava `status: BLOCKED_NEEDS_HUMAN` com fila `Q-XX` e encerra).

### 2.6 Camada Integrada Opcional de Firecrawl com Recuperação de Créditos (Ponto 6)
- **Core ($H_0$):** zero dependência de Firecrawl. Recebe apenas o slot opcional `EXTERNAL_VERIFY` no `clearer-grill` + o campo `external_research_tier` já embutido no `ceh-decide route`.
- **Camada `enhancements` (Ponte Opcional `ceh-research-bridge`):**
  1. **Escada de Custo (0 Crédito Primeiro):** Degrau 0 (repo + `docs/specs/` + `dev-memory`) → Degrau 1 (`gemini-api-docs`, `Context7`, `.md`/RSS/Atom oficiais) → Degrau 2 (`search_web`) → Degrau 3 (Firecrawl sob pedido explícito ou `external_research_tier == DEEP_EXTERNAL` com `confidence >= 0.75`).
  2. **Anti-Colisão Automática:** `external_research_tier == BROWSER_UI` bloqueia Firecrawl e roteia para `/browser` ou `chrome-devtools`.
  3. **Fallback Gracioso:** se `firecrawl_*` não estiver autenticado/exposto, degrada para `search_web` registrando `FIRECRAWL_UNAVAILABLE`.
  4. **Recuperação Obrigatória de Créditos (`OBSERVED` em `firecrawl/references/feedback.md` e `firecrawl-ingestion-plan.md §5`):**
     - `firecrawl_search` → `firecrawl_search_feedback` em **`~2 min`** (`searchId` + `rating` + `valuableSources`/`missingContent`/`querySuggestions`);
     - `firecrawl_scrape`/`parse`/`map` → `firecrawl_feedback` em **`~2 min`** (`endpoint` + `jobId` + **`note` substantiva obrigatória** para evitar `400 INVALID_BODY`);
     - Alexandria → `firecrawl_feedback` (`endpoint: "alexandria"`) em **`20 min`** (`requestedWebsite`, `objective`, `rationale`, `rating`);
     - `max_retries=1` (somente `retryable: true`), aviso prévio se `> 25` créditos estimados, zero segredos nos campos e registro de `spent / feedback_sent / refunded` no spec.

---

## 3. Fluxo Integrado & Sequência Funcional da Onda 7 (`W7-01` → `W7-04`)

```mermaid
flowchart LR
    W71["W7-01: antigravity_world (Governanca, ADR-004, Plano v2.1, Spec Onda 7)"] --> W72["W7-02: clearer-engineering-harness (Core: ceh_decisions + clearer-grill + testes)"]
    W72 --> W73["W7-03: antigravity-harness-enhancements (PROP-008 + Firecrawl Research Bridge + EXPERIENCE)"]
    W73 --> W74["W7-04: benchmark-antigravity (Corpus 9 cenarios + Avaliador M1-M6 + Probe A/B)"]
```

| Etapa | Repositório (Workspace Dedicado) | Branch Base → Feature | Entregas Cirúrgicas | Validação Obrigatória |
| :---: | :--- | :--- | :--- | :--- |
| **`W7-01`** | `antigravity_world` | `main` → `feat/onda-7-clearer-grill-governance` | [ADR-004](ADRs/ADR-004-native-replacement-parity-gate.md), Plano `11` v2.1, Backlog Fase G (`04`), Spec canônico + `*.phases.md` da Onda 7 em `docs/specs/` | `python3 -m unittest discover -s tests` + `bash scripts/drift-check.sh` (`PASS 9/9`) |
| **`W7-02`** | `clearer-engineering-harness` | `dev` → `feat/onda-7-clearer-grill` | `ceh_decisions.py` (`route` enriquecido + `grill-check` + fallback stdlib + `--human`), `skills/clearer-grill/SKILL.md` (`<= 170 L`), rotas em `clearer/SKILL.md` e `clearer-feature/SKILL.md`, testes em `test_ceh_decisions.py` | `bash clearer-engineering/tests/run-all-tests.sh` + `bash evals/run.sh` (`5/5`) + `drift-check.sh` (`+0 B always_on`) |
| **`W7-03`** | `antigravity-harness-enhancements` | `dev` → `feat/onda-7-clearer-grill-bridge` | `proposals/PROP-008-clearer-grill-decisions-and-research.md`, `docs/research-bridge-firecrawl.md` (ou playbook opcional fora do Core), registro `ACTIVE_3P` + critérios `M1–M6` das 4 skills em `EXPERIENCE.md` | `uv run pytest` + `guardrails-safety.md` intacto (`988 B`, `+0 B always_on`) |
| **`W7-04`** | `benchmark-antigravity` | `dev` → `feat/onda-7-probe-grill-parity` | Corpus held-out de `9` cenários (`3 MEDIUM`, `3 HIGH`, `3 Adversariais`) + avaliador determinístico `M1–M6` (`H_legacy` vs `H_native`) em Camada 1 + runner preparado para Camada 2 sob teto explícito | `uv run pytest` + `uv run probe parity` + campanha `H_legacy` vs `H_native` com `manifest.json`/`report.md` |

---

## 4. Restrições Invioláveis & Orçamentos

- **Orçamento `always_on`:** **`+0 B`** (`5.466 / 22.000 B` mantido intacto).
- **Orçamento `SKILL.md`:** `clearer-grill/SKILL.md` `<= 170` linhas (`< 500 L / < 5.000 tok`, frontmatter `agentskills.io` sem `version` top-level e `compatibility` string `<= 500` chars).
- **Proibido criar subagente novo** para `clarifier` — reaproveitar `ceh-architect` ou `ceh-reviewer` em *Goldfish Isolation* (`HIGH`).
- **Proibido escrever em `.ceh/`** — respeitar `G9/AL1`.
- **Proibido remover `bc-plan`, `brainstorming`, `scope-guard` ou `ddd-deep-domain`** antes da aprovação individual `6/6` em `M1–M6` (`W7-04`) + `>= 3` ciclos reais (`ADR-004`).
