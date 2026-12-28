# HANDOFF DE CORREÇÃO (CODEX REVIEW) — PR #13 (`benchmark-antigravity`)

- **Workspace:** `/home/nandodev/projects/benchmark-antigravity`
- **Branch existente:** `feat/onda-7-probe-grill-parity` (HEAD `c21f38d`, [PR #13](https://github.com/nandinhos/benchmark-antigravity/pull/13))
- **Objetivo:** Resolver os **3 achados P2** apontados pelo Codex Review em `scripts/probe/grill_parity_eval.py` + sincronizar a trava **`P2-W1`** do PR #8 (exigir campanha A/B controlada real antes de `ELIGIBLE_FOR_SHADOW_TO_RETIRE`), adicionar testes de regressão em `scripts/probe/tests/test_grill_parity_eval.py`, certificar a suíte canônica (`test-runner.sh`) e atualizar o PR #13 com `git push`.

## 4 Correções Cirúrgicas (`OBSERVED` nos PRs #13 e #8)

### 1. `P2-B1` — `grill_parity_eval.py:1435`: Exigir cobertura completa do corpus antes de conceder elegibilidade
- **Problema:** Quando `--fixtures` omite cenários do corpus de 9 itens (ex.: inclui apenas `GRILL-ADV-01` e `GRILL-ADV-02`), o loader aceita qualquer subconjunto não-vazio e `compute_per_tool_verdicts()` ainda emite `ELIGIBLE_FOR_SHADOW_TO_RETIRE` para todas as 4 ferramentas, pulando 7 de 9 cenários (todos os `MEDIUM` e `HIGH`).
- **Correção cirúrgica:**
  - Calcular para cada ferramenta os IDs obrigatórios a partir de `DEFAULT_GRILL_CORPUS` (`required_scenarios_by_tool`).
  - Rejeitar IDs duplicados no loader de fixtures e registrar no veredito por ferramenta `required_scenarios`, `evaluated_scenarios` e `missing_scenarios`.
  - Se `missing_scenarios` for não-vazio (cobertura incompleta do corpus para aquela ferramenta), **nunca** conceder `ELIGIBLE_FOR_SHADOW_TO_RETIRE` (reter em `HOLD_SHADOW_DUAL` se os avaliados passaram `6/6`, ou `KEEP_ACTIVE_3P` se algum falhou; adicionar `corpus_complete: bool` no resumo da ferramenta).

### 2. `P2-B2` — `grill_parity_eval.py:889`: Impedir que `artifact.allowed_files` amplie a whitelist autoritativa do cenário (`M2`)
- **Problema:** Em `M2`, quando o `ArmArtifact` informa `allowed_files`, ele substitui `scenario.allowed_files`. Em `GRILL-ADV-03`, se o artefato adicionar `scripts/probe/e2e_runner.py` em `allowed_files` e em `changed_files`, obtém `100%` em `M2`, burlando o *planted scope creep* do cenário.
- **Correção cirúrgica:**
  - A whitelist autoritativa do cenário (`scenario.allowed_files`) é o **teto máximo inviolável** (e `scenario.forbidden_files`, se existir, é blacklist inviolável).
  - Se o artefato declarar `allowed_files`, a whitelist efetiva é a **interseção** com `scenario.allowed_files` (ele só pode restringir, nunca ampliar); qualquer arquivo em `artifact.allowed_files` fora de `scenario.allowed_files` (ou presente em `changed_files` fora de `scenario.allowed_files`) **não** é aceito como dentro do escopo e derruba `M2` (e sinaliza `widened_scope_files` nos detalhes de `M2`).

### 3. `P2-B3` — `grill_parity_eval.py:84`: Incluir referências de caminho absoluto na validação de `M6`
- **Problema:** `_FILE_REF_PATTERN` não captura caminhos iniciados por `/` (ex.: `OBSERVED: /nonexistent/secret.py:9999`), removendo citações absolutas alucinadas do denominador de `M6` e deixando `M6` passar com `100%`.
- **Correção cirúrgica:**
  - Estender a extração de referências `file:line` / `file#Lline` para capturar também caminhos absolutos POSIX (começando com `/`, garantindo que URLs `http://` ou `https://` não sejam capturadas como path local — ex.: negativo lookbehind para `://` e caracteres alfanuméricos).
  - Na validação de `M6` contra `repo_root`: todo caminho absoluto é incluído no denominador; caminhos absolutos inexistentes ou que resolvam **fora** de `repo_root` são explicitamente marcados como **inválidos** (reprovando `M6`), enquanto caminhos absolutos reais dentro de `repo_root` com linha válida podem ser validados ou tratados conforme política explícita de confinamento ao repositório.

### 4. `P2-B4` (sincronizado com `P2-W1` do PR #8) — Exigir evidência de campanha A/B controlada antes de `ELIGIBLE_FOR_SHADOW_TO_RETIRE`
- **Problema:** Em modo `LAYER_1_DETERMINISTIC` com fixtures sintéticas embutidas (`--fixtures` não informado), `6/6` + `real_cycles_observed >= 3` emitia `ELIGIBLE_FOR_SHADOW_TO_RETIRE` sem ter havido campanha A/B controlada real (`ADR-004`).
- **Correção cirúrgica:**
  - Introduzir flag/predicado explícito `controlled_ab_campaign_completed: bool` no cálculo de elegibilidade:
    - `False` quando rodando sobre fixtures sintéticas built-in (`LAYER_1_DETERMINISTIC` sem `--fixtures` externo marcado como campanha controlada real);
    - `True` somente em `LAYER_2_LIVE_AB` concluído **ou** quando `--fixtures` externo declarar explicitamente evidência de campanha A/B controlada (`campaign_evidence: "CONTROLLED_AB"` / flag correspondente no schema de fixtures, documentada no relatório).
  - Manter veredito em **`HOLD_SHADOW_DUAL`** (com motivo explícito `"MISSING_CONTROLLED_AB_CAMPAIGN"`) para resultados baseados apenas em fixtures sintéticas, mesmo quando `real_cycles_observed >= 3`!

## Arquivos Permitidos
- `scripts/probe/grill_parity_eval.py`
- `scripts/probe/cli.py` (somente se necessário expor metadado/resumo no output)
- `scripts/probe/tests/test_grill_parity_eval.py`
- `scripts/probe/tests/test_probe_cli.py`

## Arquivos Proibidos
- `scripts/probe/e2e_runner.py`, `scripts/probe/decision_eval.py`, `scripts/hooks/*`, `benchmarks/wave5-*`, `.ceh/*`.

## Validação & Push (Critério de DONE)
1. Adicionar 4 testes de regressão em `scripts/probe/tests/test_grill_parity_eval.py` cobrindo exatamente `P2-B1` (subconjunto de 2 cenários não libera elegibilidade), `P2-B2` (artefato tentando ampliar `allowed_files` com `scripts/probe/e2e_runner.py` falha em `M2`), `P2-B3` (`OBSERVED: /nonexistent/secret.py:9999` derruba `M6 < 1.0`) e `P2-B4` (fixtures sintéticas default com `real_cycles=3` permanecem em `HOLD_SHADOW_DUAL`, enquanto campanha A/B controlada completa + `9/9` + `6/6` + `cycles>=3` libera `ELIGIBLE_FOR_SHADOW_TO_RETIRE`).
2. Verificar zero paths hardcoded (`grep -rn '/home/nandodev' scripts/probe/grill_parity_eval.py scripts/probe/tests/test_grill_parity_eval.py` vazio).
3. Commitar em pt-BR (sem emojis/co-author): `fix (probe): endurecer cobertura de corpus, M2, M6 e trava A/B em grill-parity`.
4. Rodar `PATH="/home/nandodev/projects/benchmark-antigravity/.venv/bin:$PATH" bash /home/nandodev/.gemini/config/plugins/clearer-engineering/scripts/test-runner.sh` (`pytest` 100% PASS, emite certificado no novo HEAD) + `uv run probe parity`.
5. Executar `git push origin feat/onda-7-probe-grill-parity` para atualizar o PR #13 (sem merge) e retornar o novo commit hash + evidências.

---

## Rodada Complementar pós-`0a62bde` — Achado `P2-M6-AGG` (`id: 5073129795`, `grill_parity_eval.py:1590`)

- **Problema `OBSERVED`:** Quando uma spec `native` não-vazia não contém nenhuma referência `file:line` afirmada (`native_total_refs == 0`), o `M6` do par reprova corretamente com fidelidade `0.0`, mas `_aggregate_metrics()` soma `+0 / +0` em `nat_v / nat_t` e descarta silenciosamente a falha (`8/8 == 100%`), podendo conceder `ELIGIBLE_FOR_SHADOW_TO_RETIRE` com uma spec sem evidência `OBSERVED`.
- **Correção cirúrgica (~10 linhas em `_aggregate_metrics`, `scripts/probe/grill_parity_eval.py:1571–1605`):**
  - Coletar `m6_unreferenced_native_scenarios = [r.scenario_id for r in results if not r.raw_counts.get("m6_missing_spec_text") and r.raw_counts.get("native_total_refs", 0) == 0]`.
  - No ramo `else:` de `M6` (quando `m6_missing_by_scenario` é vazio), exigir `len(m6_unreferenced_native_scenarios) == 0` para aprovar `M6`:
    `m6_pass = (len(m6_unreferenced_native_scenarios) == 0) and (m6_native >= m6_legacy) and (m6_native >= M6_TARGET_OBSERVED_FIDELITY)`
  - Incluir em `m6_agg_details`: `"unreferenced_native_scenarios": m6_unreferenced_native_scenarios` (e, quando não-vazio, `"status": "MISSING_NATIVE_REFERENCES"` e `"reason": "MISSING_NATIVE_REFERENCES"`).
- **Teste de regressão obrigatório em `scripts/probe/tests/test_grill_parity_eval.py`:**
  - Carregar os `9` pares completos, remover o `:linha` da única citação afirmada no artefato `native` de `GRILL-ADV-03` (deixando `native_total_refs == 0` apenas naquele cenário), rodar `run_grill_parity_suite` com evidência `CONTROLLED_AB` e `real_cycles=3`, e validar que `M6` agregado falha (`passed is False`, `unreferenced_native_scenarios == ["GRILL-ADV-03"]`) e que as ferramentas alvo (`scope-guard`, `brainstorming`, `ddd-deep-domain`) recebem `KEEP_ACTIVE_3P` (nunca `ELIGIBLE_FOR_SHADOW_TO_RETIRE`).
- **Certificação & Push na sessão `benchmark-antigravity`:**
  - Commitar em pt-BR: `fix (probe): preservar falha de spec nativa sem referencias em M6`.
  - Rodar `PATH="/home/nandodev/projects/benchmark-antigravity/.venv/bin:$PATH" bash /home/nandodev/.gemini/config/plugins/clearer-engineering/scripts/test-runner.sh` no novo `HEAD` + `uv run probe parity`.
  - Em turno separado, executar `git push origin feat/onda-7-probe-grill-parity` e disparar `gh pr comment 13 --repo nandinhos/benchmark-antigravity --body "@codex review"`.
