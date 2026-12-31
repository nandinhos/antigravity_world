# HANDOFF — onda8-release-v2.5.0 — 2026-12-30 20:50

**Destinatário:** Hub `antigravity_world` (qualquer LLM/harness receptor)
**Gerado por:** Antigravity (execução Onda 8 + promoção Enterprise `v2.5.0`)
**Projeto:** `clearer-engineering-harness` (`/home/nandodev/projects/clearer-engineering-harness`)

## 1. Estado
- Status: **completo** (Onda 8 + release `v2.5.0` promovidas em `main`, tagueadas e instaladas globalmente)
- Última atividade: Revisão dos achados P2 do Codex Review nos PRs #51/#53/#54/#55, correção em TDD (`RED -> GREEN`), promoção `dev -> staging -> main`, tag anotada `v2.5.0`, reinstalação global via `install.sh` e validação `ceh-doctor.sh` (`151/151` byte a byte)
- Commits e PRs (`OBSERVED`):
  - `b6953d2` — base anterior em `dev` (`Merge pull request #50 from nandinhos/feat/onda-7-clearer-grill`)
  - `564e4d7` — `feat (ceh): implementar Fase A da Onda 8 (snapshot, filtro e bench)` (`feat/onda-8-agy-fast-patterns`)
  - `d5f4591` — `Merge pull request #51 from nandinhos/feat/onda-8-agy-fast-patterns` (`dev`)
  - `0c08557` — `chore (release): preparar versao v2.5.0 (Ondas 7 e 8)` (`chore/release-2.5.0`)
  - `b868bde` — `Merge pull request #52 from nandinhos/chore/release-2.5.0` (`dev`)
  - `c54429a` — `Merge pull request #53 from nandinhos/dev` (`staging` — 1a promoção)
  - `88b108e` — `fix (onda8): corrigir 3 achados P2 da revisao Codex` (`fix/onda-8-codex-p2`)
  - `c1a265b` — `fix (bench): descobrir transcripts do agy CLI sem duplicar sessoes` (`fix/onda-8-codex-p2`)
  - `6b68205` — `fix (bench): preservar match por code quando error.message e generica` (`fix/onda-8-codex-p2`)
  - `06f78c0` — `Merge pull request #55 from nandinhos/fix/onda-8-codex-p2` (`dev`)
  - `2ea3d27` — `Merge pull request #56 from nandinhos/dev` (`staging` — 2a promoção com correções P2)
  - `38db54b` — `Merge pull request #54 from nandinhos/staging` (`main` — release `v2.5.0`)
  - Tag anotada `v2.5.0` (`34d1a3ed0522c84aaf031f73314598846b72a870` -> `38db54b2a6b2543d8d3c3f88c0528446760d9c8d`)
- Evidências de validação (`OBSERVED` na sessão de release):
  - `bash clearer-engineering/tests/run-all-tests.sh --full` (Fase A, `564e4d7`): `87/87 PASS`, `0` falhas, `148s`, exit `0`.
  - `bash clearer-engineering/scripts/test-runner.sh` (`6b68205`): `81/81 PASS` (tier `core`), `canonical_verified: true`, `75s`, exit `0`, `.ceh/last-ci-run.log` e spill `0600` íntegros (`21887 B` na validação da Fase B).
  - PR #54 (`2ea3d27`): `12/12` checks GitHub verdes (incluindo `CEH Deep Audit (Mutation & Differential Fuzz)`), `2 skipped`, `0 failing`.
  - PR #55 (`6b68205`) e PR #56 (`06f78c0`): `6/6` e `11/11` checks GitHub verdes, zero comentários pendentes no PR #56.
  - Pacote global instalado (`~/.gemini/config/plugins/clearer-engineering/`): `150` arquivos no pacote, SHA-256 `6c69afe4e5825a794fa75bc61c7ff3ef692510545dab9459689f0078b4094bb7`; `agy plugin validate` (`skills 12 · agents 6 · rules 7 · hooks 3 · mcpServers 0 · sidecars 0 · themes 0` — `Validation passed`); `ceh-doctor.sh --self-check` (`SUCESSO`, `Rules <= 24.000 B: OK`); `ceh-doctor.sh --verify .` (`SUCESSO`, `151/151` arquivos byte a byte).
  - Smoke tests isolados da Fase A (`/tmp/ceh-onda8-stage`, removido após promoção): `7/7 PASS` (`snapshot 239 B`, `test-runner.sh` exit real `4`, stdout `9432 B`, `.ceh/last-ci-run.log` bruto `33524 B`, `ceh-doctor.sh`/`preflight.sh` emitindo `[WARN]` não-bloqueante para rule de `24001 B`).

