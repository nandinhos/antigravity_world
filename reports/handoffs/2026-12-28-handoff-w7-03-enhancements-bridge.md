# HANDOFF — W7-03 Enhancements `PROP-008`, Research Bridge & `EXPERIENCE.md` — 2026-12-28 00:30

**Destinatário:** Agente de Execução (Antigravity IDE / CLI ou Claude Code) no workspace `/home/nandodev/projects/antigravity-harness-enhancements`
**Gerado por:** Antigravity (`antigravity_world` — Sessão Governança Onda 7 `W7-01`)
**Projeto:** `antigravity-harness-enhancements` (Camada 3rd-Party / *Propose*)
**Ordem na Onda 7:** **2º repositório de implementação** (`W7-01` ✅ → `W7-02` → **`W7-03` [ESTE]** → `W7-04`)

---

## 1. Estado
- **Status:** **Liberado para execução imediata** (`W7-01` e `W7-02` concluídas e auditadas com evidência `OBSERVED`)
- **Última atividade:** `W7-02` concluída e auditada no Core (`clearer-engineering-harness`, branch `feat/onda-7-clearer-grill @ 6bae1a8`, `31/31 unittest`, `78/78 run-all-tests.sh`, `5/5 evals/run.sh`, `LIVE_API grill-check SPEC_READY` em `510.8 ms`, `+0 B` em `rules/`)
- **Commits `OBSERVED`:**
  - `clearer-engineering-harness` (`feat/onda-7-clearer-grill`): `6bae1a8` (`feat (grill): adicionar skill clearer-grill e evoluir ceh-decide` — 5 arquivos, `+836/-12`, `clearer-grill/SKILL.md` `101` linhas)
  - `antigravity-harness-enhancements` (`dev`): `82a8e3a` (`Merge pull request #18 from nandinhos/feat/onda-6-prop-007-helium-subagents`)
  - `antigravity_world` (`feat/onda-7-clearer-grill-governance`): `40ec75c` (`docs (handoff): criar handoffs cirurgicos da Onda 7 para W7-02, W7-03 e W7-04`)
- **Referências normativas a ler antes de editar:**
  - `/home/nandodev/projects/antigravity_world/11-plano-integracao-clearer-grill.md` (v2.2, especialmente §2.4 e §2.6)
  - `/home/nandodev/projects/antigravity_world/ADRs/ADR-004-native-replacement-parity-gate.md`
  - `/home/nandodev/projects/antigravity_world/reports/radar/firecrawl-ingestion-plan.md` (§2, §3, §4 e §5)
  - `/home/nandodev/.gemini/config/plugins/firecrawl/skills/firecrawl/references/feedback.md`
  - `proposals/TEMPLATE.md` e `EXPERIENCE.md` (neste repositório)

---

## 2. Tarefa

Derivar a branch `feat/onda-7-clearer-grill-bridge` a partir de `dev` (`82a8e3a`) e implementar a entrega **`RF-04`** (3 artefatos limpos, **zero** impacto em `rules/guardrails-safety.md` e `always_on`):

### Entrega 1 — `proposals/PROP-008-clearer-grill-decisions-and-research.md`
Seguir exatamente o formato de `proposals/TEMPLATE.md`:
- **Componente(s) *Harness²*:** `planning` / `verification`
- **Escopo:** híbrido explícito — `clearer-grill` + `ceh-decide` são *invariant* (promovidos no Core `W7-02`), enquanto a ponte operacional Firecrawl + Credit-Refund Loop é *domain-specific* (permanece em `enhancements`, fora do Core $H_0$).
- **Hipótese mensurável:** `clearer-grill` + `ceh-decide` (`route` enriquecido + `grill-check`) iguala ou supera (`6/6` em `M1–M6` de `ADR-004`) as 4 skills externas (`brainstorming`, `scope-guard`, `bc-plan`, `ddd-deep-domain`) reduzindo tokens de `Customizations` e planejamento (`<= 0.90 × H_legacy`) com `+0 B` em `always_on`.
- **Plano de Probe:** referenciar `W7-04` em `benchmark-antigravity` (corpus held-out de `9` cenários + avaliador `M1–M6`).
- **Rollback & Gatilho de revisão:** manter as 4 skills externas intactas (`ACTIVE_3P`) até aprovação `6/6` + `>= 3` ciclos reais; reavaliar caso o Google Antigravity torne `/grill-me` invocável por agente ou introduza busca web integral nativa.

