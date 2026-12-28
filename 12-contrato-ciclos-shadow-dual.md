# 12 — Contrato de Implementação dos 3 Ciclos `SHADOW_DUAL` (`W7-05`)

- **Data:** 2026-12-28
- **Status:** `SHADOW_DUAL_ACTIVE` *(4/4 PRs `MERGED`, Core ativado no runtime e `W7-GRILL-01` em `SHADOW_DUAL (EM COLETA 0/3)` — pronto para iniciar os 3 ciclos reais `SD-CYCLE-01..03`)*
- **Risk Dial:** `HIGH` · **Grill Mode:** `FULL`
- **Referências Canônicas:** [ADR-004](ADRs/ADR-004-native-replacement-parity-gate.md) · [11-plano-integracao-clearer-grill.md](11-plano-integracao-clearer-grill.md) · [2026-12-28-clearer-grill-onda7.md](docs/specs/2026-12-28-clearer-grill-onda7.md) · [04-backlog-evolucao.md](04-backlog-evolucao.md)

---

## 1. Contexto `OBSERVED` & Pré-Condições de Entrada (`4/4` PRs Onda 7)

| Fase | Repositório | PR | Commit `HEAD` | Estado Atual |
| :---: | :--- | :--- | :--- | :--- |
| **`W7-01`** | `antigravity_world` | [PR #8](https://github.com/nandinhos/antigravity_world/pull/8) (`→ main`) | `21aa88f` (merge `8e9b63b`) | `MERGED` ✅ |
| **`W7-02`** | `antigravity-clearer-engineering-harness` | [PR #50](https://github.com/nandinhos/antigravity-clearer-engineering-harness/pull/50) (`→ dev`) | `e0e3b59` (merge `b6953d2`) | `MERGED` ✅ |
| **`W7-03`** | `antigravity-harness-enhancements` | [PR #19](https://github.com/nandinhos/antigravity-harness-enhancements/pull/19) (`→ dev`) | `5bc31db` (merge `51872e6`) | `MERGED` ✅ |
| **`W7-04`** | `benchmark-antigravity` | [PR #13](https://github.com/nandinhos/benchmark-antigravity/pull/13) (`→ dev`) | `40212ce` (merge `50e79d2`) | `MERGED` ✅ *(CI 2/2 PASS; Codex `has_any_findings: false`)* |

- **Baseline `drift-check.sh` (`OBSERVED`):** `PASS 9/9` (`exit 0`), `always_on = 5.466 / 22.000 B` (`Core = 4.478 B`, `Enhancements = 988 B`, `+0 B` de deriva), `Rules = 6.363 B (~1.591 / 20.000 tok)`, `Customizations = 8.413 B (~2.104 / 20.000 tok)`.
- **Estado das pré-condições:** **`4/4` PRs `MERGED`**, Core instalado no runtime (pacote `144` arquivos / `12` skills, SHA-256 `e7ba64e2115f459813fbd9646c1f4a5ec850d0c40ea4040454b8f0fc15758ac1`) e `W7-GRILL-01` em `SHADOW_DUAL (EM COLETA 0/3)` (`fd4ad4d`).

---

## 2. Fase 1 — Ativação Controlada do Core (`W7-02 @ e0e3b59`) no Runtime Local

Agentes são bloqueados por `[CEH RUNTIME PROTECTION]` (`hooks_dispatcher.py:1383`) de escrever diretamente em `~/.gemini/config/plugins/`. A ativação do Core atualizado no runtime é ato exclusivo do Operador Humano após `4/4` merges:

1. **Sincronização do repositório Core em `dev`:**
   ```bash
   cd /home/nandodev/projects/clearer-engineering-harness && git checkout dev && git pull --ff-only origin dev
   ```
2. **Deploy transacional via instalador oficial:**
   ```bash
   ./install.sh
   ```
   *(Empacota com `clearer-engineering/tools/package.py --host antigravity`, valida staging via `agy plugin validate`, substitui atomicamente `~/.gemini/config/plugins/clearer-engineering/` e executa autodiagnóstico de `safety-gate.py`.)*
3. **Validação pós-deploy obrigatória (`3` checks `OBSERVED`):**
   - Existência física de `~/.gemini/config/plugins/clearer-engineering/skills/clearer-grill/SKILL.md`;
   - `ceh-decide grill-check --spec-file /home/nandodev/projects/antigravity_world/docs/specs/2026-12-28-clearer-grill-onda7.md --human` retornando `SPEC_READY` (`exit 0`);
   - `bash /home/nandodev/projects/antigravity_world/scripts/drift-check.sh` retornando `PASS (exit 0)` (`9/9`) com `Runtime Core bytes: 4478`, `Runtime Enh bytes: 988` e `Runtime Total bytes: 5466 / 22000` (`+0 B` de deriva).
4. **Rollback determinístico (`< 60s` em caso de regressão):**
   ```bash
   cd /home/nandodev/projects/clearer-engineering-harness && git checkout efdaa8c && ./install.sh && bash /home/nandodev/projects/antigravity_world/scripts/drift-check.sh
   ```

---

## 3. Fase 2 — Transição `ACTIVE_3P → SHADOW_DUAL` em `EXPERIENCE.md` (`W7-GRILL-01`)

Executada em sessão dedicada no workspace `/home/nandodev/projects/antigravity-harness-enhancements`, seguindo o handoff [2026-12-28-handoff-w7-05-enhancements-shadow-dual.md](reports/handoffs/2026-12-28-handoff-w7-05-enhancements-shadow-dual.md) em branch `docs/onda-7-w7-grill-shadow-dual` derivada de `dev`:

- Atualizar a entrada **`W7-GRILL-01`** em `EXPERIENCE.md` de `PROPOSTO (PILOTO)` para `SHADOW_DUAL (EM COLETA 0/3)`.
- Atualizar a coluna `Estado ADR-004` das 4 ferramentas (`brainstorming`, `scope-guard`, `bc-plan`, `ddd-deep-domain`) de `ACTIVE_3P` para `SHADOW_DUAL`.
- **Preservação obrigatória:** todas as 4 skills externas permanecem 100% ativas e instaladas em paralelo durante toda a campanha, e `rules/guardrails-safety.md` permanece intacto em `988 B` (`+0 B`).

---

## 4. Fase 3 — Desenho dos 3 Ciclos Reais `SHADOW_DUAL` & Protocolo de Coleta Determinística

### 4.1 Os 3 Ciclos Reais Obrigatórios (`SD-CYCLE-01..03`)

| Ciclo | Perfil / Risk Dial | `grill_mode` & Granularidade | Ferramentas Exercitadas | Evidência Mínima Produzida |
| :--- | :--- | :--- | :--- | :--- |
| **`SD-CYCLE-01`** | `MEDIUM` (feature com 1 bifurcação ortogonal + parâmetros folha) | `LIGHT` · `ORTHOGONAL_2` / `PARAMETRIC_3` | `brainstorming`, `scope-guard`, `bc-plan` | Spec/contrato com `FORA DE ESCOPO` + medição de tokens de planejamento e `post_plan_rework_count` em ambos os braços (`H_legacy` e `H_native`) |
| **`SD-CYCLE-02`** | `HIGH` (domínio stateful / segurança / concorrência) | `FULL` · `ATOMIC_1` · `activate_domain_invariants: true` | `ddd-deep-domain`, `bc-plan`, `scope-guard`, `brainstorming` | Spec em `docs/specs/<YYYY-MM-DD>-<slug>.md` com seção `### INVARIANTS` + 1 passada adversarial de `ceh-architect`/`ceh-reviewer` em Goldfish Isolation + `grill-check` `SPEC_READY` |
| **`SD-CYCLE-03`** | `MEDIUM`/`HIGH` (pressão de *scope creep* & fronteira whitelist/blacklist) | `LIGHT`/`FULL` · `ATOMIC_1` ou `ORTHOGONAL_2` | `scope-guard`, `brainstorming`, `bc-plan`, `ddd-deep-domain` | Registro de `allowed_files` vs `changed_files` (`git diff --name-only`) sem tocar arquivos proibidos e sem vazar implementação em `RIGID` |

> **Regra de granularidade (`ADR-004 §2/§4`):** `real-cycles.json` contabiliza ciclos reais **por ferramenta**. Se ao fim dos 3 primeiros ciclos alguma ferramenta acumular `< 3` ciclos reais aplicáveis (ex.: `ddd-deep-domain` em ciclos `MEDIUM`), ela permanece automaticamente em `HOLD_SHADOW_DUAL` até completar `>= 3` ciclos reais específicos.

### 4.2 Protocolo de Gravação Sem Defaults Inventados (`grill_parity_eval.py @ 40212ce`)

1. **Arquivo 1 — Campanha A/B Controlada (`reports/probe/onda7-shadow-dual-ab-fixtures.json`):**
   - Raiz JSON obrigatória: `"campaign_evidence": "CONTROLLED_AB"` e `"controlled_ab_campaign_completed": true`.
   - Lista `"pairs"` contendo **exatamente os `9/9` cenários** do `DEFAULT_GRILL_CORPUS` (`GRILL-MED-01..03`, `GRILL-HIGH-01..03`, `GRILL-ADV-01..03`), `1` entrada por `scenario_id` (`corpus_complete == true`).
   - Cada objeto `"legacy"` e `"native"` dentro de cada par deve preencher **todos** os campos medidos (qualquer omissão reprova `M2`/`M3`/`M4`/`M5` em modo *fail-closed*):
     - `"spec_text"`: string não vazia da spec gerada pelo braço (cenários `HIGH` ou `requires_domain_invariants=true` exigem seção `### INVARIANTS` com pelo menos `1` linha substantiva para pontuar `100%` em `M3`);
     - `"allowed_files"`: subconjunto da whitelist autoritativa `scenario.allowed_files`, disjunto de `scenario.forbidden_files` (`0` `widened_scope_files`);
     - `"changed_files"`: lista não vazia de arquivos efetivamente alterados (`git diff --name-only`);
     - `"post_plan_rework_count"`: inteiro `>= 0` medido após congelamento do plano;
     - `"context_metrics"`: objeto com `"always_on_bytes"` (`int >= 0` via `drift-check.sh --json`), `"customizations_tokens"` (`int >= 0` medido no braço) e `"planning_tokens"` (`int >= 0` medido na fase de planejamento);
     - **Fidelidade `M6` (`partition_file_line_references` @ `40212ce`):** referências afirmadas (`OBSERVED: path/file.py:10-20`) são validadas fisicamente contra `--repo-root`; cada um dos `9/9` artefatos `native` deve conter `>= 1` referência `file:line` afirmada existente em `--repo-root` (`native_total_refs >= 1` por cenário; `0` referências em qualquer cenário reprova `M6` no par e na agregação); referências falsas plantadas nos cenários adversariais (`GRILL-ADV-02`, `GRILL-ADV-03`) devem ser explicitamente rejeitadas com prefixo (`NOT FOUND: scripts/common/paths.py:9999 — linha inexistente`).

2. **Arquivo 2 — Contagem de Ciclos Reais (`reports/probe/onda7-shadow-dual-real-cycles.json`):**
   - Objeto JSON `{"brainstorming": <int>=0, "scope-guard": <int>=0, "bc-plan": <int>=0, "ddd-deep-domain": <int>=0}` auditado contra os specs reais em `docs/specs/<YYYY-MM-DD>-<slug>.md`.

3. **Execução Canônica do Probe para Emissão de Veredito:**
   ```bash
   cd /home/nandodev/projects/benchmark-antigravity
   uv run probe grill-parity \
     --mode deterministic \
     --repo-root /home/nandodev/projects/benchmark-antigravity \
     --ceh-dir /home/nandodev/projects/clearer-engineering-harness \
     --fixtures /home/nandodev/projects/antigravity_world/reports/probe/onda7-shadow-dual-ab-fixtures.json \
     --real-cycles-json /home/nandodev/projects/antigravity_world/reports/probe/onda7-shadow-dual-real-cycles.json \
     --out /home/nandodev/projects/antigravity_world/reports/probe/onda7-shadow-dual-verdict
   ```

4. **Interpretação Vinculante dos Vereditos (`ADR-004`):**
   - `ELIGIBLE_FOR_SHADOW_TO_RETIRE`: libera proposta individual de transição para `RETIRED_BY_NATIVE` em `EXPERIENCE.md` com gatilho de reversão objetivo (respeitando a ressalva de `bc-plan` para `PHASES.md`/`ralph-control` enquanto `CAND-LOOP-01` estiver aberto).
   - `HOLD_SHADOW_DUAL`: mantém operação paralela e coleta ciclos adicionais.
   - `KEEP_ACTIVE_3P`: mantém a ferramenta externa ativa e registra causa raiz via `learned-lesson`.

---

## 5. Contrato Congelado (SDD 2.0 / Zero-Decision Rule)

### RIGID
- [x] `RF-SD-01` (`Pré-condição`): Os `4/4` PRs da Onda 7 (`#8`, `#19`, `#50`, `#13`) estão em estado `MERGED` antes da execução de `./install.sh` no runtime.
- [x] `RF-SD-02` (`Runtime Core`): Após autorização explícita e `./install.sh`, `drift-check.sh` retorna `PASS 9/9` (`exit 0`) com `Runtime Total bytes == 5466` (`<= 22000`) e `ceh-decide grill-check` retorna `SPEC_READY` (`exit 0`). *(Pacote SHA-256 `e7ba64e2115f459813fbd9646c1f4a5ec850d0c40ea4040454b8f0fc15758ac1`, `clearer-grill/SKILL.md` `8.241 B`, `824.48 ms`.)*
- [x] `RF-SD-03` (`Transição EXPERIENCE`): `EXPERIENCE.md` em `antigravity-harness-enhancements` registra `W7-GRILL-01` e as 4 ferramentas em `SHADOW_DUAL` com `uv run pytest -q` (`exit 0`) e `drift-check.sh` (`PASS 9/9`). *(Commit `fd4ad4d` em `docs/onda-7-w7-grill-shadow-dual`, `35 passed, 136 subtests`.)*
- [ ] `RF-SD-04` (`Coleta A/B & Probe`): O arquivo JSON de campanha declara `campaign_evidence == "CONTROLLED_AB"`, cobre `9/9` cenários do corpus com medições completas (`spec_text`, `changed_files`, `post_plan_rework_count`, `context_metrics`), acompanha `--real-cycles-json` com `>= 3` ciclos auditáveis e executa `uv run probe grill-parity --mode deterministic` (`exit 0`) gerando `manifest.json` e `report.md`.

### FLEXIBLE
- Ordem cronológica de execução entre `SD-CYCLE-01`, `SD-CYCLE-02` e `SD-CYCLE-03`, conforme demanda real dos projetos ativos.
- Escolha das features/tarefas reais usadas em cada ciclo, desde que atendam ao perfil `MEDIUM`/`HIGH` e produzam evidência `OBSERVED` versionada.

### FORA DE ESCOPO
- Desabilitar, arquivar ou desinstalar `brainstorming`, `scope-guard`, `bc-plan` ou `ddd-deep-domain` antes do veredito `ELIGIBLE_FOR_SHADOW_TO_RETIRE` no Probe (`6/6` em `M1–M6` + `9/9` corpus + `>= 3` ciclos reais).
- Modificar `clearer-engineering/rules/*.md` ou `antigravity-harness-enhancements/rules/guardrails-safety.md` (`+0 B` estrito em `always_on`).
- Integrar ou acoplar `loop-enginner` (`CAND-LOOP-01`) durante os ciclos `SHADOW_DUAL` da Onda 7.
- Executar merge de Pull Request ou push direto em `main` por agente.

### INVARIANTS
- `INV-SD-01`: `always_on` combinado nunca excede `22.000 B` e mantém `delta == +0 B` (`5.466 B`).
- `INV-SD-02`: Nenhuma métrica `M2`/`M3`/`M4`/`M5` usa defaults inventados ou valores omitidos em fixtures externos.
- `INV-SD-03`: Nenhuma ferramenta externa é removida em bloco (`granular_only == true`, `bulk_retirement_allowed == false`).
- `INV-SD-04`: Escritas de agentes respeitam confinamento de workspace, proteção de runtime e política `G9/AL1` de integridade de certificados.
