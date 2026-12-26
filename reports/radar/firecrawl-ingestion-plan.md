# Plano Isolado de Ingestão Firecrawl (Camada Radar — NÃO Core)

- **Data:** `2026-12-21`
- **Escopo:** Somente camada **Radar / Pesquisa** (`reports/radar/` e `references/`). **Proibido** acoplar no Core (`clearer-engineering-harness`) ou em hooks `PreToolUse` / `always_on`.
- **Status:** `PLANEJADO (ISOLADO)` — zero dependência nova instalada no runtime.

## 1. Objetivo
Permitir raspagem em lote de páginas de documentação oficial (ex.: release notes, blogs técnicos e specs externas sem espelho `.md`) convertendo-as em **Markdown limpo** para alimentar:
1. `reports/radar/` (entradas novas e triagem do `radar-check.py`);
2. `references/` (dossiês de pesquisa em `benchmark-antigravity` ou docs auxiliares).

## 2. Ordem Obrigatória de Custo & Modos de Operação (`v2`)
1. **Preferência 1 — Espelhos `.md` nativos (`stdlib`, 0 crédito):** `antigravity.google/docs/*.md` e `llms.txt` via `radar-check.py`. **Proibido** gastar `firecrawl_scrape` nestas URLs salvo debug explícito de cache.
2. **Preferência 2 — Feeds públicos gratuitos (`stdlib`, 0 crédito):** `antigravity.google/api/releases.json`, `antigravity.google/blog/rss.xml` e `github.com/google-antigravity/antigravity-sdk-python/releases.atom` (com flag `--skip-feeds` se necessário).
3. **Preferência 3 — Camada Firecrawl / Alexandria (explícito, sob demanda):** apenas fontes sem endpoint `.md`/RSS/Atom confiável (ex.: `aistudio.google.com/docs/changelog`), busca técnica (`categories: ["developer"]`) como contraprova e `blog-google` fallback/`get_post`. Grava envelope em `reports/radar/external/YYYY-MM-DD-external.json` e alimenta `radar-check.py --external-feed <arq>`.
4. **Preferência 4 — `/browser` ou `chrome-devtools`:** somente UI autenticada, interação visual, depuração de layout ou verificação manual do Desktop App.

## 2.1 Contrato do Envelope Externo (`--external-feed`)
- `schema_version: 1`, `collected_at`, `collector`, `credits` (`start`, `end`, `feedback_refunded`), `sources[]`.
- Cada item em `sources[]` exige `source_id`, `url`, `method`, `status` (`OK | EMPTY_SUSPECT | ERROR | SKIPPED`), `latest_marker`, `items[]` e `verification_note`.
- **Anti-falso-vazio (invariante):** se `status == "OK"` mas `items == []` (sem contraprova explícita ou havendo `external_markers[source_id]` no baseline), `radar-check.py` promove automaticamente para `EMPTY_SUSPECT`, emite finding `MEDIA` (`FONTE_EXTERNA_SUSPEITA`) e **não** sobrescreve o marcador anterior em `.ceh/radar-baseline.json`.
- **Zero segredos:** proibido gravar tokens, API keys ou headers no envelope JSON.

## 3. Gatilho Negativo Obrigatório (Anti-Colisão com `/browser`)
Para evitar colisão com o subagente interativo `/browser` (e com a skill `chrome-devtools`):
- **QUANDO USAR Firecrawl (camada Radar):** extração estática/em lote de páginas públicas sem espelho `.md`/RSS/Atom, ou busca técnica de contraprova.
- **QUANDO NÃO USAR Firecrawl (usar `/browser` ou `chrome-devtools`):**
  - Páginas que exigem login/sessão autenticada, cliques, preenchimento de formulários ou interação visual;
  - Depuração de UI, CSS, LCP, cookies, acessibilidade ou fluxos E2E em `localhost`;
  - Páginas protegidas por CAPTCHA ou desafios anti-bot (nunca contornar; parar e reportar ao usuário).

## 4. Invariante de Retry, Timeout & Custo (T5)
- Qualquer coleta impõe **`max_retries=1`** (1 tentativa inicial + 1 retry dirigido; falha persistente registra erro e escala ao humano).
- Timeout explícito por requisição (`<= 30s` Firecrawl, `<= 6s` feeds stdlib) e aviso explícito antes de rodadas que ultrapassem `25` créditos estimados.

## 5. Aprendizados Operacionais (`OBSERVED` — `2026-12-21` e `2026-12-25`)
- **Monitoramento de releases do SDK (`2026-12-25`):** `github-com/repositories/latest_release` retornou `found: false` (`21/12`) e `github-com/repositories/releases` retornou `count: 0` com HTTP `200` (`25/12`) mesmo existindo `v0.1.24`..`v0.1.14`. Usar **`releases.atom` oficial** via stdlib (`HTTP 200`, `10` entries) e manter `firecrawl_search` (`categories: ["developer"]`) apenas como contraprova.
- **Feeds oficiais gratuitos em `antigravity.google` (`2026-12-25`):** `api/releases.json` (`HTTP 200`, `schemaVersion: 1`, inclui `contentHash` e `latest.models`) e `blog/rss.xml` (`HTTP 200`, `45` itens) passaram a ser consumidos nativamente em `radar-check.py`.
- **Janelas e campos de feedback Firecrawl (recuperação de créditos):**
  - `firecrawl_feedback` (`endpoint: "search"`): janela `~2 min`, obrigatório `jobId` e `rating` (`valuableResults` como `[{source, position}]`).
  - `firecrawl_feedback` (`endpoint: "scrape"`): **obrigatório campo `note`** (ou outro sinal substantivo); ausência retorna `400 INVALID_BODY` (`retryable: false`).
  - `firecrawl_feedback` (`endpoint: "alexandria"`): janela `20 min`, sem `jobId`, obrigatório `requestedWebsite`, `objective`, `rationale`, `rating` (teto padrão: `10/dia por site`, `100/dia por time`). `providerFeedback[].issue` aceita `missing_provider | insufficient_coverage | provider_unavailable | other`.
- **Triagem `decisions.json` v2:** suporta `implemented | monitoring | discarded` (retrocompatível com v1). Flags `--check-triage` (informativa) e `--strict-triage` (`exit 2` se houver pendências) em `radar-check.py`.
- **Uso opcional de `firecrawl_monitor_*`:** avaliar apenas fora do caminho crítico de sessão e com aprovação explícita (zero cron/daemon acoplado ao Core).
- **Calibração `NoulAnswer` (`ROUTE-03` / `Gemini Decision 2`):** `confidence = max(noul, 1 - noul)` no contrato oficial da Decisions API (`gemini-api-docs`). Portanto, `confidence: 0.5384` reflete incerteza calibrada legítima (`~54/46`), não bug de escala; manter o limiar `confidence < 0.75 -> UNCERTAIN/HIGH` em `scripts/radar-check.py`.