### Entrega 2 — Ponte Opcional de Pesquisa Externa (`skills/ceh-research-bridge/SKILL.md`)
Criar a micro-skill operacional opcional fora do Core (`<= 130` linhas, seguindo o padrão já existente em `skills/sync-telemetry/SKILL.md` + conformidade estrita `agentskills.io`):
- **Frontmatter obrigatório:** `name: ceh-research-bridge`, `description` concisa, `compatibility` string `<= 500` chars, `metadata.version: "1.0.0"`, **sem** `version` no top-level.
- **Conteúdo cirúrgico (4 blocos):**
  1. **Escada de Custo (0 Crédito Primeiro):**
     - Degrau 0 (`0` crédito): repositório (`grep`/`graphify`) + `docs/specs/` + `dev-memory`;
     - Degrau 1 (`0` crédito): MCPs especialistas (`gemini-api-docs`, `Context7`) + espelhos `.md` / RSS / Atom oficiais via stdlib;
     - Degrau 2 (`0` crédito Firecrawl): `search_web` nativo;
     - Degrau 3 (Firecrawl): acionado **apenas** por pedido explícito do usuário ou quando `ceh-decide route` retornar `recommended_research_tier == "DEEP_EXTERNAL"` com `confirm_before_external_spend == False` (se `True`, confirmar antes com o usuário!).
  2. **Gatilho Negativo Hard (Anti-Colisão com `/browser`):**
     - Se `recommended_research_tier == "BROWSER_UI"`, ou se envolver login/autenticação, cliques, formulários, `localhost`, inspeção visual/CSS/LCP ou CAPTCHA → **proibir Firecrawl** e rotear para `/browser` ou `chrome-devtools`.
  3. **Degradação Graciosa & Teto de Custo:**
     - Se tools `firecrawl_*` não estiverem expostas/autenticadas na sessão → degradar para `search_web` emitindo `FIRECRAWL_UNAVAILABLE (fallback: search_web)`;
     - Impor `max_retries=1` (somente quando `retryable: true`), timeout `<= 30s` e confirmação humana obrigatória antes de rodadas estimadas em `> 25` créditos.
  4. **Contrato Inviolável de Recuperação de Créditos (*Credit-Refund Loop*):**
     - `firecrawl_search` → disparar `firecrawl_search_feedback` em **`<= 2 min`** passando `searchId` (= `id` retornado), `rating` e campos obrigatórios (`good` → `valuableSources`; `partial` → `valuableSources` ou `missingContent`; `bad` → `missingContent` ou `querySuggestions`); pular buscas sem `id` (ex.: papers).
     - `firecrawl_scrape` / `parse` / `map` → disparar `firecrawl_feedback` em **`<= 2 min`** passando `endpoint`, `jobId` (`metadata.scrapeId` / `data.metadata.scrapeId` / `id`) e **`note` substantiva obrigatória** (sem `note` retorna `400 INVALID_BODY`, `retryable: false`).
     - Alexandria (`alexandria_library_*`) → disparar `firecrawl_feedback` (`endpoint: "alexandria"`, sem `jobId`) em **`<= 20 min`** com `requestedWebsite`, `objective`, `rationale`, `rating` (teto: `10/dia por site`, `100/dia por time`).
     - Se `TEAM_OPTED_OUT` ou ferramenta ausente → pular sem workaround; nunca incluir segredos nem HTML/texto bruto raspado nos campos de feedback; registrar `spent / feedback_sent / refunded` + URLs no bloco de Evidência Externa de `docs/specs/<YYYY-MM-DD>-<slug>.md`.

