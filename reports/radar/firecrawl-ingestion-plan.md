# Plano Isolado de Ingestão Firecrawl (Camada Radar — NÃO Core)

- **Data:** `2026-12-21`
- **Escopo:** Somente camada **Radar / Pesquisa** (`reports/radar/` e `references/`). **Proibido** acoplar no Core (`clearer-engineering-harness`) ou em hooks `PreToolUse` / `always_on`.
- **Status:** `PLANEJADO (ISOLADO)` — zero dependência nova instalada no runtime.

## 1. Objetivo
Permitir raspagem em lote de páginas de documentação oficial (ex.: release notes, blogs técnicos e specs externas sem espelho `.md`) convertendo-as em **Markdown limpo** para alimentar:
1. `reports/radar/` (entradas novas e triagem do `radar-check.py`);
2. `references/` (dossiês de pesquisa em `benchmark-antigravity` ou docs auxiliares).

## 2. Modos de Operação
- **Preferência 1 (zero dependência externa):** espelhos nativos `.md` de `antigravity.google/docs/*.md` e `llms.txt` via `radar-check.py` (`urllib` stdlib).
- **Preferência 2 (batch sem espelho `.md`):** Firecrawl (instância local self-hosted ou API nuvem via variável de ambiente — nunca credencial em arquivo/repo) gerando arquivos `.md` sob demanda fora do caminho crítico de sessão.

## 3. Gatilho Negativo Obrigatório (Anti-Colisão com `/browser`)
Para evitar colisão com o subagente interativo `/browser` (e com a skill `chrome-devtools`):
- **QUANDO USAR Firecrawl (camada Radar):** extração estática/em lote de ≥ 2 URLs públicas de documentação ou artigos técnicos para Markdown limpo.
- **QUANDO NÃO USAR Firecrawl (usar `/browser` ou `chrome-devtools`):**
  - Páginas que exigem login/sessão autenticada, cliques, preenchimento de formulários ou interação visual;
  - Depuração de UI, CSS, LCP, cookies, acessibilidade ou fluxos E2E em `localhost`;
  - Páginas protegidas por CAPTCHA ou desafios anti-bot (nunca contornar; parar e reportar ao usuário).

## 4. Invariante de Retry & Custo (T5)
- Qualquer script de ingestão em lote deve impor **`max_retries=1`** (1 tentativa inicial + 1 retry dirigido com o erro real; falha persistente registra erro e escala ao humano), evitando loops que drenam cota.
- Timeout explícito por requisição (`<= 30s`) e descarte seguro de HTML/scripts ao salvar Markdown.

## 5. Aprendizados Operacionais (`OBSERVED` — `2026-12-21`)
- **Monitoramento de releases do SDK:** `github-com/repositories/latest_release` retornou `found: false` para `google-antigravity/antigravity-sdk-python` (ausência de release não-*prerelease*). Combinar `github-com/repositories/releases` com `changelog.md`.
- **Janelas de feedback Firecrawl (recuperação de créditos):**
  - `firecrawl_search_feedback`: janela `~2 min`, obrigatório `searchId` e `rating`. Em `good`, `valuableResults` exige array de objetos `{"source": "web" | "images" | "news", "position": int, "reason"?: string}` (não números puros).
  - `firecrawl_feedback` (`endpoint: "alexandria"`): janela `20 min`, sem `jobId`, obrigatório `requestedWebsite`, `objective`, `rationale`, `rating` (teto padrão: `10/dia por site`, `100/dia por time`).
- **Uso opcional de `firecrawl_monitor_*`:** avaliar apenas fora do caminho crítico de sessão e com aprovação explícita (zero cron/daemon acoplado ao Core).
- **Calibração `NoulAnswer` (`ROUTE-03` / `Gemini Decision 2`):** `confidence = max(noul, 1 - noul)` no contrato oficial da Decisions API (`gemini-api-docs`). Portanto, `confidence: 0.5384` reflete incerteza calibrada legítima (`~54/46`), não bug de escala; manter o limiar `confidence < 0.75 -> UNCERTAIN/HIGH` em `scripts/radar-check.py`.
