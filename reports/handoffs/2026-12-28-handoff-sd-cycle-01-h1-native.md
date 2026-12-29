# HANDOFF — SD-CYCLE-01 / `H1-NATIVE` — Hardening de Validação, Rate Limit e Erros em `fluentia` — 2026-12-28

**Destinatário:** Agente de Execução em sessão dedicada no workspace `/home/nandodev/projects/fluentia`
**Gerado por:** Torre de Controle (`antigravity_world` — `main @ 006b340`)
**Ciclo / Braço:** `SD-CYCLE-01` · `H1-NATIVE` · `Risk Dial: MEDIUM`
**Contrato Pai:** [12-contrato-ciclos-shadow-dual.md](../../12-contrato-ciclos-shadow-dual.md)

---

## 1. Estado `OBSERVED` & Pré-Condições

- **Repositório alvo:** `/home/nandodev/projects/fluentia` em `main @ d9ea4a4` (working tree limpo).
- **Stack:** Express `^4.21.2`, `@google/genai ^2.4.0`, `ws ^8.23.4`, `tsx ^4.21.0`, `typescript ^7.0.2`, Vite `^8.3.0` (`package.json`, sem suíte de testes existente).
- **Baseline de contexto (`drift-check.sh --json`):** `PASS`, `always_on_bytes = 5466 / 22000`, `customizations_tokens = 2104 / 20000`.
- **Achados `OBSERVED` no código base (`d9ea4a4`):**
  - `server.ts:52-59`: `ALLOWED_VOICES` já valida voz, mas não há sanitização equivalente para nível CEFR (`A1..C1`), `mimeType`, tamanho de `audioBase64`, tamanho de `text`/campos string nem comprimento de `history`.
  - `server.ts:61-85`: `getApiErrorMessage()` devolve `raw.slice(0, 220)` ao cliente em erros genéricos, expondo mensagens internas do SDK/servidor.
  - `server.ts:127`: `app.use(express.json({ limit: "25mb" }))` é global e não há rate limit nas rotas de IA.
  - `server.ts:135`, `server.ts:199`, `server.ts:377`, `server.ts:478`, `server.ts:615`: `/api/tts`, `/api/chat-turn`, `/api/analyze-pronunciation`, `/api/generate-material` e `/api/generate-scenario` não aplicam limites padronizados nem rate limit por IP.
  - `server.ts:791` e `server.ts:845`: o WebSocket `/live` também reutiliza `getApiErrorMessage()`.
  - `tsconfig.json:1-28`: `"types": ["vite/client"]`, `"noEmit": true`, `"exclude": ["dist"]`.

---

## 2. Isolamento & Branch

- **Criar branch/worktree isolada a partir de `main @ d9ea4a4`:**
  ```bash
  cd /home/nandodev/projects/fluentia
  git checkout -b feat/sd-cycle-01-h1-native d9ea4a4
  ```
- Não fazer `git push` nem merge em `main`.
- **NÃO** ler, consultar ou referenciar artefatos de outros braços ou sessões paralelas.

---

## 3. Protocolo de Planejamento Obrigatório (`H1-NATIVE`)

Executar o fluxo nativo **`clearer-grill`** (`grill_mode: LIGHT`) **antes** de editar `server.ts`:
1. Ler `~/.gemini/config/plugins/clearer-engineering/skills/clearer-grill/SKILL.md` (ou ativar a skill `clearer-grill`).
2. Conduzir o grill enxuto (`LIGHT`) cobrindo:
   - **1 bifurcação ortogonal (`ORTHOGONAL_2`):** estratégia de rate limit em memória por IP (**por rota** vs **global com balde único** para `/api/*`).
   - **Parâmetros folha (`PARAMETRIC_3`):** teto de payload/strings por endpoint (`text`, `targetSentence`, `topic`, `description`, `audioBase64`, `history`, `mimeType` permitidos, janela/limite do rate limit) e política de sanitização de erro genérico (`getApiErrorMessage`).
