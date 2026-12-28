# ADR-004 — Protocolo Quantitativo de Substituição de Ferramentas Externas (*Native-Replacement Parity Gate*)

- **Status:** Aceito (2026-12-28)
- **Data:** 2026-12-28
- **Contexto:** O ecossistema `antigravity_world` segue a **Escada Ponytail v5** (minimizar dependências externas), mas adota ferramentas e skills de terceiros validadas (`bc-plan`, `scope-guard`, `ddd-deep-domain`, `brainstorming`, `rtk`, `context-mode`, `firecrawl`) sempre que o runtime nativo ou o Core ($H_0$) ainda não entrega capacidade equivalente. Sem um critério numérico vinculante, remover uma ferramenta externa corre risco de regressão silenciosa — enquanto mantê-la indefinidamente acumula sobreposição de gatilhos e custo no orçamento `Customizations` (`20K tok`).

## Decisão
1. **Regra de Substituição Baseada em Evidência:** nenhuma ferramenta ou skill de terceiro ativa pode ser arquivada ou substituída por solução nativa (do Core CEH ou do cliente Google Antigravity) sem **prova numérica reproduzível** no Probe (`benchmark-antigravity`, conforme [ADR-001](ADR-001-fronteira-evals-vs-benchmark.md)) demonstrando efetividade **igual ou superior** (`H_native >= H_legacy`).
2. **Aposentadoria Granular (Nunca Big-Bang):** cada ferramenta externa é avaliada isoladamente pelas capacidades que efetivamente entrega. Atingir paridade contra uma ferramenta (ex.: `brainstorming` ou `scope-guard`) autoriza aposentar apenas aquela ferramenta, preservando as demais (ex.: `ddd-deep-domain` em projetos greenfield complexos) até prova específica.
3. **As 6 Métricas Obrigatórias de Paridade (`6/6` para Aposentadoria):**
   - **M1 — Recall de Defeitos / Eficácia Funcional:** `H_native >= H_legacy` (e `>= 85%` em corpus held-out com defeitos plantados).
   - **M2 — Aderência de Escopo / Contratos:** `H_native >= H_legacy` (meta `>= 95%` de conformidade verificada por código/diff).
   - **M3 — Qualidade Estrutural Determinística:** `H_native >= H_legacy` (medida por validador determinístico ou `ceh-decide`, sem julgamento subjetivo).
   - **M4 — Taxa de Retrabalho / Regressão:** `H_native <= H_legacy`.
   - **M5 — Eficiência de Contexto & Custo:** `always_on` dentro do teto (`<= 22.000 B`), redução líquida em `Customizations` (`drift-check.sh [9/9]`) e custo/tokens de execução `<= 0.90 × H_legacy` (ou neutro com ganho comprovado em M1–M4).
   - **M6 — Fidelidade de Evidência (`OBSERVED`):** `H_native >= H_legacy` (meta `100%` de referências verificáveis, zero alucinação).
4. **Ciclo de Vida em 3 Estados (`EXPERIENCE.md` + `reports/radar/decisions.json`):**
   - **`ACTIVE_3P`:** ferramenta externa ativa sem paridade nativa comprovada.
   - **`SHADOW_DUAL`:** candidato nativo operando em paralelo por **`>= 3` ciclos reais** + **`1` campanha Probe A/B** controlada.
   - **`RETIRED_BY_NATIVE`:** ferramenta arquivada após aprovação `6/6` em `M1–M6`, com registro obrigatório dos números observados, modelo/versão testados, link para `manifest.json`/`report.md` e **gatilho objetivo de reversão**.
5. **Integração com o Radar (`radar-check.py`):** sempre que o Radar detectar uma nova capacidade nativa do Google Antigravity ou evolução do Core que sobreponha uma ferramenta `ACTIVE_3P`, a triagem em `decisions.json` deve propor uma campanha `Propose → Probe` sob este gate antes de qualquer remoção.

## Consequências
- Protege a excelência operacional do ecossistema contra substituições prematuras (como já comprovado em `W5-HELIUM-01` para o `rtk` e `W6-HELIUM-SUBAGENTS` para `tools:`).
- Cria um caminho auditável, repetível e livre de subjetividade para reduzir continuamente a dependência externa à medida que o CEH e o Google Antigravity evoluem.
