# 03 — Arquitetura Alvo e Pipeline *Propose–Probe–Compose*

**Data:** 2026-11-30  
**Princípio Diretor:** Camadas **independentes e complementares** — o Core ($H_0$) funciona 100% autônomo; `enhancements` atua como camada **3rd-party** acoplada exclusivamente por contrato público; `benchmark-antigravity` atua como **Probe** isolado; e `antigravity_world` centraliza governança, decisões e alinhamento de atualizações.

---

## 1. Arquitetura Alvo em Camadas

```mermaid
flowchart TD
    GOV["antigravity_world (Governança & Hub de Atualizações)"]
    CORE["Core: clearer-engineering-harness (H0 / Compose)"]
    EXT["3rd-Party: antigravity-harness-enhancements (Propose)"]
    PROBE["Probe: benchmark-antigravity (Evals & A/B)"]

    GOV -->|Define prioridades e ADRs| CORE
    GOV -->|Alinha candidatos e telemetria| EXT
    GOV -->|Audita evidências de promoção| PROBE

    EXT -->|Contrato público: CLI/API JSON ou pacote Python| CORE
    PROBE -->|Instancia H0 vs H_cand em HOME virtualizado| CORE
    PROBE -->|Instancia extensão 3rd-party isolada| EXT
```

### Fronteiras Estritas por Repositório

1. **`clearer-engineering-harness` (Core / $H_0$ — Autônomo):**
   - **Zero dependência** de `enhancements` ou `benchmark-antigravity`.
   - Expõe **contrato público versionado** (`pyproject.toml` + `ceh_core` importável via pacote ou CLI `ceh-safety-gate --json`), eliminando imports de `sys.path` em diretórios privados.
   - Mantém $H_0$ enxuto: regras essenciais de segurança, evidência e fluxo, com **orçamento explícito de bytes `always_on`** (ex.: teto $\le 20\text{ KB}$ no Core).
   - Mantém apenas testes unitários e smoke-evals determinísticos do próprio Core (`evals/run.sh`).

2. **`antigravity-harness-enhancements` (Camada 3rd-Party / *Propose*):**
   - Opera como **extensão 3rd-party opcional** sobre o Core (economia de tokens, RTK, `context-mode`, `graphify`, `scoped_execution_guard`, `hooks_dispatcher`).
   - Consome o Core apenas via contrato público (variável de ambiente `CEH_PLUGIN_DIR` ou pacote Python versionado), **nunca** por path hardcoded em `~/projects/`.
   - **Telemetria estratégica (`telemetry/runs/`):** permanece como coletor tático focado em descobrir gargalos de tokens/latência e gerar hipóteses de melhoria para o harness (não como plataforma genérica de observabilidade).
   - Mantém o catálogo de candidatos (`proposals/`) e **`EXPERIENCE.md`** (*Harnessing-level recursion*: registro de candidatos promovidos e rejeitados com contexto de modelo/versão).

3. **`benchmark-antigravity` (*Probe* Isolado):**
   - Fonte única de validação A/B (`H0` vs `H_cand`), *micro behavioral evals* e benchmarks E2E.
   - **Isolamento hermético:** HOME virtualizado com cópia/mount isolado tanto de `hooks.json` quanto de `plugins/` (nunca symlink direto para `~/.gemini/config/plugins/` quando testar mudanças no Core).
   - Sem paths hardcoded de usuário (`Path.home()` / env vars parametrizadas).

4. **`antigravity_world` (Este Repositório — Governança & Evolução):**
   - Centraliza auditoria, ADRs, roadmap de atualizações e a matriz de compatibilidade entre versões de **Modelos × Core × Enhancements × Superfícies (APP/IDE/CLI)**.

---

## 2. Pipeline *Propose–Probe–Compose* (Executável)

### Etapa 1 — **Propose** (`enhancements` ou branch de candidato)
Todo candidato nasce a partir de uma hipótese mensurável (ex.: derivada da telemetria de tokens ou de um novo comportamento de modelo):
- **Escopo:** altera no máximo 1–2 dos 8 componentes do *Harness²*.
- **Manifesto do candidato:** `hipótese`, `componente(s)`, `escopo (invariant vs domain-specific)`, `modelo-alvo`, `custo de contexto estimado (bytes)` e `critério de rollback`.

### Etapa 2 — **Probe** (`benchmark-antigravity`)
Comando único reprodutível para comparar baseline limpo ($H_0$) contra candidato ($H_{cand}$) sob mesmo modelo e ambiente:

```bash
uv run probe compare \
  --baseline /path/to/clearer-engineering-harness@v2.3.3 \
  --candidate /path/to/candidate \
  --suite micro-behavioral \
  --runs 10 \
  --surfaces cli,ide
```

- **Camada 1 (Gratuita / Determinística — a cada PR):** testes unitários de hooks, AST/segurança, validação de schema e orçamento de bytes `always_on`.
- **Camada 2 (*Micro Behavioral Evals* — batch $N \ge 5$):** valida ações intermediárias observáveis (chamadas de ferramenta, respeito a guardrails, uso de RTK/git_inspect) com taxa agregada de aprovação.
- **Camada 3 (E2E / Modelos — sob demanda ou release):** bateria completa (ex.: Bloco Latino) para medir latência wall-clock, tokens e regressão semântica quando muda a versão do modelo ou do Core.

### Etapa 3 — **Compose** (`clearer-engineering-harness` ou `enhancements`)
Critérios objetivos de promoção:
1. **Ganho líquido comprovado** na métrica-alvo do Probe (sem regressão crítica em segurança ou paridade).
2. **Orçamento de contexto respeitado** (se adicionar bytes `always_on`, justificar ou compactar equivalente).
3. **Decisão de destino:**
   - Ganho *invariant* (universal para qualquer projeto/modelo) → promove para o **Core ($H_0$)**.
   - Ganho *domain-specific*, específico de workstation ou focado em economia de tokens com ferramentas 3rd-party → permanece em **`enhancements`**.
4. **Registro obrigatório em `EXPERIENCE.md`:** tanto candidatos **promovidos** quanto **rejeitados** são documentados com modelo testado, evidência do Probe e gatilho de revisão (ex.: *"reavaliar quando o próximo modelo nativamente limitar saídas de shell"*).
