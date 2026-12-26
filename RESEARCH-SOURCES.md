# Fontes Oficiais de Pesquisa & Evolução (`Google-First`)

> **Idioma / Language:** 🇧🇷 **Português (BR)** | [🇺🇸 English](./RESEARCH-SOURCES_EN.md) · [← Voltar ao README](./README_PT.md)

Este hub opera em um ecossistema de desenvolvimento assistido por IA em rápida evolução. Para evitar *drift* normativo, trabalho duplicado (*over-scaffolding*) ou regras baseadas em suposições, **toda pesquisa técnica deve partir exclusivamente de fontes primárias oficiais** — priorizando o ecossistema Google Antigravity e Google Gemini, onde residem as especificações canônicas e notas de lançamento (*release notes* / ELNs).

> **Regra de Evidência:** afirmações sobre capacidades de CLI, IDE, APP Desktop, Hooks, Skills, MCP ou Modelos só viram `OBSERVED` após consulta direta à fonte oficial ou execução local verificada.

---

## 1. Mapa Completo de Fontes Oficiais — Google Antigravity

Todas as páginas de documentação de `antigravity.google` possuem um espelho em Markdown bruto (sufixo `.md`), ideal para leitura enxuta e auditável por agentes:

| Fonte Oficial (URL) | Escopo / Conteúdo | Quando Consultar | Componente *Harness²* Impactado |
| :--- | :--- | :--- | :--- |
| [`antigravity.google/llms.txt`](https://antigravity.google/llms.txt) | Índice completo de todas as páginas de documentação | Antes de buscar tópicos novos ou validar URLs vigentes | Todos (`antigravity_world`) |
| [`antigravity.google/docs/changelog.md`](https://antigravity.google/docs/changelog.md) | Notas de lançamento por superfície (`Antigravity App`, `Antigravity CLI`, `IDE Extensions`, `Antigravity SDK`, `Antigravity IDE`) | A cada atualização de cliente/modelo para checar breaking changes ou recursos nativos | `PARITY-MATRIX.md`, `EXPERIENCE.md`, `drift-check.sh` |
| [`antigravity.google/docs/getting-started.md`](https://antigravity.google/docs/getting-started.md) | Visão inicial e configuração das superfícies | Onboarding ou validação de mudanças de instalação/PATH | `Core`, `bootstrap` |
| [`antigravity.google/docs/hooks.md`](https://antigravity.google/docs/hooks.md) | Protocolo de hooks (`PreToolUse`, `PostToolUse`, `Stop`, schema JSON e exit codes) | Ao evoluir `safety-gate.py`, `hooks_dispatcher.py` ou `ceh-stop-guard.py` | `guardrails`, `hooks` |
| [`antigravity.google/docs/plugins.md`](https://antigravity.google/docs/plugins.md) | Estrutura `plugin.json`, instalação e ciclo de plugins | Ao empacotar o Core ou testar isolamento em `setup_virtual_home` | `plugins`, `ST-03` |
| [`antigravity.google/docs/skills.md`](https://antigravity.google/docs/skills.md) | Formato `SKILL.md`, descoberta e carregamento progressivo | Ao criar/migrar skills ou validar symlinks em `~/.gemini/config/skills/` | `skills`, `drift-check.sh` |
| [`antigravity.google/docs/rules.md`](https://antigravity.google/docs/rules.md) | Carregamento `always_on`, escopos global/workspace e precedência | Ao revisar orçamento de contexto (`always_on <= 22.000 B`) | `system prompt`, `rules/` |
| [`antigravity.google/docs/mcp.md`](https://antigravity.google/docs/mcp.md) | Configuração `mcp_config.json`, servidores eager/lazy e recursos | Ao auditar `context-mode`, `dev-memory`, `graphify` ou `mcp_config.json` | `mcp`, `drift-check.sh` |
| [`antigravity.google/docs/build-mcp-servers.md`](https://antigravity.google/docs/build-mcp-servers.md) | Criação de servidores MCP (`stdio` / `Streamable HTTP`; sem HTTP+SSE legado), OAuth PKCE/CIMD/DCR, lazy loading e timeouts padrão (5m/3m) | Ao desenvolver/integrar MCPs próprios ou auditar transporte/auth | `mcp`, `plugins` |
| [`antigravity.google/docs/permissions.md`](https://antigravity.google/docs/permissions.md) | Permissões de agente, aprovações e limites de segurança | Ao calibrar `ALLOW / ASK / DENY` ou contratos `PreToolUse` | `guardrails` |
| [`antigravity.google/docs/sandbox.md`](https://antigravity.google/docs/sandbox.md) | Isolamento de terminal, rede e filesystem | Ao validar comportamento de containers, subshells ou `CEH WORKSPACE CONFINEMENT` | `guardrails`, `sandbox` |
| [`antigravity.google/docs/workspace-trust.md`](https://antigravity.google/docs/workspace-trust.md) | Restricted Mode, confiança por pasta/worktree e preservação de configs globais (`~/.gemini/config/`) | Ao validar execução de hooks/MCPs em repos não confiáveis e normalização de symlinks | `guardrails`, `hooks`, `mcp` |
| [`antigravity.google/docs/sidecars.md`](https://antigravity.google/docs/sidecars.md) | Painéis auxiliares e sidecars (incluindo Swarm UI) | Ao integrar `swarm_pane`, `plan.json` ou visualizações na UI | `APP Desktop 2.0`, `IDE` |
| [`antigravity.google/docs/browser.md`](https://antigravity.google/docs/browser.md) | Automação e testes via subagente/browser integrado *(rota canônica após redirect de `/docs/ide/browser.md`)* | Ao criar evals E2E visuais ou testes de UI | `browser`, `benchmark` |
| [`antigravity.google/docs/cli/hub/`](https://antigravity.google/docs/cli/hub/) | Hub de referência da Antigravity CLI (comandos, `settings.json`, sandbox e extensões) | Ao auditar paridade de CLI ou flags de execução headless | `CLI`, `PARITY-MATRIX.md` |
| [`antigravity.google/support`](https://antigravity.google/support) | Troubleshooting e suporte oficial *(sem espelho `.md`)* | Diagnóstico de panes de cliente Desktop/IDE/CLI | `APP / IDE / CLI` |
| [`github.com/google-antigravity/antigravity-sdk-python`](https://github.com/google-antigravity/antigravity-sdk-python) | SDK oficial Python (orquestração, leasing de agentes, ferramentas customizadas) | Ao evoluir `probe` ou automações programáticas em Python | `scripts`, `benchmark` |

---

## 2. Fontes Oficiais Complementares (Modelos, Protocolo & Tooling)

| Tecnologia | Fonte Oficial | Finalidade no Ecossistema |
| :--- | :--- | :--- |
| **Google Gemini API & Modelos** | [`ai.google.dev/gemini-api/docs`](https://ai.google.dev/gemini-api/docs) *(via MCP `gemini-api-docs`)* | Capacidades nativas (`thinking`, `function-calling`, `structured-outputs`, `context-caching`), Gemini Decisions API (`ceh_decisions.py`) e limites de contexto |
| **Gemini Helium no Antigravity** *(2026-12-18)* | [`antigravity.google/blog/gemini-helium-in-google-antigravity/`](https://antigravity.google/blog/gemini-helium-in-google-antigravity/) *(HTTP `200`)* | Lançamento oficial do executor Helium (`Index v5.1: 55` em *Extra High*, `>40%` menos tokens de saída, `-54%` releituras vs Hydrogen); gatilho de revisão anti-*over-scaffolding* (`EXPERIENCE.md`) |
| **Gemini Decision 2** *(2026-12-15)* | [`blog.google/.../gemini-decision-2/`](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-decision-2/) · [`aistudio.google.com/docs/decisions-api`](https://aistudio.google.com/docs/decisions-api) *(HTTP `200`)* | `Decision Index v2.1: 79` (vs `66` v1), `120–170 ms`, `noul` `0–1`, `score` *spread-aware*, `$0.10/1M` input / `$0` output, até `1.000` perguntas/call; pré-gate do `radar-check.py` e rubricas do `benchmark-antigravity` |
| **Firecrawl *(camada Radar — NÃO Core)*** | [`reports/radar/firecrawl-ingestion-plan.md`](./reports/radar/firecrawl-ingestion-plan.md) · [`2026-12-21-deep-radar-dossier.md`](./reports/radar/2026-12-21-deep-radar-dossier.md) | Raspagens em lote de documentação em Markdown limpo (nuvem ou local) e consultas Alexandria (`agentskills-io`, `github-com`) para alimentar `reports/radar/` e `references/` — **gatilho negativo explícito:** não usar em fluxos interativos cobertos por `/browser` |
| **Agent Skills Specification** | [`agentskills.io/specification`](https://agentskills.io/specification#progressive-disclosure) | Padrão upstream de *progressive disclosure* para `SKILL.md` (`< 500 linhas` e `< 5.000 tokens` recomendados); referência para calibração do Check `[8/9]` |
| **Referências Canônicas de Evals & Harness** | [`τ-bench` (arXiv `2406.12045`)](https://arxiv.org/abs/2406.12045) · [`The Scaffold Effect` (arXiv `2607.22585`)](https://arxiv.org/abs/2607.22585) | Metodologia de estabilidade multi-run (`pass^k`) e impacto de custo/tokens por scaffold no `benchmark-antigravity` |
| **Google DeepMind — Model Cards & Evals** | [`deepmind.google/models/model-cards/`](https://deepmind.google/models/model-cards/) · [`models/gemini/`](https://deepmind.google/models/gemini/) · [`research/evals/`](https://deepmind.google/research/evals/) | Gatilhos de revisão por versão de modelo (`EXPERIENCE.md`), limites de segurança e referência de metodologia de evals (`benchmark-antigravity`) |
| **Plataforma Gemini (ex-Vertex AI)** | [`docs.cloud.google.com/gemini/platform`](https://docs.cloud.google.com/gemini/platform) | Referência corporativa para Model Garden, avaliação em escala e *tuning* (inexistente na documentação da Gemini API) |
| **Model Context Protocol (MCP)** | [`modelcontextprotocol.io`](https://modelcontextprotocol.io/) | Especificação oficial de transporte stdio/SSE, schemas de tools e recursos MCP |
| **Python Packaging (`uv`)** | [`docs.astral.sh/uv`](https://docs.astral.sh/uv/) | Padrão `pyproject.toml`, lockfiles reprodutíveis (`uv.lock`) e execução isolada (`uv run`) |
| **CI/CD Determinístico** | [`docs.github.com/en/actions`](https://docs.github.com/en/actions) | Workflows Camada 1/2 sem custo de LLM e matriz Ubuntu/macOS |

> **Nota de rotas oficiais:** `ai.google.dev/gemini-api/docs` redireciona para `aistudio.google.com/docs`, e `cloud.google.com/vertex-ai/docs` unificou-se em `docs.cloud.google.com/gemini/platform` (único local oficial para *tuning*; `/tuning` na Gemini API retorna 404).

---

## 3. Protocolo Contínuo de Pesquisa & Atualização (*Anti-Over-Scaffolding*)

1. **Gatilhos de Pesquisa Obrigatórios:**
   - Lançamento de nova versão no [`changelog.md`](https://antigravity.google/docs/changelog.md) (seções `Antigravity App`, `Antigravity CLI`, `IDE Extensions`, `Antigravity SDK`, `Antigravity IDE`);
   - Mudança de geração de modelo Gemini (ex.: melhoria nativa de concisão de shell ou tool-use que torne um hook/regra obsoleto);
   - Drift detectado localmente pelo [scripts/drift-check.sh](./scripts/drift-check.sh) ou `uv run probe parity`.
2. **Fluxo Auditável de Decisão (`Propose → Probe → Compose`):**
   - **Consultar:** buscar a especificação primária oficial nas URLs da Seção 1/2 (registrar link e data).
   - **Propor:** abrir candidato em `antigravity-harness-enhancements` usando `proposals/TEMPLATE.md` (ou ADR em `ADRs/` se cruzar fronteiras de repositório).
   - **Provar:** validar com `uv run probe compare` / `probe parity` e testes determinísticos antes de promover ao Core (`H₀`).
   - **Registrar:** documentar tanto promoções quanto **remoções/aposentadorias** em `EXPERIENCE.md` e atualizar [PARITY-MATRIX.md](./PARITY-MATRIX.md).
