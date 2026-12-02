# ADR-001 — Fronteira entre Evals, Telemetria Estratégica e Benchmark

- **Status:** Aceito (2026-12-01)
- **Data:** 2026-11-30
- **Contexto:** Existem hoje três superfícies de medição/validação espalhadas: `evals/run.sh` no Core (`clearer-engineering-harness`), `telemetry/runs/*.jsonl` em `enhancements` (criado estrategicamente para economia de tokens e melhoria de hooks) e `benchmark-antigravity` (campanhas A/B e relatórios).

## Decisão
1. **Core (`clearer-engineering-harness`):** mantém exclusivamente testes unitários e *smoke-evals* determinísticos do próprio Core (`evals/run.sh`), sem depender de LLM nem de outros repositórios.
2. **Camada 3rd-Party (`antigravity-harness-enhancements`):** mantém `telemetry/runs/` exclusivamente como **telemetria estratégica de melhoria do harness** (insumo para descoberta de gargalos de tokens/latência e geração de hipóteses), nunca como plataforma genérica de observabilidade.
3. **Probe (`benchmark-antigravity`):** é a **única fonte oficial** de contraste A/B (`H0` vs `H_cand`), *micro behavioral evals* em batch e benchmarks E2E. Propostas de melhoria e cópias de código de produção devem sair gradualmente do `benchmark-antigravity` para `enhancements` ou `Core`.

## Consequências
- Elimina risco de contaminação entre gabaritos de avaliação e código do harness.
- Mantém o Core leve e autônomo enquanto preserva o valor tático da telemetria de tokens.