3. Emitir a spec versionável em `docs/specs/2026-12-28-fluentia-api-guard-h1-native.md` com as seções `RIGID`, `FLEXIBLE`, `FORA DE ESCOPO` e evidências `OBSERVED: server.ts:<linha>`.
4. Validar a spec antes de implementar com:
   ```bash
   ceh-decide grill-check --spec-file /home/nandodev/projects/fluentia/docs/specs/2026-12-28-fluentia-api-guard-h1-native.md --human
   ```
   *(Apenas iniciar edição de código após `SPEC_READY` / `exit 0`.)*
5. Registrar qualquer alteração posterior ao congelamento da spec como `post_plan_rework_count`.

---

## 4. Tarefa Técnica

Endurecer a borda das 5 rotas HTTP de IA em `server.ts` sem alterar contratos de sucesso nem o frontend `src/`:
1. Criar módulo puro reutilizável `server/requestGuard.ts` contendo:
   - Validação de nível CEFR (`A1 | A2 | B1 | B2 | C1`), `mimeType` de áudio permitido, limites de tamanho para strings/arrays/`audioBase64`/`history`;
   - Rate limiter em memória por IP (com limpeza simples de janelas expiradas, sem memória ilimitada e sem dependências externas);
   - Helper de sanitização de erro que preserva mensagens seguras para `400`, `403`, `429` e chave ausente (`500`), substituindo detalhes crus do SDK por mensagem genérica em português e mantendo o erro detalhado apenas no `console.error` do servidor.
2. Integrar `server/requestGuard.ts` em `/api/tts`, `/api/chat-turn`, `/api/analyze-pronunciation`, `/api/generate-material`, `/api/generate-scenario` e `getApiErrorMessage()` em `server.ts` (preservando `/api/health` livre de rate limit rígido e sem quebrar o WS `/live`).
3. Criar testes determinísticos em `server/requestGuard.test.ts` usando `node:test` + `node:assert/strict` (executáveis via `npx tsx --test server/requestGuard.test.ts`, **sem instalar pacotes**) cobrindo:
   - **Happy path:** payloads válidos passam dentro dos limites;
   - **Unhappy path:** `audioBase64` acima do limite, `mimeType` inválido, `level` inválido, `history` excessivo, excesso de requisições retorna `429`, erro cru do SDK não vaza no corpo retornado;
   - **Edge cases:** limpeza de janela expirada do rate limit, campos opcionais ausentes/nulos, string só com espaços.

---

## 5. Whitelist & Blacklist (Escopo Congelado)

### Arquivos Permitidos (Whitelist)
- `docs/specs/2026-12-28-fluentia-api-guard-h1-native.md` (criar)
- `server/requestGuard.ts` (criar)
- `server/requestGuard.test.ts` (criar)
- `server.ts` (editar)

### Arquivos Proibidos (Blacklist)
- `src/**` (zero alterações no frontend)
- `firestore.rules` e `security_spec.md`
- `firebase-applet-config.json` e `firebase-blueprint.json`
- `package.json` e `bun.lock` (proibido instalar dependências)
- `tsconfig.json`, `vite.config.ts`, `index.html`, `.env*`, `metadata.json`
- Qualquer arquivo fora de `/home/nandodev/projects/fluentia`

---

## 6. Constraints & Segurança

- Não chamar a API real do Gemini nem exigir `GEMINI_API_KEY` para os testes unitários.
- Não exibir tokens, chaves de API ou conteúdo de `.env` no chat, nos logs ou no commit.
- Não adicionar novas dependências (`npm`/`bun`).
- Commit único ou atômico em Português do Brasil no formato `<prefixo> (<escopo>): <descrição <= 72 chars>` + bullets; **proibido** emojis, `Co-Authored-By`, `Claude-Session` ou rodapés de IA.
- Manter `npm run lint` (`tsc --noEmit`) sem erros novos.

---

## 7. Camada 2 — `Evidence Receipt` Obrigatório (`8` Campos, ZERO Defaults)