### Entrega 3 — Atualização de `EXPERIENCE.md`
- Adicionar entrada **`W7-GRILL-01`** na Matriz Resumo e na seção de Onda 7 (`Status: PROPOSTO (PILOTO)`), vinculando `PROP-008`, o commit real de `W7-02` no Core (`clearer-engineering-harness`, branch `feat/onda-7-clearer-grill @ 6bae1a8`, `78/78 PASS`, `5/5 evals`, `LIVE_API grill-check SPEC_READY`) e a tabela de rastreamento `ADR-004` das 4 ferramentas externas em status **`ACTIVE_3P`**:
  - `brainstorming` (`~/.agents/skills/brainstorming`)
  - `scope-guard` (`~/.agents/skills/scope-guard`)
  - `bc-plan` (`~/.gemini/config/skills/bc-plan` — com ressalva de pipelines `PHASES.md` / `CAND-LOOP-01`)
  - `ddd-deep-domain` (`~/.gemini/config/skills/ddd-deep-domain`)
- Registrar em todas elas os critérios objetivos `M1–M6` (`6/6` + `>= 3` ciclos reais) e gatilho de reversão antes de qualquer transição `ACTIVE_3P → SHADOW_DUAL → RETIRED_BY_NATIVE`.

---

## 3. Constraints Obrigatórios
- **Runtime / Testes:** `uv run pytest -q` (Python `>= 3.10`, `dependencies = []`).
- **Validação adicional:** `stat -c '%s' rules/guardrails-safety.md` (deve permanecer exatamente **`988` bytes**) + `bash /home/nandodev/projects/antigravity_world/scripts/drift-check.sh` (`PASS 9/9`).
- **Padrão de commits:** Português do Brasil, `<prefixo> (<escopo>): <descrição <= 72 chars>` + corpo em bullets; sem emojis nem `Co-Authored-By`.
- **NUNCA fazer:**
  - Nunca alterar `rules/guardrails-safety.md` ou `rules/macos-symlink-resolution.md` (`+0 B` estrito em `always_on`);
  - Nunca acoplar Firecrawl em `hooks/hooks_dispatcher.py` ou em qualquer hook `PreToolUse`;
  - Nunca alterar `bootstrap-workstation.sh` para instalar automaticamente `ceh-research-bridge` sem aprovação explícita (evitar alterar `customizations_block` em runtime sem consentimento — documentar o symlink/habilitação como opt-in);
  - Nunca arquivar ou deletar `brainstorming`, `scope-guard`, `bc-plan` ou `ddd-deep-domain` nesta etapa;
  - Nunca tocar na branch `dev-security-opt-01-p01` nem em `telemetry/runs/`.

---

## 4. Enums e Tipos Válidos (Copiados Literalmente das Fontes `OBSERVED`)

De `ADR-004-native-replacement-parity-gate.md`:
- Estados de ciclo de vida 3rd-party: `ACTIVE_3P | SHADOW_DUAL | RETIRED_BY_NATIVE`
- Métricas obrigatórias: `M1 | M2 | M3 | M4 | M5 | M6` (critério binário `6/6`)

De `ceh_decisions.py` (`W7-02`):
- `recommended_research_tier`: `"LOCAL_ONLY" | "NATIVE_FREE" | "DEEP_EXTERNAL" | "BROWSER_UI"`
- `confirm_before_external_spend`: `bool`

De `~/.gemini/config/plugins/firecrawl/skills/firecrawl/references/feedback.md` e `firecrawl-ingestion-plan.md §5`:
- Tools: `firecrawl_search_feedback`, `firecrawl_feedback`, `firecrawl_credit_usage`
- Endpoints de `firecrawl_feedback`: `"scrape" | "parse" | "map" | "alexandria"`
- `rating`: `"good" | "partial" | "bad"`
- `providerFeedback[].issue` (Alexandria): `"missing_provider" | "insufficient_coverage" | "provider_unavailable" | "other"`
- Erro de opt-out: `feedbackErrorCode: "TEAM_OPTED_OUT"`
- Erro de janela expirada: `"FEEDBACK_WINDOW_EXPIRED"`
- Erro sem `note` em scrape: `400 INVALID_BODY` (`retryable: false`)

---

