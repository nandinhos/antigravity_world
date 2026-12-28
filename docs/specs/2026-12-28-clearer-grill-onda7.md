# SPEC: Integração Nativa `clearer-grill`, `ceh-decide` Enxuto & Governança de Paridade (Onda 7)

- **ID:** `SPEC-2026-12-28-clearer-grill-onda7`
- **Status:** `IMPLEMENTED` *(Onda 7 `W7-01..W7-04` concluída e auditada nos 4 repositórios; pronta para revisão/PRs e 3 ciclos `SHADOW_DUAL`)*
- **Risk Dial:** `HIGH` · **Grill Mode:** `FULL`
- **Documento de Plano:** [11-plano-integracao-clearer-grill.md](../../11-plano-integracao-clearer-grill.md) · **ADR:** [ADR-004](../../ADRs/ADR-004-native-replacement-parity-gate.md)
- **Backlog Relacionado (fora da Onda 7):** `CAND-LOOP-01` em [04-backlog-evolucao.md](../../04-backlog-evolucao.md) (sessão dedicada futura para avaliar candidatura de `loop-enginner`)

---

## 1. Contexto OBSERVED (Codebase-First)

- **Core (`clearer-engineering-harness` @ `dev`, v2.4.0):**
  - `clearer-engineering/scripts/ceh_decisions.py` (`1.296` linhas): opera com `gemini-decision-2` + fallback determinístico stdlib (`FALLBACK_OFFLINE`); subcomandos existentes: `diff-audit`, `claim-audit`, `route`, `stop-check`, `ponytail-check`, `stats`.
  - `clearer-engineering/tests/test_content_schema.py`: impõe `name == dir_name`, `description` não vazia, proibição de `version` top-level (usar `metadata.version`), `compatibility` string `<= 500` chars e resolução física de qualquer menção `/clearer-*` em `skills/<nome>/SKILL.md`.
  - `clearer-engineering/scripts/evidence_report.py`: exige arquivo versionado no Git para promover provas a `SUPPORTED` com SHA-256.
  - `clearer-engineering/scripts/adapters/{base,antigravity,claude_code,muse,fallback}.py` e `tools/package.py`: estabelecem arquitetura multi-host por contrato abstrato sem `if/else` de host espalhado.
- **Guardrails ativos (`OBSERVED` ao vivo):**
  - `G9/AL1` (`CEH CERTIFICATE INTEGRITY`) bloqueia escrita de agentes em `.ceh/`.
  - `CEH WORKSPACE CONFINEMENT` (`hooks_dispatcher.py:1390`) confina escritas ao workspace ativo da sessão.
- **Orçamentos (`drift-check.sh` em `2026-12-28`, `PASS 9/9`):**
  - `always_on = 5.466 / 22.000 B` (`core: 4.478 B`, `enhancements: 988 B`).
- **Projeto `loop-enginner` (`/home/nandodev/projects/loop-enginner/`):**
  - Ainda em evolução ativa pelo autor; mantido **fora da Onda 7** e catalogado em `CAND-LOOP-01` no [04-backlog-evolucao.md](../../04-backlog-evolucao.md) para avaliação própria de candidatura ao ecossistema `antigravity_world`.
- **Firecrawl (`~/.gemini/config/plugins/firecrawl/skills/firecrawl/references/feedback.md` e `reports/radar/firecrawl-ingestion-plan.md`):**
  - Tools `firecrawl_*` ausentes em `<mcp_servers>` nesta sessão (prova da necessidade de zero acoplamento no Core); feedback de reembolso exige janela `~2 min` (`search`/`scrape`/`parse`/`map`, com campo `note` obrigatório em `scrape`) e `20 min` (`alexandria`).

---

## 2. Registro da Design Tree (Acertos & Rejeições com Evidência)

