# HANDOFF — core-plugin-logo — 2026-12-31

**Destinatário:** Sessão aberta no workspace `/home/nandodev/projects/clearer-engineering-harness`
**Gerado por:** Antigravity (`antigravity_world` — branch `docs/hub-sync-v2.5.0-and-w7-05`)
**Projeto:** `clearer-engineering-harness`

## 1. Estado
- Base limpa (`OBSERVED`): branch `dev @ 06f78c0`, `staging @ 2ea3d27`, `main` / `tag v2.5.0 @ 38db54b`.
- As `7` branches locais e `6` remotas já mergeadas foram removidas; preservadas `dev`, `main`, `staging` e `origin/dev-security-opt-01-p01`.
- O logo oficial já está versionado no hub `antigravity_world` em:
  - `/home/nandodev/projects/antigravity_world/docs/img/Antigravity-World.svg` (`1.2 KB`, limpo: sem `<script>`, event handlers ou URLs externas)
  - `/home/nandodev/projects/antigravity_world/docs/img/Antigravity-World.png` (`23 KB`, `256x256 RGBA`)
- Motivo do handoff: o guardrail `[CEH WORKSPACE CONFINEMENT]` bloqueia `edit_file` no Core quando a sessão está aberta em `antigravity_world`.

## 2. Tarefa
Adicionar o logo vetorial `assets/logo.svg` ao plugin `clearer-engineering` (silenciando o aviso informativo `no logo` do `agy plugin validate`), garantindo que `tools/package.py` empacote `assets/`.

## 3. Constraints obrigatórios
- Derivar branch `chore/plugin-logo` a partir de `dev` (`06f78c0`).
- Seguir esteira Enterprise (`dev -> staging -> main`) e checar `pulls/<N>/comments` (Codex Review) antes de mergear `staging -> main`.
- Pre-Push CI Gate obrigatório: `bash clearer-engineering/tests/run-all-tests.sh --full` e `bash clearer-engineering/scripts/test-runner.sh` (`canonical_verified: true`) verdes no mesmo commit.
- Padrão de commits em pt-BR (`<prefixo> (<escopo>): <descrição <= 72 chars>` + bullets; sem emojis/co-autoria de IA).
- Não editar `~/.gemini/config/plugins/clearer-engineering/` manualmente (usar `install.sh` + `ceh-doctor.sh --verify`).

## 4. Valores e caminhos exatos
- Logo fonte: `/home/nandodev/projects/antigravity_world/docs/img/Antigravity-World.svg`
- Logo destino: `clearer-engineering/assets/logo.svg`
- Campo em `plugin.json`: `"logo": "assets/logo.svg"`
- Linha em `clearer-engineering/tools/package.py:94`:
  `for d in ["agents", "assets", "config", "profiles", "rules", "skills", "tests"]:`

## 5. Arquivos permitidos
- `clearer-engineering/assets/logo.svg` (novo — cópia fiel de `Antigravity-World.svg`)
- `clearer-engineering/tools/package.py` (adicionar `"assets"` em `package_antigravity()`)
- `clearer-engineering/plugin.json` (adicionar `"logo": "assets/logo.svg"`; bump `2.5.1` somente se for publicar nova tag)
- `clearer-engineering/tests/test_package.py` (asserts de `agy_manifest["logo"]` e existência de `assets/logo.svg` no pacote)
- `CHANGELOG.md` (apenas se houver bump `2.5.1`)

## 6. Arquivos proibidos
- `clearer-engineering/scripts/safety-gate.py`
- `clearer-engineering/scripts/ceh_core/engine.py`
- `clearer-engineering/hooks.json`
- `~/.gemini/config/plugins/clearer-engineering/*` (edição direta)

## 7. Critério de DONE
- [ ] `clearer-engineering/assets/logo.svg` idêntico byte a byte a `Antigravity-World.svg`.
- [ ] `tools/package.py` inclui `"assets"` em `package_antigravity()`.
- [ ] `plugin.json` contém `"logo": "assets/logo.svg"`.
- [ ] `tests/test_package.py` valida `plugin.json["logo"]` e presença de `assets/logo.svg` no pacote `antigravity`.
- [ ] `bash clearer-engineering/tests/run-all-tests.sh --full` → `exit 0`.
- [ ] `bash clearer-engineering/scripts/test-runner.sh` → `canonical_verified: true`.
- [ ] `agy plugin validate` no pacote gerado → `Validation passed` com `0` avisos.
- [ ] Promoção `dev -> staging -> main`, reinstalação via `install.sh` e `ceh-doctor.sh --verify` `SUCESSO`.

## 8. Decisões já tomadas
1. Usar o formato **SVG** (`1.2 KB`) no plugin em vez do PNG (`23 KB`), alinhado ao exemplo do `agy plugin validate` (`"logo": "assets/logo.svg"`).
2. Ambos os formatos (`SVG` e `PNG`) permanecem versionados no hub `antigravity_world/docs/img/`.

## 9. Anti-patterns
- **Não** adicionar `"logo": "assets/logo.svg"` sem adicionar `"assets"` em `tools/package.py:94` (quebraria o pacote instalado e `agy plugin validate`).
- **Não** reaproveitar a tag `v2.5.0` já publicada em `38db54b`.

## 10. Próximos passos
1. Abrir sessão em `/home/nandodev/projects/clearer-engineering-harness`.
2. Executar a implementação em `chore/plugin-logo`, validar com `--full` + `test-runner.sh` + `agy plugin validate` e abrir PR para `dev`.
3. Opcional: agrupar com a próxima release patch/minor caso não queira criar `v2.5.1` apenas pelo ícone.
