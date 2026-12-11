#!/usr/bin/env python3
"""Testes unitarios e de integracao para dashboard/server.py."""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from dashboard import server


def init_git_repo(repo_dir: Path) -> str:
    subprocess.run(["git", "init", "-b", "dev"], cwd=repo_dir, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo_dir, check=True)
    subprocess.run(["git", "config", "user.name", "Test User"], cwd=repo_dir, check=True)
    (repo_dir / "README.md").write_text("# Test Repo\n", encoding="utf-8")
    subprocess.run(["git", "add", "README.md"], cwd=repo_dir, check=True)
    subprocess.run(["git", "commit", "-m", "chore: initial commit"], cwd=repo_dir, check=True, capture_output=True)
    res = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo_dir, check=True, capture_output=True, text=True)
    return res.stdout.strip()


class DashboardServerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_root = Path(tempfile.mkdtemp()).resolve()
        self.projects_dir = self.tmp_root / "projects"
        self.projects_dir.mkdir(parents=True)
        self.repo = self.projects_dir / "sample-app"
        self.repo.mkdir()
        self.head_sha = init_git_repo(self.repo)

        self.enh_dir = self.projects_dir / "antigravity-harness-enhancements"
        (self.enh_dir / "telemetry" / "runs").mkdir(parents=True)
        (self.enh_dir / "rules").mkdir(parents=True)
        self.core_dir = self.projects_dir / "clearer-engineering-harness"
        (self.core_dir / "clearer-engineering" / "rules").mkdir(parents=True)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp_root, ignore_errors=True)

    def test_detect_environment_mapping(self) -> None:
        self.assertEqual(server.detect_environment("dev")["name"], "DEV")
        self.assertEqual(server.detect_environment("dev/feat-x")["gate"], "ALLOW")
        self.assertEqual(server.detect_environment("staging")["name"], "HOMOLOGACAO")
        self.assertEqual(server.detect_environment("homolog")["tone"], "orange")
        self.assertEqual(server.detect_environment("main")["name"], "PRODUCAO")
        self.assertEqual(server.detect_environment("main")["gate"], "DENY")

    def test_resolve_project_dir_blocks_traversal(self) -> None:
        resolved = server.resolve_project_dir(str(self.repo), self.projects_dir, self.repo)
        self.assertEqual(resolved, self.repo.resolve())

        with self.assertRaises(PermissionError):
            server.resolve_project_dir("../../etc", self.projects_dir, self.repo)

        outside = self.tmp_root / "outside-git"
        outside.mkdir()
        init_git_repo(outside)
        with self.assertRaises(PermissionError):
            server.resolve_project_dir(str(outside), self.projects_dir, self.repo)

    def test_ci_certificate_and_dirty_worktree(self) -> None:
        ceh_dir = self.repo / ".ceh"
        ceh_dir.mkdir()
        (ceh_dir / "last-ci-run.json").write_text(
            json.dumps(
                {
                    "commit_hash": self.head_sha,
                    "status": "PASS",
                    "exit_code": 0,
                    "canonical_verified": True,
                    "command": "pytest -q",
                    "timestamp": "2026-12-10T00:00:00Z",
                }
            ),
            encoding="utf-8",
        )

        state_clean = server.collect_dashboard_state(
            self.repo, self.projects_dir, self.enh_dir, self.core_dir
        )
        self.assertEqual(state_clean["ci_certificate"]["pre_push_gate"], "LIBERADO")
        self.assertTrue(state_clean["ci_certificate"]["matches_head"])

        (self.repo / "README.md").write_text("# Dirty\n", encoding="utf-8")
        state_dirty = server.collect_dashboard_state(
            self.repo, self.projects_dir, self.enh_dir, self.core_dir
        )
        self.assertEqual(state_dirty["ci_certificate"]["pre_push_gate"], "BLOQUEADO")
        self.assertEqual(state_dirty["git"]["dirty_count"], 1)

    def test_telemetry_and_experience_parsers_handle_malformed_lines(self) -> None:
        runs_file = self.enh_dir / "telemetry" / "runs" / "2026-12-10-test.jsonl"
        runs_file.write_text(
            "\n".join(
                [
                    '{"ts":"2026-12-10T01:00:00Z","tool":"run_command","decision":"allow","latency_ms":12.5,"stage":"elo3_1"}',
                    "{linha_quebrada_nao_json",
                    '{"ts":"2026-12-10T01:01:00Z","tool":"run_command","decision":"deny","latency_ms":5.5,"stage":"elo1"}',
                ]
            ),
            encoding="utf-8",
        )
        tel = server.read_latest_telemetry(self.enh_dir)
        self.assertTrue(tel["available"])
        self.assertEqual(tel["total"], 2)
        self.assertEqual(tel["allow"], 1)
        self.assertEqual(tel["deny"], 1)
        self.assertEqual(tel["avg_latency_ms"], 9.0)

        (self.enh_dir / "EXPERIENCE.md").write_text(
            "# EXPERIENCE\n### `OPT-001` — Teste A\n### `HOOK-OPT-03` — Teste B\n",
            encoding="utf-8",
        )
        exp = server.read_experience_memory(self.enh_dir)
        self.assertEqual(exp["count"], 2)
        self.assertEqual(exp["entries"][0]["id"], "OPT-001")

    def test_feature_patch_and_gate_self_healing(self) -> None:
        git_info = server.parse_git_info(self.repo)
        updated = server.apply_feature_patch(
            self.repo,
            {"feature_name": "Auth Multi-Tenant", "stage": "REVIEW", "risk_dial": "HIGH"},
            git_info,
        )
        self.assertEqual(updated["feature_name"], "Auth Multi-Tenant")
        self.assertEqual(updated["stage"], "REVIEW")
        self.assertEqual(updated["risk_dial"], "HIGH")
        self.assertFalse(updated["auto_detected"])

        rejected = server.apply_gate_decision(
            self.repo,
            {"action": "reject", "note": "Faltou teste de borda"},
            git_info,
        )
        self.assertEqual(rejected["stage"], "IMPLEMENT")
        self.assertEqual(rejected["review_history"][-1]["decision"], "rejected")
        self.assertTrue(any("Self-Healing" in ls["text"] for ls in rejected["lessons"]))
        self.assertTrue(any("Self-Healing" in t["title"] for t in rejected["tasks"]))

    def test_measure_always_on_budget_ignores_glob_and_model_decision_rules(self) -> None:
        (self.core_dir / "clearer-engineering" / "rules" / "AGENTS.md").write_text(
            "---\ntrigger: always_on\n---\n# Core\n", encoding="utf-8"
        )
        (self.enh_dir / "rules" / "guardrails-safety.md").write_text(
            "---\ntrigger: always_on\n---\n# Guard\n", encoding="utf-8"
        )
        (self.enh_dir / "rules" / "macos-symlink-resolution.md").write_text(
            "---\ntrigger: glob\nglobs: \"*test*.py\"\n---\n# Scoped rule with lots of bytes\n" * 10,
            encoding="utf-8",
        )
        budget = server.measure_always_on_budget(self.core_dir, self.enh_dir)
        expected_core = (self.core_dir / "clearer-engineering" / "rules" / "AGENTS.md").stat().st_size
        expected_enh = (self.enh_dir / "rules" / "guardrails-safety.md").stat().st_size
        self.assertEqual(budget["core_bytes"], expected_core)
        self.assertEqual(budget["enhancements_bytes"], expected_enh)
        self.assertEqual(budget["total_bytes"], expected_core + expected_enh)
        self.assertTrue(budget["within_budget"])

    def test_resolve_core_dir_supports_canonical_and_legacy_names(self) -> None:
        self.assertEqual(server.resolve_core_dir(self.projects_dir), self.core_dir)
        canonical = self.projects_dir / "antigravity-clearer-engineering-harness"
        canonical.mkdir()
        self.assertEqual(server.resolve_core_dir(self.projects_dir), canonical)


if __name__ == "__main__":
    unittest.main()