| Nó | Complexidade | Decisão Escolhida | Alternativas Rejeitadas & Motivo | Evidência / Impacto |
| :--- | :--- | :--- | :--- | :--- |
| **`N-01`** | `HIGH_ARCHITECTURAL` | Granularidade adaptativa proporcional à complexidade (`1` atômica / `1–2` ortogonais / até `3` paramétricas) após *Codebase-First* | Fixo "sempre 1" (latência inútil em parâmetros folha) ou fixo "lotes de 3" (acoplamento causal em decisões arquiteturais) | Alinha-se ao Invariante 3 (Atomicidade) de `ADR 003` |
| **`N-02`** | `HIGH_ARCHITECTURAL` | Evoluir `ceh-decide route` (6 perguntas em 1 passe único) + criar **apenas 1** subcomando novo (`grill-check`) | Criar subcomando separado `research-route` — **rejeitado na auditoria Ponytail v5 (YAGNI)**; consolidado como `external_research_tier` dentro do próprio `route` (`0` round-trips extras) | Economiza parser/CLI/rede; `// shortcut:` documentado para `>= 3` ciclos reais mid-turn |
| **`N-03`** | `HIGH_ARCHITECTURAL` | Specs versionáveis em **`docs/specs/<YYYY-MM-DD>-<slug>.md`** + fechamento conectado ao `learned-lesson` (`dev-memory`) | `.ceh/specs/<slug>.md` — **rejeitado por colisão física com `G9/AL1`**; efêmero apenas em `implementation_plan.md` — rejeitado por perder rastreabilidade de acertos/rejeições | Bloqueio `G9/AL1` observado ao vivo; `docs/specs/` é prova `SUPPORTED` nativa no `evidence_report.py` |
| **`N-04`** | `HIGH_ARCHITECTURAL` | Desacoplamento granular por ferramenta somente após `6/6` em `M1–M6` no Probe A/B + `>= 3` ciclos reais (`ADR-004`) | Remoção imediata em bloco de `bc-plan`, `scope-guard`, `ddd-deep-domain` e `brainstorming` — rejeitada por violar premissa empírica do hub `antigravity_world` | Formalizado em `ADRs/ADR-004-native-replacement-parity-gate.md` |
| **`N-05`** | `MEDIUM_BRANCH` | Adiar integração com `loop-enginner` para sessão dedicada de avaliação de candidatura (`CAND-LOOP-01`) | Acoplar `*.phases.md` já na Onda 7 enquanto `loop-enginner` ainda passa por ajustes e melhorias ativas — rejeitada por YAGNI/estabilidade | Registrado em `04-backlog-evolucao.md` (`CAND-LOOP-01`); zero acoplamento na Onda 7 |
| **`N-06`** | `MEDIUM_BRANCH` | Multi-host agnóstico via 4 primitivas semânticas + *Capability-Based Binding* em 3 níveis (UI estruturada / Texto / Headless fail-closed) | `if host == ...` espalhado em skills ou wrapper PTY artificial — rejeitados como gambiarra anti-Ponytail | Alinhado a `ADR-003` e `adapters/base.py` |
| **`N-07`** | `HIGH_ARCHITECTURAL` | Firecrawl fora do Core ($H_0$): Core recebe apenas slot `EXTERNAL_VERIFY` + `external_research_tier` no `route`; bridge + Credit-Refund Loop ficam em `enhancements` | Acoplar Firecrawl no Core ou em `PreToolUse` — proibido por `firecrawl-ingestion-plan.md` e quebraria sessões sem OAuth ativo | `firecrawl_*` indisponível nesta sessão (`OBSERVED`); preserva Core 100% offline-ready |

---

## 3. Contrato Congelado (SDD 2.0 / Zero-Decision Rule)