## 2. Tarefa
Registrar formalmente no hub `antigravity_world` a conclusão da **Onda 8** e da release **`v2.5.0`** (que consolida Ondas 6, 7, 8 e as 4 correções P2 + refinamento `err_matched` do Codex Review), atualizando backlog/roadmap/matriz de paridade conforme convenção do hub.

Resumo técnico do que foi entregue no Core (`clearer-engineering-harness` `v2.5.0`):
1. **`scripts/ceh-session-snapshot.py`** (hook `SessionStart` registrado em `hooks.json`, `timeout: 5s`): snapshot read-only `<= 1.500 B` UTF-8, circuit-breaker `250 ms`, `HARDENED_GIT_BASE_ARGS` local, reúso de `ceh_core.environment.detect_environment`, skip-list (`isSubagent`/`subagent`, `$HOME`, `/`, `/tmp`, `~/.gemini`), layout nível 1–2, leitura segura de manifestos (`package.json`, `composer.json`, `Makefile`, `pyproject.toml`), `status: unavailable` quando `git status --short` falha/estoura timeout, e detector `detect_oversized_rules()` / `--check-rules` (`os.lstat`, sem seguir symlinks) integrado como `[WARN]` não-bloqueante em `ceh-doctor.sh` e `preflight.sh`.
2. **`scripts/ceh_output_filter.py`** (biblioteca + CLI): truncamento UTF-8 Head-Tail, `water_fill_budgets`, spill seguro (`O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW`, `0o600`, `2 MiB`, TTL `24h`, FIFO `20` arquivos) e `hydrate_error_context` (`±2` linhas, blocklist de sensíveis/binários/paths fora de `cwd`, `os.O_NONBLOCK` + `os.fstat` `S_ISREG` contra FIFOs, sem duplicar code frames já presentes).
3. **`scripts/test-runner.sh`** (`194` linhas, dentro do teto `200` do `doc-audit.py`): aplica `CI=1` somente quando `${CI+x}` está indefinido e `CEH_KEEP_ENV_CI != 1` (aviso `[CEH INFO]` explícito), preserva qualquer `CI` definido (`""`, `0`, `false`, `1`), filtra apenas stdout inline (fallback `cat`) e mantém `.ceh/last-ci-run.log` bruto integral.
4. **`scripts/ceh_bench.py`** + alias `ceh-bench` (`config/aliases.sh` com paridade estrita em `scripts/ceh-help.sh`): análise e comparação offline read-only de `transcript.jsonl` / `transcript_full.jsonl` cobrindo `~/.gemini/antigravity/brain`, `~/.gemini/antigravity-ide/brain` e `~/.gemini/antigravity-cli/brain` (sem duplicar sessões), contagem única de erros estruturados SSE/rede preservando matches por `code` mesmo com `error.message` genérica.
5. **`rules/AGENTS.md`** (`4.799 B`, `+321 B`): regras curtas de higiene de imagem (`>150k`), higiene de Prompt Cache e reúso do snapshot `SessionStart`, mantendo `trigger: always_on` e `Ponytail UX`.
6. **Documentação de release `v2.5.0`**: `plugin.json` (`2.5.0`), `CHANGELOG.md` (`[2.5.0] - 2026-12-30` consolidando Onda 7 `PR #50` e Onda 8 `PR #51`), `README.md` / `README_PT.md` (`v2.5.0`, badge `87/87`, comando `ceh-bench`), `clearer-engineering/README*.md` (`ceh-bench`) e `docs/plano-validacao-revisao-conselho-seniors.md` (`87/87`).
7. **Testes BDD novos**: `test_session_snapshot.py` (`7/7`), `test_output_filter.py` (`8/8`), `test_ceh_bench.py` (`5/5`), registrados em `tests/run-all-tests.sh` (#52, #53, #54).

## 3. Constraints obrigatórios
- Runtime/comando base: `python3` (`>= 3.9`, apenas stdlib) e POSIX `sh`/`bash` (zero dependências externas).
- Suíte canônica (`.ceh/config.json`): `bash clearer-engineering/tests/run-all-tests.sh` (`--full` para `87/87`; `doc-audit.py` exige contagem sincronizada em `docs/plano-validacao-revisao-conselho-seniors.md`).
- Portas: não aplicável (CLI/hooks locais, zero servidor/rede).
- Binários disponíveis (`OBSERVED`): `sh`, `git`, `sha256sum`, `python3` (`3.12.3`), `bash`, `rtk`, `gh`, `agy`.
- Variáveis de ambiente suportadas pelos novos módulos:
  - `CEH_PLUGIN_DIR` (override em `ceh-doctor.sh`)
  - `CEH_WORKSPACE_DIR` (override em `ceh-doctor.sh --self-check`)
  - `CEH_KEEP_ENV_CI` (`1` desativa default `CI=1` em `test-runner.sh`)
  - `CEH_INLINE_MAX_BYTES` (default `8800`, mínimo `500`)
  - `CEH_NO_TRUNCATE` (`1` desativa truncamento inline)
  - `CEH_SPILL` (`0` desativa gravação de spill)
  - `CEH_CACHE_DIR` (override do diretório de cache para `spills/`)
- Topologia de branches: Enterprise (`dev -> staging -> main`); Pre-Push CI Gate obrigatório via `.ceh/last-ci-run.json`.
- NUNCA fazer:
  - Não alterar `~/.gemini/config/plugins/clearer-engineering/` manualmente (usar `install.sh` + `ceh-doctor.sh --verify`).
  - Não violar o teto de `200` linhas de `scripts/test-runner.sh` (`doc-audit.py`).
  - Não truncar, filtrar ou hidratar `.ceh/last-ci-run.log` (certificado de push exige saída bruta integral).
  - Não seguir symlinks em `detect_oversized_rules()` nem abrir alvos de hidratação sem `O_NONBLOCK` + `O_NOFOLLOW` + `fstat(S_ISREG)`.
  - Não criar servidor MCP novo, não portar `quick_outline`, não editar `GEMINI.md`/`.git/info/exclude` de workspaces, não usar `INK-Q`/`agy-fast` nem nomes internos de safety monitor / `dangerously-skip-permissions`.
  - Não commitar `Co-Authored-By`, emojis ou rodapés de IA (padrão obrigatório em pt-BR).

## 4. Enums e tipos válidos
Copiados literalmente do código em `main` (`38db54b`):
- `ceh-session-snapshot.py`:
  - `RULE_MAX_BYTES = 24_000`
  - `SNAPSHOT_MAX_BYTES = 1_500`
  - `MAX_STDIN_BYTES = 256 * 1024`
  - `STDIN_TIMEOUT_S = 1.0`
  - `SCAN_BUDGET_S = 0.250`
  - `GIT_TIMEOUT_S = 0.350`
  - `HARDENED_GIT_BASE_ARGS = ("--no-optional-locks", "-c", "core.fsmonitor=false", "-c", "core.quotePath=false", "-c", "diff.external=", "-c", "gpg.program=false", "-c", "gpg.openpgp.program=false", "-c", "gpg.ssh.program=false", "-c", "gpg.x509.program=false")`
  - `_ENV_LABEL_MAP = {"development": "DEV", "staging": "STAGING", "production": "PROD"}`
  - Status emitidos no snapshot: `status(<N>): ...` | `status: clean` | `status: unavailable`
- `ceh_output_filter.py`:
  - `DEFAULT_INLINE_MAX_BYTES = 8_800`
  - `MIN_INLINE_MAX_BYTES = 500`
  - `SPILL_MAX_FILE_BYTES = 2 * 1024 * 1024`
  - `SPILL_MAX_FILES = 20`
  - `SPILL_TTL_SECONDS = 86_400`
  - `MAX_HYDRATE_SITES = 3`
  - `HYDRATE_RADIUS = 2`
  - `MAX_SOURCE_BYTES = 512 * 1024`
  - `_SENSITIVE_EXACT = frozenset({".env", ".npmrc", ".netrc"})`
  - `_SENSITIVE_PREFIXES = (".env.", "id_rsa", "id_ed25519")`
  - `_SENSITIVE_SUFFIXES = (".pem", ".key", ".p12", ".pfx")`
- `ceh_bench.py`:
  - `_READ_TOOL_NAMES = frozenset({"read_file", "view_file", "read"})`
  - `_METRIC_KEYS = ("sessions", "turns", "tool_calls", "duplicate_reads", "gaps_over_60s", "output_spill_mentions", "sse_network_errors", "cache_hit_rate", "total_output_bytes", "skipped_lines")`
  - Raízes locais: `~/.gemini/antigravity/brain`, `~/.gemini/antigravity-ide/brain`, `~/.gemini/antigravity-cli/brain`
- `plugin.json`: `"version": "2.5.0"`
- `hooks.json`: `ceh-safety-gate` (`PreToolUse`), `ceh-stop-guard` (`Stop`), `ceh-session-snapshot` (`SessionStart`, `enabled: true`, `timeout: 5`)

## 5. Arquivos permitidos
Arquivos alterados na Onda 8 + release `v2.5.0`:
- `clearer-engineering/scripts/ceh-session-snapshot.py`
- `clearer-engineering/scripts/ceh_output_filter.py`
- `clearer-engineering/scripts/ceh_bench.py`
- `clearer-engineering/hooks.json`
- `clearer-engineering/scripts/test-runner.sh`
- `clearer-engineering/scripts/ceh-doctor.sh`
- `clearer-engineering/scripts/preflight.sh`
- `clearer-engineering/config/aliases.sh`
- `clearer-engineering/scripts/ceh-help.sh`
- `clearer-engineering/rules/AGENTS.md`
- `clearer-engineering/plugin.json`
- `clearer-engineering/tests/run-all-tests.sh`
- `clearer-engineering/tests/test_session_snapshot.py`
- `clearer-engineering/tests/test_output_filter.py`
- `clearer-engineering/tests/test_ceh_bench.py`
- `CHANGELOG.md`, `README.md`, `README_PT.md`, `clearer-engineering/README.md`, `clearer-engineering/README_PT.md`
- `docs/plano-validacao-revisao-conselho-seniors.md`

No hub `antigravity_world`:
- `reports/handoffs/2026-12-30-handoff-onda8-release-v2.5.0.md`
- `04-backlog-evolucao.md`
- `PARITY-MATRIX.md`

## 6. Arquivos proibidos
- `clearer-engineering/scripts/safety-gate.py`
- `clearer-engineering/scripts/ceh_core/engine.py`
- `clearer-engineering/tools/package.py`
- `evals/*`
- `~/.gemini/config/plugins/clearer-engineering/*` (edição direta; atualizar apenas via `install.sh`)
- `hooks_dispatcher.py` (global fora do repositório)
- `.ceh/last-ci-run.json` e `.ceh/last-ci-run.log` (gerados exclusivamente por `test-runner.sh`)

## 7. Critério de DONE
- [x] Fase A concluída clean-room com `87/87` testes (`--full`) e staging `/tmp/ceh-onda8-stage` aprovado (`7/7` smoke tests).
- [x] Fase B concluída (`PR #51 -> dev`, instalação global e `ceh-doctor.sh --verify`).
- [x] Todos os 4 achados P2 do Codex Review + refinamento `err_matched` reproduzidos e corrigidos com testes BDD (`PR #55 -> #56 -> #54`).
- [x] Release `v2.5.0` documentada (`plugin.json`, `CHANGELOG.md`, `README*.md`), promovida `dev -> staging -> main` (`38db54b`), tagueada (`v2.5.0`) e publicada no GitHub.
- [x] Plugin global reinstalado a partir de `main` (`6c69afe...`) e validado (`151/151` byte a byte, `agy plugin validate` OK).
- [x] `/tmp/ceh-onda8-stage` removido e working tree limpa em `dev`.
- [x] Persistir este handoff em `/home/nandodev/projects/antigravity_world/reports/handoffs/2026-12-30-handoff-onda8-release-v2.5.0.md`.
- [x] Atualizar backlog/status (`04-backlog-evolucao.md` / `PARITY-MATRIX.md`) no hub `antigravity_world`.

## 8. Decisões já tomadas
1. Detector `>24.000 B` em `ceh-doctor.sh` e `preflight.sh`: `[WARN]` não-bloqueante (exit `0`).
2. `test-runner.sh`: aplica `CI=1` apenas se `${CI+x}` estiver vazio e `CEH_KEEP_ENV_CI != 1`, com aviso `[CEH INFO]` explícito; preserva qualquer `CI` definido; `.ceh/last-ci-run.log` sempre bruto e integral.
3. `HARDENED_GIT_BASE_ARGS`: mantida localmente em `scripts/ceh-session-snapshot.py` (não extraída para `ceh_core/git.py`).
4. Promoção em 2 fases + esteira Enterprise completa (`dev -> staging -> main`): Fase A validada em `/tmp/ceh-onda8-stage` antes de qualquer merge/push/instalação global; release consolidada em `v2.5.0` (mantendo seção `[2.4.0]` intacta para Onda 6).
5. `ceh_bench.py`: prioriza `transcript.jsonl` quando ambos coexistem no mesmo diretório e usa `transcript_full.jsonl` como fallback (cobrindo `~/.gemini/antigravity-cli/brain` sem duplicar sessões).

## 9. Anti-patterns
- **FIFO / special file hang:** abrir alvos de hidratação sem `os.O_NONBLOCK` trava `test-runner.sh` indefinidamente antes de `fstat()`. Corrigido em `88b108e`.
- **Falso `status: clean`:** colapsar `None` (falha/timeout de `git status --short`) em `""` faz o snapshot mentir que a worktree está limpa. Corrigido em `88b108e` (`status: unavailable`).
- **Contagem dupla ou perda de match por `code` em `ceh_bench.py`:** reavaliar `error` já extraído duplica contagem; suprimir fallback só porque `error.message` é string não-vazia perde `code: ETIMEDOUT` com mensagem genérica. Corrigido em `88b108e` + `6b68205` (`err_matched`).
- **Esquecer `antigravity-cli/brain` e `transcript_full.jsonl`:** deixa `ceh-bench --local` retornando zero sessões para o CLI. Corrigido em `c1a265b`.
- **Teto de `200` linhas em `test-runner.sh` e contagem em `doc-audit.py`:** adicionar testes sem atualizar `docs/plano-validacao-revisao-conselho-seniors.md` (`84/84 -> 87/87`) ou ultrapassar `200` linhas em `test-runner.sh` reprova `run-all-tests.sh --full`.
- **Mergear PR de promoção antes de ler comentários do Codex Review:** o review do PR #53 chegou ~1 min após o merge automático pós-CI; sempre checar `pulls/<N>/comments` antes de mergear `staging -> main` (capturado a tempo antes de `PR #54`!).
- **Safety Gate com subshell em aspas duplas ou line continuation (`\`):** comandos com `"$(pwd)"` ou `\` de continuação de linha são bloqueados fail-closed; preferir `.`, scripts em `scratch/` ou comandos em linha única.

## 10. Próximos passos
1. Revisar e abrir PR da branch `docs/onda-8-release-v2.5.0` para `main` em `antigravity_world`.
2. Recarregar shell local (`source ~/.bashrc` ou `source ~/.zshrc`) para o alias `ceh-bench` em terminais já abertos e confirmar o hook `SessionStart` (`ceh-session-snapshot`, já observado ativo nesta sessão).
3. Opcional: limpar branches locais/remotas já mergeadas em `clearer-engineering-harness` (`feat/onda-8-agy-fast-patterns`, `chore/release-2.5.0`, `fix/onda-8-codex-p2`), alinhar `README.md`/`README_PT.md` do hub (`Onda 4` / `6/6` → estado atual) e adicionar `logo` ao `plugin.json` para silenciar o aviso informativo do `agy plugin validate`.
4. Opcional: rodar `ceh-bench analyze --local --recent 10 --json` após alguns dias de uso real da `v2.5.0` para comparar `cache_hit_rate`, `duplicate_reads` e `output_spill_mentions` antes/depois do snapshot e filtro.

---

## Adendo de Registro no Hub (`2026-12-31`, `OBSERVED`)
- **Branch de registro em `antigravity_world`:** `docs/onda-8-release-v2.5.0` (derivada de `main @ 1c6586a`).
- **Verificação local de `clearer-engineering-harness`:** `tag v2.5.0` (`34d1a3ed0522c84aaf031f73314598846b72a870`) → `main` (`38db54b2a6b2543d8d3c3f88c0528446760d9c8d`), `dev` (`06f78c0c38c15d43030531cc878f837b2152dd6b`), `staging` (`2ea3d27554bead737a298dc9c0a72775c3e681fd`); `plugin.json` em `"version": "2.5.0"`.
- **Integridade do plugin instalado:** `ceh-doctor.sh --verify /home/nandodev/projects/clearer-engineering-harness` → `SUCESSO (151/151 arquivos conferem byte-a-byte)`; `rules/AGENTS.md = 4.799 B`; `guardrails-safety.md = 988 B`; `hooks.json` registra `ceh-safety-gate`, `ceh-stop-guard` e `ceh-session-snapshot` (`SessionStart`, `enabled: true`, `timeout: 5`).
- **Hook `SessionStart` ao vivo:** snapshot `[CEH startup snapshot] ws=antigravity_world env=PROD branch=main status: clean ...` injetado na abertura desta sessão.
- **Saúde do hub (`drift-check.sh`):** `PASS 9/9 (exit 0)` — `always_on = 5.787 / 22.000 B`, `rules_block = 6.684 B (~1.671 / 20.000 tok)`, `customizations_block = 8.413 B (~2.104 / 20.000 tok)`, `agy 1.6.7`.
- **Nota de escopo:** as execuções de `run-all-tests.sh --full` (`87/87`), `test-runner.sh` (`81/81`) e checks GitHub (`PR #54/#55/#56`) não foram re-executadas nesta sessão documental; permanecem atribuídas às evidências da sessão de release acima.
