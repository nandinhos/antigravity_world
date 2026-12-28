# HANDOFF DE CORREÇÃO (CODEX REVIEW) — PR #50 (`clearer-engineering-harness`)

- **Workspace:** `/home/nandodev/projects/clearer-engineering-harness`
- **Branch existente:** `feat/onda-7-clearer-grill` (HEAD `6bae1a8`, [PR #50](https://github.com/nandinhos/antigravity-clearer-engineering-harness/pull/50))
- **Objetivo:** Resolver os **2 achados P2** apontados pelo Codex Review em `clearer-engineering/scripts/ceh_decisions.py`, adicionar testes de regressão BDD em `clearer-engineering/tests/test_ceh_decisions.py`, certificar a suíte canônica (`test-runner.sh`) e atualizar o PR #50 com `git push`.

## Achados P2 a Corrigir (`OBSERVED` no PR #50)

### 1. `P2-C1` — `ceh_decisions.py:1292`: Escalar baixa confiança mesmo quando `risk_dial == LOW`
- **Problema:** Quando a API retorna `risk_dial == "LOW"` com alta confiança e `ambiguity_complexity == "NONE"`, mas outra resposta (ex.: `has_business_ambiguity`) tem `confidence < MIN_CONFIDENCE_THRESHOLD (0.75)`, o bloco atual condiciona a escalada de incerteza a `risk_choice == "MEDIUM"`, caindo indevidamente em `grill_mode = "SKIP"` e `recommended_granularity = "NONE"`. Isso viola o Invariante 7 (`confidence < 0.75` escala incerteza) e a regra de `clearer-grill/SKILL.md` (qualquer resposta com baixa confiança força `ATOMIC_1`).
- **Correção cirúrgica em `run_route()`:**
  - Avaliar a incerteza (`min_conf < MIN_CONFIDENCE_THRESHOLD`, considerando as respostas de `route` / `eval_res["min_confidence"]`) **independentemente** de `risk_choice == "MEDIUM"` e **antes** do ramo `else: SKIP`.
  - Se não estiver já em `FULL` e houver `min_conf < MIN_CONFIDENCE_THRESHOLD`, definir `grill_mode = "LIGHT"` e `recommended_granularity = "ATOMIC_1"` (preservando `FULL` + `ATOMIC_1` caso já seja `FULL`, e `SKIP` + `NONE` apenas quando `min_conf >= MIN_CONFIDENCE_THRESHOLD` e sem gatilhos de ambiguidade/risco).
  - **Atenção:** confirmar que `test_qualification_5_invariants_hermetic` (monotonicidade em fallback offline) continua `PASS`!

### 2. `P2-C2` — `ceh_decisions.py:595`: Restringir `mixes_implementation_into_rigid` estritamente ao bloco `RIGID`
- **Problema:** No fallback offline (`_eval_fallback_noul` para `mixes_implementation_into_rigid`), specs que representam o contrato congelado como itens de lista em negrito sob `## Contrato Congelado` (ex.: `- **RIGID**: ...` seguido de `- **FLEXIBLE**: usar helper privado`) não casam no regex de heading `#{1,4} RIGID`, caindo no fallback `lower_in` (documento inteiro) e reprovando falsamente detalhes de implementação que pertencem legitimamente a `FLEXIBLE`.
- **Correção cirúrgica:**
  - Extrair o escopo real de `RIGID` suportando **ambas** as representações válidas:
    1. Seção por heading Markdown: `(?:^|\n)#{1,4}\s*.*?\brigid\b.*?\n(.*?)(?=\n#{1,4}\s|\Z)`
    2. Bloco por marcador em lista/negrito: `(?:^|\n)[ \t]*(?:[-*]\s*)?\*\*rigid\*\*\s*:?[^\n]*(.*?)(?=\n[ \t]*(?:[-*]\s*)?\*\*(?:flexible|fora\s+de\s+escopo|invariants?|clarifier)\*\*|\n#{1,4}\s|\Z)`
  - Se existir bloco `RIGID` explícito (por heading ou por lista em negrito), checar termos de vazamento de implementação **exclusivamente** dentro desse bloco `RIGID` (excluindo totalmente `FLEXIBLE`). Se não houver marcador `RIGID` algum, manter comportamento seguro sem inspecionar explicitamente blocos `FLEXIBLE`.

## Arquivos Permitidos
- `clearer-engineering/scripts/ceh_decisions.py`
- `clearer-engineering/tests/test_ceh_decisions.py`

## Arquivos Proibidos
- `clearer-engineering/rules/*.md` (`+0 B` estrito), `agents/*`, `safety-gate.py`, `ceh_core/*`, `adapters/*`, `.ceh/*`.

## Validação & Push (Critério de DONE)
1. Adicionar 2 testes BDD em `clearer-engineering/tests/test_ceh_decisions.py`:
   - `LOW` risk + `ambiguity_complexity == "NONE"` + `has_business_ambiguity.confidence = 0.50` → `grill_mode == "LIGHT"` e `recommended_granularity == "ATOMIC_1"` (nunca `SKIP`);
   - Spec com `## Contrato Congelado`, `- **RIGID**: Endpoint retorna HTTP 200 com JSON válido` e `- **FLEXIBLE**: usar helper privado e classe interna` → `mixes_implementation_into_rigid.noul < 0.70` e `spec_ready == True` (enquanto colocar `usar helper privado` dentro de `- **RIGID**:` continua reprovando!).
2. Rodar `python3 -m unittest clearer-engineering/tests/test_ceh_decisions.py clearer-engineering/tests/test_content_schema.py -v` (`exit 0`).
3. Commitar em pt-BR (sem emojis/co-author): `fix (decisions): corrigir escalada low-confidence e parser de bloco RIGID`.
4. Rodar `bash /home/nandodev/.gemini/config/plugins/clearer-engineering/scripts/test-runner.sh bash clearer-engineering/tests/run-all-tests.sh` (`78/78 PASS`, emite certificado no commit novo) + `bash evals/run.sh` (`5/5 APROVA`).
5. Executar `git push origin feat/onda-7-clearer-grill` para atualizar o PR #50 (sem merge) e retornar o novo commit hash + evidências.