## 5. Arquivos Permitidos (Whitelist)
- `proposals/PROP-008-clearer-grill-decisions-and-research.md` (criar)
- `skills/ceh-research-bridge/SKILL.md` (criar)
- `EXPERIENCE.md` (editar — adicionar entrada `W7-GRILL-01` e tabela `ACTIVE_3P`)

---

## 6. Arquivos Proibidos (Blacklist)
- `rules/guardrails-safety.md` e `rules/macos-symlink-resolution.md`
- `hooks/hooks_dispatcher.py`, `hooks/context_mode_advisory_router.py`, `hooks/scoped_execution_guard.py`
- `bootstrap-workstation.sh`
- `telemetry/*`
- `.ceh/*`
- Qualquer arquivo fora de `/home/nandodev/projects/antigravity-harness-enhancements`

---

## 7. Critério de DONE
- [ ] Branch `feat/onda-7-clearer-grill-bridge` criada a partir de `dev` (`82a8e3a`)
- [ ] `proposals/PROP-008-clearer-grill-decisions-and-research.md` completo no schema de `proposals/TEMPLATE.md`
- [ ] `skills/ceh-research-bridge/SKILL.md` criado (`<= 130` linhas, frontmatter `agentskills.io` sem `version` top-level e `compatibility` string `<= 500` chars)
- [ ] `EXPERIENCE.md` atualizado com `W7-GRILL-01` e tabela `ACTIVE_3P` das 4 skills + critérios `M1–M6` (sem inventar métricas ainda não medidas — marcar Probe como `PENDENTE W7-04`)
- [ ] `rules/guardrails-safety.md` intacto em `988` bytes (`git diff -- rules/` vazio)
- [ ] `uv run pytest -q` → `exit 0` (`100% PASS`)
- [ ] `bash /home/nandodev/projects/antigravity_world/scripts/drift-check.sh` → `PASS 9/9` (`always_on = 5.466 / 22.000 B`)
- [ ] Commit limpo em pt-BR (sem emojis/co-author) e `git status --porcelain` vazio; sem `git push` automático

---

## 8. Decisões Já Tomadas (NÃO Redecidir)
1. **Firecrawl fica em `enhancements` / Radar, nunca no Core ($H_0$).**
2. **Sem subcomando `research-route`:** a bridge consome `recommended_research_tier` e `confirm_before_external_spend` emitidos pelo `ceh-decide route`.
3. **Sem integração `loop-enginner`:** movido para backlog `CAND-LOOP-01`; `bc-plan` mantém ressalva explícita quanto a `PHASES.md`.
4. **Honestidade epistêmica em `EXPERIENCE.md`:** não preencher resultados numéricos de `M1–M6` antes do `W7-04` rodar; marcar explicitamente como `PENDENTE (W7-04)`.

---

## 9. Anti-Patterns a Evitar
- **Omitir o campo `note` no protocolo de `firecrawl_feedback` (`scrape`):** gera `400 INVALID_BODY` (`OBSERVED` em `2026-12-25`).
- **Tocar em `hooks_dispatcher.py`:** desnecessário — a ponte é declarativa (skill opt-in + proposta), zero overhead em `PreToolUse`.
- **Inserir `version:` no top-level do frontmatter de `SKILL.md`:** gera warning no Check `[8/9]` de `drift-check.sh`.

---

## 10. Próximos Passos
1. Conferir `git status` limpo em `dev` (`82a8e3a`) e criar `git checkout -b feat/onda-7-clearer-grill-bridge dev`.
2. Ler `proposals/TEMPLATE.md`, `proposals/PROP-007-helium-subagents-orchestrator.md` (referência de estilo), `skills/sync-telemetry/SKILL.md` e o final de `EXPERIENCE.md`.
3. Criar `PROP-008`, `skills/ceh-research-bridge/SKILL.md` e atualizar `EXPERIENCE.md`.
4. Executar `uv run pytest -q`, confirmar `stat -c '%s' rules/guardrails-safety.md == 988` e rodar `drift-check.sh`.
5. Commitar na branch `feat/onda-7-clearer-grill-bridge` e entregar o hash do commit para encerrar o pré-requisito de `W7-04`.