### RIGID (Requisitos Verificáveis Binários)
- [x] `RF-01` (`W7-01`, `antigravity_world`): `ADRs/ADR-004-native-replacement-parity-gate.md`, `11-plano-integracao-clearer-grill.md` (v2.2), `04-backlog-evolucao.md` (Fase G + `CAND-LOOP-01`) e `docs/specs/2026-12-28-clearer-grill-onda7.md` existem em branch dedicada (`feat/onda-7-clearer-grill-governance @ 40ec75c`), com `31/31 unittest` e `drift-check.sh PASS 9/9` (`exit 0`).
- [x] `RF-02` (`W7-02`, `clearer-engineering-harness` @ `6bae1a8`): `ceh_decisions.py` estende `run_route()` com `ambiguity_complexity`, `needs_domain_invariants`, `external_research_tier`, `grill_mode`, `recommended_granularity`, `activate_domain_invariants` e `confirm_before_external_spend`, além do subcomando `grill-check` (`run_grill_check()`), ambos com fallback offline 100% stdlib, `--human` em pt-BR e validados em `LIVE_API` (`SPEC_READY`, `510.8 ms`, `94.7%–99.4%` conf).
- [x] `RF-03` (`W7-02`, `clearer-engineering-harness` @ `6bae1a8`): `skills/clearer-grill/SKILL.md` (`101` linhas `<= 170`), frontmatter `agentskills.io` aprovado em `test_content_schema.py` (`0` warnings), binding multi-host de 3 níveis, contrato `docs/specs/` e slot `EXTERNAL_VERIFY`; rotas atualizadas em `clearer` e `clearer-feature`; `78/78 run-all-tests.sh`, `5/5 evals/run.sh`, `+0 B` em `rules/`.
- [x] `RF-04` (`W7-03`, `antigravity-harness-enhancements` @ `5bc31db`): `proposals/PROP-008-clearer-grill-decisions-and-research.md` (`67 L`), `skills/ceh-research-bridge/SKILL.md` (`84 L`, `agentskills.io`, Escada de Custo 0–3 + Credit-Refund Loop + anti-colisão `/browser`) e registro `W7-GRILL-01` + 4 skills `ACTIVE_3P` em `EXPERIENCE.md`, com `rules/guardrails-safety.md` intacto em `988 B` (`+0 B always_on`), `35 passed / 136 subtests` e `drift-check.sh PASS 9/9`.
- [x] `RF-05` (`W7-04`, `benchmark-antigravity` @ `c21f38d`): `scripts/probe/grill_parity_eval.py` (corpus held-out imutável de `9` cenários: `3 MEDIUM`, `3 HIGH`, `3 ADVERSARIAL`), avaliador determinístico `M1–M6` integrando `ceh_decisions.run_grill_check` via subprocesso hermético, `probe grill-parity` em `cli.py` (`deterministic` USD `0,0000` + `live` *fail-closed*) e `test_grill_parity_eval.py`; `61 passed`, `probe parity PASS`, smoke ao vivo `9/9` (`HOLD_SHADOW_DUAL` para as 4 ferramentas, `0` paths hardcoded).

### FLEXIBLE (Autonomia do Implementador)
- Nomes internos de funções auxiliares de heurística no `_deterministic_fallback_evaluator` em `ceh_decisions.py`.
- Organização interna dos módulos do avaliador `M1–M6` em `benchmark-antigravity`.
- Texto exato dos exemplos ilustrativos dentro de `clearer-grill/SKILL.md`, desde que respeite o teto `<= 170` linhas e os contratos `RIGID`.

### FORA DE ESCOPO (Whitelist Negativa)
- **NÃO** acoplar o Core ou a Onda 7 ao projeto `loop-enginner` (`*.phases.md` adiado para avaliação em `CAND-LOOP-01`).
- **NÃO** criar subcomando separado `research-route` em `ceh_decisions.py` nesta onda.
- **NÃO** criar novo subagente dedicado para `clarifier` (reutilizar `ceh-architect` ou `ceh-reviewer`).
- **NÃO** remover ou desabilitar `bc-plan`, `scope-guard`, `ddd-deep-domain` ou `brainstorming` antes da aprovação `6/6` em `W7-04` + `>= 3` ciclos reais.
- **NÃO** adicionar nenhuma regra `always_on` (`+0 B` estrito em `always_on`).
- **NÃO** escrever ou editar qualquer arquivo dentro de `.ceh/` ou realizar push direto na `main`.

