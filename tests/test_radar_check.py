#!/usr/bin/env python3
"""Testes unitarios para scripts/radar-check.py."""

from __future__ import annotations

import datetime
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent.parent / "scripts" / "radar-check.py"
SPEC = importlib.util.spec_from_file_location("radar_check", SCRIPT_PATH)
assert SPEC is not None and SPEC.loader is not None
radar_check = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(radar_check)


SAMPLE_CHANGELOG = """# Changelog

## Antigravity App

### [v2.39.0](/releases?tab=hub&version=2.39.0 "View release 2.39.0")

Latest

December 8, 2026

### Plugins 1.1.0, OpenTelemetry and consolidated permissions

*   Enabled Agent Plugins 1.1.0 support in the desktop app, including portable hooks.json hooks.
*   Added support for exporting OpenTelemetry traces and logs to your own collector.
*   Consolidated permission presets running inside the terminal sandbox.
*   Updated sidebar colors for dark mode.

## Antigravity CLI

### [v1.12.0](/releases?tab=hub&version=1.12.0 "View release 1.12.0")

December 7, 2026

### Faster CLI startup

*   Added MCP server validation command in CLI.
*   Fixed typo in help banner.
"""


class RadarCheckTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = Path(tempfile.mkdtemp()).resolve()

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_parse_changelog_filters_harness_bullets_and_surfaces(self) -> None:
        parsed = radar_check.parse_changelog(SAMPLE_CHANGELOG, max_releases_per_surface=2)
        self.assertIn("Antigravity App", parsed["surfaces"])
        self.assertIn("Antigravity CLI", parsed["surfaces"])

        app_rel = parsed["surfaces"]["Antigravity App"][0]
        self.assertEqual(app_rel["version"], "v2.39.0")
        self.assertEqual(app_rel["date"], "December 8, 2026")
        self.assertEqual(app_rel["total_bullets"], 4)
        self.assertEqual(len(app_rel["relevant_bullets"]), 3)

        cli_rel = parsed["surfaces"]["Antigravity CLI"][0]
        self.assertEqual(cli_rel["version"], "v1.12.0")
        self.assertEqual(len(cli_rel["relevant_bullets"]), 1)

    def test_aggregate_telemetry_calculates_p95_and_tolerates_corrupt_lines(self) -> None:
        enh = self.tmp_dir / "enh"
        runs = enh / "telemetry" / "runs"
        runs.mkdir(parents=True)
        (runs / "2026-12-10-test.jsonl").write_text(
            "\n".join(
                [
                    '{"ts":"2026-12-10T01:00:00Z","decision":"allow","latency_ms":10,"stage":"elo3_1","rule":null}',
                    "NOT_VALID_JSON",
                    '{"ts":"2026-12-10T01:01:00Z","decision":"deny","latency_ms":300,"stage":"elo1","rule":"rm_rf"}',
                    '{"ts":"2026-12-10T01:02:00Z","decision":"allow","latency_ms":20,"stage":"elo3_1","rule":null}',
                ]
            ),
            encoding="utf-8",
        )
        tel = radar_check.aggregate_telemetry(enh, days=7)
        self.assertTrue(tel["available"])
        self.assertEqual(tel["total"], 3)
        self.assertEqual(tel["deny"], 1)
        self.assertEqual(tel["p95_latency_ms"], 300.0)
        self.assertEqual(tel["top_rules"][0]["rule"], "rm_rf")

    def test_build_findings_and_html_xss_escaping(self) -> None:
        parsed = radar_check.parse_changelog(SAMPLE_CHANGELOG, max_releases_per_surface=1)
        parsed["surfaces"]["Antigravity App"][0]["headline"] = "<script>alert(1)</script>"
        drift = {
            "available": True,
            "status": "PASS",
            "checks": {
                "always_on_budget": {
                    "core_bytes": 19612,
                    "enhancements_bytes": 2298,
                    "total_bytes": 21910,
                    "limit_bytes": 22000,
                }
            },
        }
        links = [{"url": "https://example.invalid/404", "status": 404, "ok": False, "redirected": False, "final_url": "https://example.invalid/404"}]
        telemetry = {"available": True, "days": 7, "files_count": 1, "total": 10, "allow": 8, "deny": 2, "overwrite": 0, "avg_latency_ms": 20.0, "p95_latency_ms": 40.0, "stages": {"elo1": 2}, "top_rules": []}

        findings = radar_check.build_findings(
            changelog=parsed,
            surface_deltas={"Antigravity App": "NOVA_RELEASE"},
            llms_diff={"total": 5, "added": ["https://antigravity.google/docs/new.md"], "removed": []},
            link_checks=links,
            drift=drift,
            telemetry=telemetry,
        )
        cats = {f["category"] for f in findings}
        self.assertIn("PARIDADE_SUPERFICIE", cats)
        self.assertIn("OPORTUNIDADE_ANTI_OVER_SCAFFOLDING", cats)
        self.assertIn("LINK_ROT", cats)

        report = {
            "timestamp_utc": "2026-12-10T03:00:00Z",
            "timestamp_ptbr": "10/12/2026 00:00",
            "date_slug": "2026-12-10",
            "date_label": "2026-12-10_030000",
            "offline": False,
            "changelog": parsed,
            "surface_deltas": {"Antigravity App": "NOVA_RELEASE"},
            "llms": {"urls": [], "diff": {"total": 0, "added": [], "removed": []}},
            "link_checks": links,
            "drift": drift,
            "telemetry": telemetry,
            "experience_triggers": [{"id": "OPT-002", "title": "Scoped Guard", "trigger": "Native confinement"}],
            "findings": findings,
        }
        decision_entry = {
            "description": "Ciclo Teste PT-BR",
            "slug": "ciclo-teste",
            "date_ptbr": "10/12/2026 00:49",
            "topics": [
                {"id": "RADAR-01", "title": "Poda OK", "status": "implemented", "status_label": "IMPLEMENTADO", "summary": "OK", "evidence": "commit 1"},
                {"id": "RADAR-03", "title": "OTel fora", "status": "discarded", "status_label": "DESCARTADO", "summary": "YAGNI", "evidence": "Ponytail"},
            ],
        }
        rendered = radar_check.render_html_report(report, decision_entry=decision_entry)
        self.assertNotIn("<script>alert(1)</script>", rendered)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", rendered)
        self.assertIn("10/12/2026 00:00", rendered)
        self.assertIn("topic-implemented", rendered)
        self.assertIn("topic-discarded", rendered)

        rep_dir = self.tmp_dir / "reports" / "radar"
        rep_dir.mkdir(parents=True)
        (rep_dir / "2026-12-10_030000-radar-report.html").write_text("<html>old</html>", encoding="utf-8")
        out_file = rep_dir / "2026-12-10-radar-report.html"
        out_file.write_text(rendered, encoding="utf-8")
        (rep_dir / "decisions.json").write_text(
            json.dumps(
                {
                    "hidden_files": ["2026-12-10_030000-radar-report.html"],
                    "reports": {"2026-12-10-radar-report.html": decision_entry},
                }
            ),
            encoding="utf-8",
        )
        idx_file = radar_check.update_reports_index(rep_dir)
        self.assertTrue(idx_file.is_file())
        idx_txt = idx_file.read_text(encoding="utf-8")
        self.assertIn("2026-12-10-radar-report.html", idx_txt)
        self.assertNotIn("2026-12-10_030000-radar-report.html", idx_txt)
        self.assertIn("10/12/2026 00:49", idx_txt)
        self.assertIn("Ciclo Teste PT-BR", idx_txt)
        self.assertIn("topic-implemented", idx_txt)
        self.assertIn("topic-discarded", idx_txt)

    def test_format_ptbr_datetime(self) -> None:
        dt = datetime.datetime(2026, 12, 10, 0, 49)
        self.assertEqual(radar_check.format_ptbr_datetime(dt), "10/12/2026 00:49")

    def test_parse_local_agy_changelog_and_new_harness_findings(self) -> None:
        sample_local = """1.5.30:
· Improved shell command permission security by blocking prefix allow on execution-hijacking variables.
· Fixed PreToolUse hooks in hooks.json omitting decision returning deny instead of allow.
· Fixed built-in skills counting against the 20,000-token user customization budget.

1.5.29:
· Improved local credential security by writing mcp_config.json with owner-only 0600 permissions.
· Fixed file-permission matching across symlink loops and symlinked ancestors.
"""
        rels = radar_check.parse_local_agy_changelog(sample_local, max_releases=2)
        self.assertEqual(len(rels), 2)
        self.assertEqual(rels[0]["version"], "v1.5.30")
        self.assertEqual(rels[0]["total_bullets"], 3)
        self.assertGreater(
            radar_check._version_tuple("v1.5.30"),
            radar_check._version_tuple("v1.5.16"),
        )

        parsed = {
            "raw_bytes": 1000,
            "filtered_bytes": 300,
            "compression_pct": 70.0,
            "surfaces": {
                "Antigravity App": [
                    {
                        "version": "v2.40.0",
                        "release_path": "/releases?tab=hub&version=2.40.0",
                        "date": "December 11, 2026",
                        "headline": "Updates",
                        "total_bullets": 2,
                        "relevant_bullets": [
                            {"text": "Updated Marketplace plugin upgrades to keep plugins enabled.", "keywords": ["plugin"]},
                            {"text": "Fixed final reply folding when a hook notice appeared.", "keywords": ["hook"]},
                        ],
                    }
                ],
                "Antigravity CLI": rels,
            },
        }
        findings = radar_check.build_findings(
            changelog=parsed,
            surface_deltas={"Antigravity App": "NOVA_RELEASE", "Antigravity CLI": "NOVA_RELEASE"},
            llms_diff={"total": 1, "added": [], "removed": []},
            link_checks=[],
            drift={"available": True, "status": "PASS", "checks": {"always_on_budget": {"total_bytes": 20600, "limit_bytes": 22000}}},
            telemetry={"available": True, "days": 7, "files_count": 1, "total": 10, "allow": 10, "deny": 0, "overwrite": 0, "avg_latency_ms": 10.0, "p95_latency_ms": 20.0, "stages": {}, "top_rules": []},
        )
        titles = " | ".join(f["title"] for f in findings)
        self.assertIn("mcp_config.json para 0600", titles)
        self.assertIn("PreToolUse sem decision", titles)
        self.assertIn("20k tokens", titles)
        self.assertIn("env-hijack e bypass por symlink", titles)

    def test_decision2_pregate_happy_retry_and_fallback(self) -> None:
        urls = [
            "https://antigravity.google/docs/hooks-v2.md",
            "https://antigravity.google/learn/launch-brief.md",
            "https://antigravity.google/blog/release-notes-misc.md",
        ]

        # Happy path: classifica relevante vs incerto (baixa confianca) vs baixa prioridade
        def ok_transport(_url: str, payload: dict, _key: str, timeout: float) -> dict:
            self.assertEqual(payload["model"], "gemini-decision-2")
            self.assertLessEqual(timeout, 15.0)
            return {
                "answers": {
                    "url_0": {"noul": 0.91, "confidence": 0.94},
                    "url_1": {"noul": 0.22, "confidence": 0.58},
                    "url_2": {"noul": 0.18, "confidence": 0.89},
                }
            }

        res = radar_check.classify_radar_urls_with_decision2(urls, api_key="dummy-test-key", transport=ok_transport)
        self.assertEqual(res["status"], "OK")
        self.assertEqual(res["attempts"], 1)
        self.assertEqual(res["items"][0]["priority"], "RELEVANT")
        self.assertEqual(res["items"][1]["priority"], "UNCERTAIN")
        self.assertEqual(res["items"][2]["priority"], "LOW_PRIORITY")
        self.assertEqual(len(res["low_confidence_alerts"]), 1)
        self.assertEqual(res["low_confidence_alerts"][0]["url"], urls[1])

        # Retry policy: falha transitoria 1x, sucesso no retry #1 (attempts == 2)
        calls = {"n": 0}

        def flaky_transport(_url: str, _payload: dict, _key: str, _timeout: float) -> dict:
            calls["n"] += 1
            if calls["n"] == 1:
                raise TimeoutError("transient timeout")
            return {"answers": {"url_0": {"noul": 0.85, "confidence": 0.88}}}

        res_retry = radar_check.classify_radar_urls_with_decision2(
            [urls[0]], api_key="dummy-test-key", max_retries=5, transport=flaky_transport
        )
        self.assertEqual(res_retry["status"], "OK")
        self.assertEqual(res_retry["attempts"], 2)  # teto max_retries=1 respeitado

        # Falha persistente para em 2 tentativas (1 inicial + 1 retry)
        fail_calls = {"n": 0}

        def always_fail(_url: str, _payload: dict, _key: str, _timeout: float) -> dict:
            fail_calls["n"] += 1
            raise RuntimeError("boom")

        res_fail = radar_check.classify_radar_urls_with_decision2(
            [urls[0]], api_key="dummy-test-key", max_retries=10, transport=always_fail
        )
        self.assertEqual(res_fail["status"], "ERROR")
        self.assertEqual(fail_calls["n"], 2)
        self.assertEqual(res_fail["attempts"], 2)

        # Respostas malformadas (null, string nao numerica, bool, NaN, fora de [0, 1]) retornam ERROR seguro
        for bad_ans in (
            {"noul": None, "confidence": 0.9},
            {"noul": "abc", "confidence": 0.9},
            {"noul": True, "confidence": 0.9},
            {"noul": float("nan"), "confidence": 0.9},
            {"noul": 0.8, "confidence": None},
            {"noul": 1.25, "confidence": 0.9},
            {"noul": -0.05, "confidence": 0.9},
            {"noul": 0.5, "confidence": 1.5},
            {"noul": 0.5, "confidence": -0.1},
        ):
            def bad_transport(_url: str, _payload: dict, _key: str, _timeout: float, ans=bad_ans) -> dict:
                return {"answers": {"url_0": ans}}

            res_bad = radar_check.classify_radar_urls_with_decision2(
                [urls[0]], api_key="dummy-test-key", transport=bad_transport
            )
            self.assertEqual(res_bad["status"], "ERROR")
            self.assertEqual(res_bad["items"], [])

        # Sem chave e sem transport -> SKIPPED seguro
        orig = radar_check.os.environ.pop("GEMINI_API_KEY", None)
        try:
            res_skip = radar_check.classify_radar_urls_with_decision2([urls[0]])
            self.assertEqual(res_skip["status"], "SKIPPED")
            self.assertEqual(res_skip["attempts"], 0)
        finally:
            if orig is not None:
                radar_check.os.environ["GEMINI_API_KEY"] = orig

    def test_update_reports_index_groups_by_version_non_sequential(self) -> None:
        rdir = self.tmp_dir / "radar"
        rdir.mkdir()
        (rdir / "2026-12-10-radar-report.html").write_text("<html>ok</html>", encoding="utf-8")
        (rdir / "2026-12-18-radar-report.html").write_text("<html>ok</html>", encoding="utf-8")
        (rdir / "2026-12-21-radar-report.html").write_text("<html>ok</html>", encoding="utf-8")
        (rdir / "2026-12-24-radar-report.html").write_text("<html>ok</html>", encoding="utf-8")
        (rdir / "decisions.json").write_text(
            json.dumps(
                {
                    "hidden_files": [],
                    "reports": {
                        "2026-12-10-radar-report.html": {"version_group": "App v2.39.0", "description": "R1"},
                        "2026-12-18-radar-report.html": {"version_group": "App v2.42.0", "description": "R2"},
                        "2026-12-21-radar-report.html": {"version_group": "App v2.42.0", "description": "R3"},
                        "2026-12-24-radar-report.html": {"version_group": "App v2.43.0", "description": "R4"},
                    },
                }
            ),
            encoding="utf-8",
        )
        idx_path = radar_check.update_reports_index(rdir)
        html = idx_path.read_text(encoding="utf-8")
        pos_43 = html.index("App v2.43.0")
        pos_42 = html.index("App v2.42.0")
        pos_39 = html.index("App v2.39.0")
        self.assertLess(pos_43, pos_42)
        self.assertLess(pos_42, pos_39)
        self.assertIn("2 relatorios", html)
        self.assertIn("1 relatorio", html)


if __name__ == "__main__":
    unittest.main()