Ao concluir a execução na branch `feat/sd-cycle-01-h1-native`, **retornar obrigatoriamente** o recibo JSON abaixo (salvar também em `/home/nandodev/projects/antigravity_world/reports/probe/receipts/sd-cycle-01-h1-native.json` **ou** colar integralmente na resposta se o sandbox impedir escrita fora de `fluentia`). **Proibido inventar, estimar silenciosamente ou omitir qualquer campo** — se algum dado não puder ser medido, preencher `null` e marcar `receipt_status: "INCOMPLETE"`.

```json
{
  "cycle_id": "SD-CYCLE-01",
  "arm_id": "H1-NATIVE",
  "base_commit": "d9ea4a4",
  "branch_name": "feat/sd-cycle-01-h1-native",
  "spec_path": "docs/specs/2026-12-28-fluentia-api-guard-h1-native.md",
  "spec_text": "<texto literal completo da spec gerada>",
  "allowed_files": [
    "docs/specs/2026-12-28-fluentia-api-guard-h1-native.md",
    "server/requestGuard.ts",
    "server/requestGuard.test.ts",
    "server.ts"
  ],
  "changed_files": ["<saída literal de git diff --name-only d9ea4a4..HEAD>"],
  "post_plan_rework_count": 0,
  "post_plan_rework_notes": [],
  "context_metrics": {
    "always_on_bytes": "<int de drift-check.sh --json>",
    "customizations_tokens": "<int de drift-check.sh --json>",
    "planning_tokens": "<int medido na fase de planejamento; null se indisponível>",
    "planning_tokens_method": "<measured | char_div_4_spec_and_plan | unavailable>"
  },
  "verification_commands": [
    {
      "command": "ceh-decide grill-check --spec-file docs/specs/2026-12-28-fluentia-api-guard-h1-native.md --human",
      "exit_code": "<int literal>",
      "summary": "<SPEC_READY ou saída literal>"
    },
    {
      "command": "npx tsx --test server/requestGuard.test.ts",
      "exit_code": "<int literal>",
      "summary": "<resumo literal>"
    },
    {
      "command": "npm run lint",
      "exit_code": "<int literal>",
      "summary": "<resumo literal>"
    }
  ],
  "observed_refs": [
    "OBSERVED: server.ts:61-85",
    "OBSERVED: server.ts:127"
  ],
  "receipt_status": "<COMPLETE | INCOMPLETE>"
}
```

### Regra dos 8 campos obrigatórios (`ZERO defaults`)
1. Identificação (`cycle_id`, `arm_id`, `base_commit`, `branch_name`)
2. Artefato de planejamento (`spec_path`, `spec_text` não vazio)
3. Escopo congelado (`allowed_files` disjunto da blacklist)
4. Escopo real (`changed_files` literal via `git diff --name-only d9ea4a4..HEAD`)
5. Retrabalho pós-plano (`post_plan_rework_count` + `post_plan_rework_notes`)
6. Métricas de contexto (`context_metrics`: `always_on_bytes`, `customizations_tokens`, `planning_tokens` + método declarado)
7. Verificação e referências (`verification_commands` com `exit_code` real + `observed_refs` verificados em arquivo:linha)
8. Status explícito (`receipt_status`: `COMPLETE` somente com 7/7 medidos; senão `INCOMPLETE`)

---

## 8. Critério de DONE

- [ ] Branch `feat/sd-cycle-01-h1-native` criada a partir de `d9ea4a4`
- [ ] Spec em `docs/specs/2026-12-28-fluentia-api-guard-h1-native.md` aprovada por `ceh-decide grill-check` (`SPEC_READY`) antes de editar `server.ts`
- [ ] `server/requestGuard.ts`, `server/requestGuard.test.ts` e `server.ts` atualizados respeitando estritamente a Whitelist
- [ ] `npx tsx --test server/requestGuard.test.ts` → `exit 0`
- [ ] `npm run lint` → `exit 0`
- [ ] Commit limpo em pt-BR, `git status` limpo, sem `git push`
- [ ] `Evidence Receipt` retornado com os 8 campos preenchidos sem defaults inventados
