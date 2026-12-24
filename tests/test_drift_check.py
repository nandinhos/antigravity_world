#!/usr/bin/env python3
"""Testes determinísticos somente leitura para as checagens 7-9 de scripts/drift-check.sh."""

from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent.parent / "scripts" / "drift-check.sh"


def _make_exec(path: Path, body: str = "#!/usr/bin/env bash\nexit 0\n") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)


def _init_git_repo(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "-C", str(path), "init", "-q"], check=True)


class DriftCheckWave5Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.home = self.tmp / "home"
        self.projects = self.tmp / "projects"

        # Estrutura mínima para Checks 1-6 passarem
        self.core = self.projects / "clearer-engineering-harness"
        self.enh = self.projects / "antigravity-harness-enhancements"
        self.bench = self.projects / "benchmark-antigravity"
        for repo in (self.core, self.enh, self.bench):
            _init_git_repo(repo)

        (self.enh / "hooks").mkdir(parents=True)
        (self.enh / "hooks" / "hooks_dispatcher.py").write_text("# clean\n", encoding="utf-8")

        core_rules = self.core / "clearer-engineering" / "rules"
        enh_rules = self.enh / "rules"
        rt_core_rules = self.home / ".gemini" / "config" / "plugins" / "clearer-engineering" / "rules"
        rt_enh_rules = self.home / ".gemini" / "config" / "rules"
        for d in (core_rules, enh_rules, rt_core_rules, rt_enh_rules):
            d.mkdir(parents=True, exist_ok=True)

        (core_rules / "AGENTS.md").write_text("---\ntrigger: always_on\n---\nCore rule\n", encoding="utf-8")
        (rt_core_rules / "AGENTS.md").write_text("---\ntrigger: always_on\n---\nCore rule\n", encoding="utf-8")
        (enh_rules / "guardrails-safety.md").write_text("---\ntrigger: always_on\n---\nGuard\n", encoding="utf-8")
        (rt_enh_rules / "guardrails-safety.md").write_text("---\ntrigger: always_on\n---\nGuard\n", encoding="utf-8")

        api_rel = Path("clearer-engineering/scripts/ceh_core/api.py")
        (self.core / api_rel).parent.mkdir(parents=True, exist_ok=True)
        (self.core / api_rel).write_text("API_VERSION = '1.0'\n", encoding="utf-8")
        rt_api = self.home / ".gemini" / "config" / "plugins" / "clearer-engineering" / "scripts" / "ceh_core" / "api.py"
        rt_api.parent.mkdir(parents=True, exist_ok=True)
        rt_api.write_text("API_VERSION = '1.0'\n", encoding="utf-8")

        (self.home / ".gemini" / "config" / "hooks.json").write_text("{}", encoding="utf-8")
        (self.home / ".gemini" / "config" / "mcp_config.json").write_text(
            json.dumps({"mcpServers": {"context-mode": {}, "dev-memory": {}}}), encoding="utf-8"
        )
        _make_exec(self.home / ".gemini" / "antigravity" / "bin" / "dummy")
        _make_exec(self.home / ".local" / "bin" / "rtk")
        _make_exec(self.home / ".local" / "bin" / "agy")
        (self.home / ".gemini" / "config" / "skills").mkdir(parents=True, exist_ok=True)

        self.env = dict(os.environ)
        self.env["HOME"] = str(self.home)
        self.env["ANTIGRAVITY_PROJECTS_DIR"] = str(self.projects)
        self.env["PATH"] = f"{self.home / '.local' / 'bin'}:{os.environ.get('PATH', '')}"

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _run_json(self) -> tuple[int, dict]:
        proc = subprocess.run(
            ["bash", str(SCRIPT_PATH), "--json"],
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )
        return proc.returncode, json.loads(proc.stdout)

    def test_clean_fixture_passes_all_9_checks(self) -> None:
        # Skill pequena + regra em subpasta declarada em rules.json
        sk = self.home / ".gemini" / "config" / "skills" / "ok-skill"
        sk.mkdir(parents=True)
        (sk / "SKILL.md").write_text("---\nname: ok-skill\ndescription: Small skill\n---\nBody\n", encoding="utf-8")

        nested = self.enh / ".agents" / "rules" / "sub" / "declared.md"
        nested.parent.mkdir(parents=True)
        nested.write_text("---\ntrigger: always_on\n---\n# declared\n", encoding="utf-8")
        (self.enh / ".agents" / "rules.json").write_text(
            json.dumps({"include": ["sub/declared.md"]}), encoding="utf-8"
        )

        rc, data = self._run_json()
        self.assertEqual(rc, 0)
        self.assertEqual(data["status"], "PASS")
        self.assertEqual(data["checks"]["rules_shallow_scan"]["status"], "PASS")
        self.assertEqual(data["checks"]["skill_md_limits"]["status"], "PASS")
        self.assertEqual(data["checks"]["token_budgets_20k"]["status"], "PASS")
        self.assertGreater(data["checks"]["token_budgets_20k"]["rules_block"]["tokens_est"], 0)
        self.assertGreater(data["checks"]["token_budgets_20k"]["customizations_block"]["tokens_est"], 0)
        self.assertEqual(
            data["checks"]["token_budgets_20k"]["customizations_block"]["breakdown"]["mcp_servers"]["count"], 2
        )

    def test_detects_orphan_subdir_rule(self) -> None:
        orphan = self.enh / ".agents" / "rules" / "nested" / "hidden.md"
        orphan.parent.mkdir(parents=True)
        orphan.write_text("# silently ignored by Antigravity\n", encoding="utf-8")

        rc, data = self._run_json()
        self.assertEqual(rc, 1)
        c7 = data["checks"]["rules_shallow_scan"]
        self.assertEqual(c7["status"], "FAIL")
        self.assertEqual(len(c7["orphan_subdir_rules"]), 1)
        self.assertEqual(c7["orphan_subdir_rules"][0]["relative"], "nested/hidden.md")

    def test_skill_md_warn_and_fail_thresholds(self) -> None:
        sk_warn = self.home / ".gemini" / "config" / "skills" / "warn-skill"
        sk_warn.mkdir(parents=True)
        (sk_warn / "SKILL.md").write_text(
            "---\nname: warn-skill\ndescription: Warn\n---\n" + ("a" * 22500), encoding="utf-8"
        )
        rc, data = self._run_json()
        self.assertEqual(rc, 0)
        self.assertEqual(data["checks"]["skill_md_limits"]["status"], "WARN")
        self.assertEqual(len(data["checks"]["skill_md_limits"]["warn_skills"]), 1)

        sk_fail = self.home / ".gemini" / "config" / "skills" / "fail-skill"
        sk_fail.mkdir(parents=True)
        (sk_fail / "SKILL.md").write_text(
            "---\nname: fail-skill\ndescription: Fail lines\n---\n" + ("line\n" * 805), encoding="utf-8"
        )
        rc2, data2 = self._run_json()
        self.assertEqual(rc2, 1)
        self.assertEqual(data2["checks"]["skill_md_limits"]["status"], "FAIL")
        self.assertEqual(len(data2["checks"]["skill_md_limits"]["fail_skills"]), 1)

    def test_token_budgets_separate_rules_and_customizations(self) -> None:
        # Excede 20K tokens apenas no bloco Rules (> 80000 bytes)
        rt_enh_rules = self.home / ".gemini" / "config" / "rules"
        (rt_enh_rules / "huge.md").write_text("---\ntrigger: always_on\n---\n" + ("x" * 82000), encoding="utf-8")

        rc, data = self._run_json()
        self.assertEqual(rc, 1)
        c9 = data["checks"]["token_budgets_20k"]
        self.assertEqual(c9["status"], "FAIL")
        self.assertEqual(c9["rules_block"]["status"], "FAIL")
        self.assertEqual(c9["customizations_block"]["status"], "PASS")

    def test_manifest_declared_nested_rule_counted_in_token_budget(self) -> None:
        nested = self.enh / ".agents" / "rules" / "sub" / "large.md"
        nested.parent.mkdir(parents=True)
        nested.write_text("---\ntrigger: always_on\n---\n" + ("y" * 81000), encoding="utf-8")
        (self.enh / ".agents" / "rules.json").write_text(
            json.dumps({"include": ["sub/large.md"]}), encoding="utf-8"
        )

        rc, data = self._run_json()
        self.assertEqual(rc, 1)
        self.assertEqual(data["checks"]["rules_shallow_scan"]["status"], "PASS")
        c9 = data["checks"]["token_budgets_20k"]
        self.assertEqual(c9["rules_block"]["status"], "FAIL")
        self.assertGreater(c9["rules_block"]["tokens_est"], 20000)

    def test_skill_md_upstream_info_is_non_blocking(self) -> None:
        # > 500 linhas mas < 22000 B: status PASS (exit 0), reportado em upstream_info
        sk_lines = self.home / ".gemini" / "config" / "skills" / "info-lines-skill"
        sk_lines.mkdir(parents=True)
        (sk_lines / "SKILL.md").write_text(
            "---\nname: info-lines-skill\ndescription: Many short lines\n---\n" + ("x\n" * 520),
            encoding="utf-8",
        )
        # > 20000 B (~5125 tokens) mas < 22000 B: status PASS (exit 0), reportado em upstream_info
        sk_tokens = self.home / ".gemini" / "config" / "skills" / "info-tokens-skill"
        sk_tokens.mkdir(parents=True)
        (sk_tokens / "SKILL.md").write_text(
            "---\nname: info-tokens-skill\ndescription: Above 5k est tokens\n---\n" + ("a" * 20500),
            encoding="utf-8",
        )

        rc, data = self._run_json()
        self.assertEqual(rc, 0)
        self.assertEqual(data["status"], "PASS")
        c8 = data["checks"]["skill_md_limits"]
        self.assertEqual(c8["status"], "PASS")
        self.assertEqual(c8["warn_skills"], [])
        self.assertEqual(c8["fail_skills"], [])
        ui = c8["upstream_info"]
        self.assertEqual(ui["info_lines_limit"], 500)
        self.assertEqual(ui["info_tokens_limit"], 5000)
        by_name = {Path(item["path"]).parent.name: item for item in ui["info_skills"]}
        self.assertIn("info-lines-skill", by_name)
        self.assertIn("lines>500", by_name["info-lines-skill"]["reasons"])
        self.assertIn("info-tokens-skill", by_name)
        self.assertIn("tokens_est>5000", by_name["info-tokens-skill"]["reasons"])

    def test_detects_invalid_rule_trigger_frontmatter(self) -> None:
        rt_enh_rules = self.home / ".gemini" / "config" / "rules"
        (rt_enh_rules / "bad-trigger.md").write_text(
            "---\ntrigger: invalido\n---\nRegra com trigger fora do enum oficial\n",
            encoding="utf-8",
        )
        (rt_enh_rules / "no-frontmatter.md").write_text(
            "# Regra sem frontmatter YAML\n",
            encoding="utf-8",
        )

        rc, data = self._run_json()
        self.assertEqual(rc, 1)
        c7 = data["checks"]["rules_shallow_scan"]
        self.assertEqual(c7["status"], "FAIL")
        errs = c7["frontmatter_errors"]
        self.assertEqual(len(errs), 2)
        by_name = {Path(item["file"]).name: item for item in errs}
        self.assertIn("bad-trigger.md", by_name)
        self.assertIn("no-frontmatter.md", by_name)

    def test_detects_skill_top_level_version_and_non_string_compatibility(self) -> None:
        sk = self.home / ".gemini" / "config" / "skills" / "legacy-fm-skill"
        sk.mkdir(parents=True)
        (sk / "SKILL.md").write_text(
            "---\nname: legacy-fm-skill\ndescription: Skill com frontmatter legado\n"
            "version: 2.0.0\ncompatibility:\n  - antigravity\n  - claude-code\n---\nBody\n",
            encoding="utf-8",
        )

        rc, data = self._run_json()
        self.assertEqual(rc, 0)
        c8 = data["checks"]["skill_md_limits"]
        warnings = c8["frontmatter_warnings"]
        self.assertTrue(len(warnings) >= 2)
        reasons = {w["reason"] for w in warnings}
        self.assertIn("top_level_version", reasons)
        self.assertIn("non_string_compatibility", reasons)

    def test_detects_skill_missing_name_or_description(self) -> None:
        sk = self.home / ".gemini" / "config" / "skills" / "incomplete-skill"
        sk.mkdir(parents=True)
        (sk / "SKILL.md").write_text(
            "---\nname: incomplete-skill\n---\nBody sem description\n",
            encoding="utf-8",
        )

        rc, data = self._run_json()
        self.assertEqual(rc, 1)
        c8 = data["checks"]["skill_md_limits"]
        self.assertEqual(c8["status"], "FAIL")
        errors = c8["frontmatter_errors"]
        self.assertEqual(len(errors), 1)
        self.assertEqual(Path(errors[0]["path"]).parent.name, "incomplete-skill")
        self.assertIn("missing_description", errors[0]["reasons"])

    def test_reports_mcp_eager_servers_info(self) -> None:
        (self.home / ".gemini" / "config" / "mcp_config.json").write_text(
            json.dumps({
                "mcpServers": {
                    "context-mode": {"eager": True},
                    "dev-memory": {"eager": False},
                }
            }),
            encoding="utf-8",
        )

        rc, data = self._run_json()
        self.assertEqual(rc, 0)
        self.assertEqual(data["status"], "PASS")
        mcp_info = data["checks"]["token_budgets_20k"]["customizations_block"]["breakdown"]["mcp_servers"]
        self.assertEqual(mcp_info["eager_servers"], ["context-mode"])

    def test_accepts_rule_trigger_with_inline_yaml_comment_and_quotes(self) -> None:
        rt_enh_rules = self.home / ".gemini" / "config" / "rules"
        (rt_enh_rules / "commented.md").write_text(
            "---\ntrigger: always_on # load every session\n---\nRegra valida com comentario\n",
            encoding="utf-8",
        )
        (rt_enh_rules / "quoted-comment.md").write_text(
            '---\ntrigger: "model_decision" # sob demanda\n---\nRegra valida com aspas\n',
            encoding="utf-8",
        )

        rc, data = self._run_json()
        self.assertEqual(rc, 0)
        c7 = data["checks"]["rules_shallow_scan"]
        self.assertEqual(c7["status"], "PASS")
        self.assertEqual(c7["frontmatter_errors"], [])

    def test_text_output_renders_frontmatter_errors(self) -> None:
        rt_enh_rules = self.home / ".gemini" / "config" / "rules"
        (rt_enh_rules / "bad-trigger.md").write_text(
            "---\ntrigger: invalido\n---\nRegra invalida\n",
            encoding="utf-8",
        )
        sk = self.home / ".gemini" / "config" / "skills" / "no-desc-skill"
        sk.mkdir(parents=True)
        (sk / "SKILL.md").write_text(
            "---\nname: no-desc-skill\n---\nBody sem description\n",
            encoding="utf-8",
        )

        proc = subprocess.run(
            ["bash", str(SCRIPT_PATH)],
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 1)
        self.assertIn("bad-trigger.md", proc.stdout)
        self.assertIn("invalid_trigger:invalido", proc.stdout)
        self.assertIn("no-desc-skill", proc.stdout)
        self.assertIn("missing_description", proc.stdout)


if __name__ == "__main__":
    unittest.main()