### INVARIANTS (Regras Hard Invioláveis)
- `INV-01`: `always_on` combinado nunca ultrapassa `22.000 B` e o delta da Onda 7 é estritamente `+0 B`.
- `INV-02`: O Core (`clearer-engineering-harness`) permanece 100% operacional offline/air-gapped sem chave de API e sem MCP Firecrawl instalado.
- `INV-03`: Toda decisão `ceh_decisions.py` com `confidence < 0.75` escala incerteza deterministicamente (Invariante 7 — nunca adivinha).
- `INV-04`: Nenhuma ferramenta 3rd-party é aposentada sem prova numérica `6/6` (`M1–M6`) documentada em `EXPERIENCE.md` com gatilho de reversão.

---

## 4. Fechamento Pós-Entrega & Lições Aprendidas

- **Status Consolidado da Onda 7 (`4/4` Repositórios Auditados com Evidência `OBSERVED`):**
  - **`W7-01` (`antigravity_world`):** branch `feat/onda-7-clearer-grill-governance` (`31/31 unittest OK`, `drift-check.sh PASS 9/9`, `always_on = 5.466 / 22.000 B` / `+0 B`).
  - **`W7-02` (`clearer-engineering-harness`):** branch `feat/onda-7-clearer-grill @ 6bae1a8` (`5` arquivos da whitelist, `0` alterações em `rules/`, `clearer-grill/SKILL.md` com `101 L`, `31/31 unittest`, `78/78 run-all-tests.sh`, `5/5 evals/run.sh`, dogfooding `LIVE_API grill-check` sobre este spec retornando `SPEC_READY` em `510.8 ms` com `94.7%–99.4%` de confiança).
  - **`W7-03` (`antigravity-harness-enhancements`):** branch `feat/onda-7-clearer-grill-bridge @ 5bc31db` (`3` arquivos da whitelist, `rules/guardrails-safety.md = 988 B`, `skills/ceh-research-bridge/SKILL.md` com `84 L`, `35 passed / 136 subtests`, `drift-check.sh PASS 9/9`).
  - **`W7-04` (`benchmark-antigravity`):** branch `feat/onda-7-probe-grill-parity @ c21f38d` (`4` arquivos da whitelist, `0` paths hardcoded, `61 passed`, `probe parity PASS`, smoke ao vivo `uv run probe grill-parity --mode deterministic` com custo `USD 0,0000` retornando `6/6` em `HOLD_SHADOW_DUAL` por exigir `>= 3` ciclos reais conforme `ADR-004`).
- **Desvios da Zero-Decision Rule:** Nenhum (`0` arquivos fora das whitelists; `0` alterações em blacklists nos 4 repositórios).
- **Acertos da Entrevista & Arquitetura:**
  1. Inspeção ao vivo de `G9/AL1` evitou adotar `.ceh/specs/` (que quebraria no primeiro uso real);
  2. Auditoria Ponytail cortou `research-route` como subcomando separado antes de escrever 1 linha de código;
  3. Separação disciplinada do `loop-enginner` para backlog dedicado (`CAND-LOOP-01`) evitou acoplamento prematuro com projeto em desenvolvimento ativo;
  4. Handoffs cirúrgicos padronizados (10 seções, enums literais, whitelist/blacklist) permitiram execução zero-retrabalho entre 4 sessões isoladas por `CEH WORKSPACE CONFINEMENT`.
- **Atritos / Ajustes Descobertos na Implementação (`W7-02`):**
  1. Matching de palavras-chave no fallback offline de `ceh_decisions.py` exigiu *word boundaries* (`\b`) porque a substring `"porta"` casava dentro de `"exportação"`;
  2. Scanner de segredos em `diff-audit.sh` disparou falso positivo em string fictícia longa de `api_key` em teste mock (corrigido usando string curta de teste);
  3. Hook `G9/AL1` também inspeciona texto de mensagem de commit contendo o literal do diretório de certificados — mensagens de commit devem referenciar a política (`G9/AL1`) sem citar o path protegido.
- **Lições Candidatas para `learned-lesson` (`dev-memory`):**
  1. *Fallback léxico em `ceh_decisions.py` deve usar `\b` (word boundaries) para evitar falsos positivos por substring em português.*
  2. *Specs versionáveis no CEH devem residir em `docs/specs/` (nunca em diretório protegido por `G9/AL1`), ganhando prova `SUPPORTED` nativa no `evidence-report.sh`.*
