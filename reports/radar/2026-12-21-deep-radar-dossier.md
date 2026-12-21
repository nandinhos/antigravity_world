# Dossiê Radar Aprofundado — Evolução do Harness & Motor de Busca

- **Data:** `2026-12-21`
- **Escopo:** Camada **Radar / Pesquisa** (`reports/radar/` — **NÃO Core**). Zero alteração em `clearer-engineering-harness` ou em `always_on`.
- **Origem das evidências:** Firecrawl MCP (`search` `lane: "instant"`, `scrape` de `changelog.md`, `alexandria_library_read`), `gemini-api-docs` MCP e leitura local de `antigravity_world`.
- **Nota de confinamento:** salvo como artefato desta conversa porque `/home/nandodev/projects/antigravity_world` não está definido como workspace ativo (`CEH WORKSPACE CONFINEMENT` respeitado).

---

## 1. Telemetria Firecrawl desta Execução

- **Saldo inicial (`firecrawl_credit_usage`):** `1.000` / `1.000` créditos (`planCredits: 1000`, ciclo `21/12/2026 → 21/01/2027`).
- **Feedbacks elegíveis enviados na janela:** `3` feedbacks de `search` (`+1` crédito cada) + `1` feedback `alexandria` (`+1` crédito).
- **Custo Alexandria (`agentskills-io` + `github-com`):** `6` créditos (`creditsCost: 6`).
- **Gatilho negativo respeitado:** nenhuma página interativa, autenticada ou protegida por CAPTCHA foi acessada via Firecrawl (conforme `firecrawl-ingestion-plan.md`).

---

## 2. Delta Oficial Google Antigravity (`OBSERVED`)

- **App `v2.42.0` (`2026-12-17`) + Gemini Helium (`2026-12-18`):**
  - Nenhum lançamento público novo após `2026-12-18` no topo de `antigravity.google/docs/changelog.md`.
  - 16 novos plugins parceiros no Marketplace (incl. `Graphify`, `Braintrust`, `Algolia DocSearch`).
  - Plugin **Gemini API** atualizado com `Gemini Decision 2`, `Lyria 4` e `Gemini Transcribe 1`.
  - Segurança nativa: badge `Needs review` e confirmação explícita de comandos de hook ao reativar plugins pausados; correção contra sobrescrita de `mcp_config.json` ilegível.
- **CLI:** topo público do `changelog.md` em `v1.5.30` (`2026-12-12`), destacando indicador `ctx 42%` alinhado ao teto de *auto-compaction* e fallback de Python embutido para MCPs oficiais. Localmente, `agy 1.6.1` já foi registrado na Onda 5.
- **SDK `v0.1.24` (`2026-11-16`):** `DEFAULT_MODEL = "gemini-4-hydrogen"`, mapeamento `ThinkingLevel.EXTRA_HIGH -> "xhigh"`, KV prefix caching multi-turn no `LiteRTAgentConfig` e parsing de `Retry-After`.

---

## 3. Diagnóstico `ROUTE-03` (`Gemini Decision 2` — Schema Oficial)

No `10-plano-cirurgico-onda5.md`, foi registrado alerta porque `ROUTE-03` caiu para `confidence: 0.5384` no `v2`.

- **Contrato oficial `NoulAnswer` (`gemini-api-docs`, `OBSERVED`):**
  - `noul`: probabilidade calibrada `P(true)` em `[0.01, 0.99]`.
  - `confidence`: **`max(noul, 1 - noul)`** para `NoulAnswer` (`p_max` para `ChoiceAnswer` e `ScoreAnswer`).
- **Conclusão:** `0.5384` significa que a pergunta ficou genuinamente próxima de `50/50` (`~54/46`). A regra `confidence < 0.75 -> UNCERTAIN/HIGH` em `radar-check.py` está matematicamente correta. Ação recomendada: revisar apenas se o texto de `ROUTE-03` é binário sem sobreposição.

---

## 4. Validação Prática de Alexandria (`alexandria_library_read`)

| Provedor / Capacidade | Alvo | Status | Achado `OBSERVED` |
| :--- | :--- | :--- | :--- |
| `agentskills-io/developer-docs/search_docs` | `SKILL.md progressive disclosure size limit` | `200 OK` (5 registros, score `0.9919`) | A especificação oficial recomenda **`SKILL.md` < 500 linhas e < 5.000 tokens** (mais estrito que o check `[8/9]` de `800 L / 46.080 B`). |
| `github-com/repositories/latest_release` | `google-antigravity/antigravity-sdk-python` | `200 OK` (`found: false`) | Sem release pública não-*prerelease* publicada no endpoint `/releases/latest` do GitHub. |

**Implicação prática para `antigravity_world`:**
- No check `[8/9]` (`skill_md_limits` em `drift-check.sh`), considerar faixa informativa adicional para a recomendação upstream de **500 linhas / ~5.000 tokens** (sem quebrar o gate atual de `800 L`), especialmente para `graphify/SKILL.md` (`623 L`).
- Para monitorar releases do SDK Python, combinar `/releases` (incluindo *prereleases*) ou `changelog.md`, já que `/releases/latest` retorna `found: false`.

---

## 5. Subsídios Externos para Evolução do Harness & Radar

1. **Avaliação baseada em estado (`τ-bench` / `Proxy State`, arXiv `2406.12045`, `2602.16246`):**
   - `pass^k` degrada rápido mesmo com `pass@1` alto (`90%` em `pass@1` cai para `57%` em `k=8`). Recomenda evoluir o `benchmark-antigravity` com métricas de estabilidade multi-run (`k >= 3`).
2. **Efeito Scaffold (*The Scaffold Effect*, arXiv `2607.22585`):**
   - Estudo controlado (300 runs) mostrou até **40x de variação em tokens por tarefa**, com diferença de apenas `0–8 pp` em acerto — corroborando diretamente a prioridade da Onda 5 (`W5-HELIUM-01`: `-70,1%` de tokens totais no bundle verboso).
3. **KV-cache stability e compressão reversível (Canon / Manus):**
   - Evitar mutação dinâmica de ferramentas no meio da sessão; preferir prefixo estável, *tool-result clearing* e ponteiros (path/URL) em vez de colar corpos extensos.
4. **Decision-Time Guidance (Replit):**
   - Injetar micro-regras curtas apenas no ponto de decisão via classificador leve em vez de inflar `always_on` — alinhado ao uso de `gemini-decision-2` no pré-gate do `radar-check.py`.

---

## 6. Linhas sugeridas para `RESEARCH-SOURCES.md` (quando abrir o workspace `antigravity_world`)

```markdown
| **Agent Skills Specification** | [`agentskills.io/specification`](https://agentskills.io/specification#progressive-disclosure) | Padrão upstream de *progressive disclosure* para `SKILL.md` (`< 500 linhas` e `< 5.000 tokens` recomendados); referência para calibração do Check `[8/9]` |
| **Referências Canônicas de Evals & Harness** | [`τ-bench` (arXiv `2406.12045`)](https://arxiv.org/abs/2406.12045) · [`The Scaffold Effect` (arXiv `2607.22585`)](https://arxiv.org/abs/2607.22585) | Metodologia de estabilidade multi-run (`pass^k`) e impacto de custo/tokens por scaffold no `benchmark-antigravity` |
```
