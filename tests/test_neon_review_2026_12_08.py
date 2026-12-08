"""Regressions for the 2026-12-08 read-only review findings (package side).

All offline. Endpoint operations are mocked; no network is contacted.
"""
from __future__ import annotations

import importlib.util
import os
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from minefield.api import TargetInfo
from minefield.evidence_packet import load_packet, preflight
from minefield.mcp_server import call_tool
from minefield.registry import load_registry
from minefield.static_inspector import RULES, inspect_files
from minefield.unified import diagnose_environment

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "docs" / "evidence-packet.examples"
REGISTRY = load_registry()


def _load_check(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "checks" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class UnifiedDoctorAdvisoryIds(unittest.TestCase):
    """1.3: advisory ids such as mm-surface must not crash mode=doctor."""

    def test_advisory_ids_are_reported_separately(self):
        target = TargetInfo("http://example.invalid/v1", "http://example.invalid",
                            model="fixture", reachable=True)
        doctor_json = {"findings": [
            {"level": "OK", "code": "MM_SURFACE_ACCEPTS_IMAGES", "traps": ["mm-surface"]},
            {"level": "UNKNOWN", "code": "MM_AUDIO_VIDEO_NOT_PROBED",
             "traps": ["mm-audio-video"]},
            {"level": "OK", "code": "X", "traps": ["68"]},
            {"level": "UNKNOWN", "code": "Y", "traps": ["73"]},
        ]}
        with (patch("minefield.unified.detect_target", return_value=target),
              patch("minefield.unified.run_checks"),
              patch("minefield.unified.result_to_doctor_json", return_value=doctor_json)):
            report = diagnose_environment(REGISTRY, base_url=target.base_url, mode="doctor")
        self.assertEqual(report["live_checked_clean_traps"], ["68"])
        self.assertEqual(report["live_could_not_check_traps"], ["73"])
        self.assertEqual({a["id"] for a in report["live_advisory_findings"]},
                         {"mm-surface", "mm-audio-video"})


class EvidencePacketHardening(unittest.TestCase):
    """1.4: artifact refs stay inside the root; counts are non-negative ints."""

    def _with_artifact(self, td, ref, data=b"hello\n"):
        import hashlib
        doc = load_packet(EXAMPLES / "pass.example.json")
        doc["artifacts"][0]["ref"] = ref
        doc["artifacts"][0]["bytes_available_locally"] = True
        doc["artifacts"][0]["sha256"] = hashlib.sha256(data).hexdigest()
        return doc

    def test_absolute_and_traversal_refs_are_refused(self):
        with tempfile.TemporaryDirectory() as outer:
            root = Path(outer) / "root"
            root.mkdir()
            secret = Path(outer) / "secret.txt"
            secret.write_bytes(b"hello\n")
            for ref in (str(secret), "../secret.txt"):
                with self.subTest(ref=ref):
                    report = preflight(self._with_artifact(outer, ref), artifact_root=root)
                    self.assertEqual(report["status"], "FAIL")
                    self.assertTrue(any(f["code"] == "ARTIFACT_REF_OUTSIDE_ROOT"
                                        for f in report["findings"]))
                    self.assertFalse(any(r.get("result") == "HASH_OK"
                                         for r in report["artifact_hash_results"]))

    @unittest.skipIf(os.name == "nt", "symlinks need privileges on Windows")
    def test_symlink_ref_is_refused(self):
        with tempfile.TemporaryDirectory() as outer:
            root = Path(outer) / "root"
            root.mkdir()
            secret = Path(outer) / "secret.txt"
            secret.write_bytes(b"hello\n")
            (root / "link.txt").symlink_to(secret)
            report = preflight(self._with_artifact(outer, "link.txt"), artifact_root=root)
            self.assertTrue(any(f["code"] == "ARTIFACT_REF_OUTSIDE_ROOT"
                                for f in report["findings"]))

    def test_contained_ref_still_verifies(self):
        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "raw.txt").write_bytes(b"hello\n")
            report = preflight(self._with_artifact(td, "raw.txt"), artifact_root=Path(td))
            self.assertIn("HASH_OK", {r["result"] for r in report["artifact_hash_results"]})

    def test_negative_and_bool_observed_count_fail(self):
        for value in (-1, True, False, "-3"):
            with self.subTest(value=value):
                doc = load_packet(EXAMPLES / "pass.example.json")
                doc["execution"]["observed_count"] = value
                report = preflight(doc)
                self.assertEqual(report["status"], "FAIL")
                self.assertTrue(any(f["code"] == "OBSERVED_COUNT_INVALID"
                                    for f in report["findings"]))

    def test_lowercase_head_is_a_moving_revision(self):
        doc = load_packet(EXAMPLES / "pass.example.json")
        doc["target"]["exact_revision"] = "head"
        report = preflight(doc)
        self.assertTrue(any(f["code"] == "MOVING_REVISION_ONLY" for f in report["findings"]))

    def test_null_evidence_status_does_not_crash(self):
        doc = load_packet(EXAMPLES / "pass.example.json")
        doc["execution"]["observed_count"] = 0
        doc["claim"]["evidence_status"] = None
        report = preflight(doc)
        self.assertEqual(report["status"], "FAIL")

    def test_proposer_adjudicating_own_claim_is_self_review(self):
        doc = load_packet(EXAMPLES / "pass.example.json")
        doc["review"].update(proposer="Agent:Solo", reproducer="someone-else",
                             falsifier="agent:solo", adjudicator="AGENT:SOLO",
                             independence_status="INDEPENDENT_REVIEW_PASS")
        report = preflight(doc)
        self.assertTrue(any(f["code"] == "SELF_REVIEW_MARKED_INDEPENDENT"
                            for f in report["findings"]))


class McpInterpretDoctorReport(unittest.TestCase):
    """1.6: executed trap ids come from the Doctor's `traps` list."""

    def test_traps_list_is_read(self):
        report = {"findings": [
            {"level": "OK", "traps": ["01", "3"]},
            {"level": "PROBLEM", "trap_id": 12},
            {"level": "UNKNOWN", "traps": ["mm-surface"]},
            "not a dict",
        ]}
        out = call_tool("interpret_doctor_report", {"report": report}, REGISTRY)
        self.assertEqual(out["executed_trap_ids"], ["01", "03", "12"])
        self.assertEqual(len(out["problems"]), 1)

    def test_null_findings_do_not_crash(self):
        out = call_tool("interpret_doctor_report", {"report": {"findings": None}}, REGISTRY)
        self.assertEqual(out["executed_trap_ids"], [])


class StaticRules13And122(unittest.TestCase):
    """1.9: 0.9 is a high fraction; FULL_AND_PIECEWISE is not PIECEWISE."""

    def _rule(self, trap):
        return next(r for r in RULES if r[0] == trap)

    def test_rule13_fractions(self):
        pat = self._rule("13")[1]
        for text, hit in (("--gpu-memory-utilization 0.9", True),
                          ("--gpu-memory-utilization=0.855", True),
                          ("gpu_memory_utilization: 1.0", True),
                          ("--gpu-memory-utilization 0.95", True),
                          ("--gpu-memory-utilization 0.8", False),
                          ("--gpu-memory-utilization 0.75", False)):
            with self.subTest(text=text):
                self.assertEqual(bool(re.search(pat, text, re.I | re.M)), hit)

    def test_rule122_full_and_piecewise_still_flags(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "launch.sh"
            p.write_text('vllm serve m --speculative-config \'{"method": "qwen3_mtp"}\' '
                         '--compilation-config \'{"cudagraph_mode": "FULL_AND_PIECEWISE"}\' '
                         '--enforce-eager false\n', encoding="utf-8")
            ids = {f["trap_id"] for f in inspect_files([str(p)])["findings"]}
            self.assertIn("122", ids)
            p.write_text('vllm serve m --speculative-config \'{"method": "qwen3_mtp"}\' '
                         '--compilation-config \'{"cudagraph_mode": "PIECEWISE"}\'\n',
                         encoding="utf-8")
            ids = {f["trap_id"] for f in inspect_files([str(p)])["findings"]}
            self.assertNotIn("122", ids)


class SandboxedCheckScripts(unittest.TestCase):
    """1.2: template files are rendered only in the immutable sandbox."""

    def test_tool_args_probe_refuses_ssti(self):
        mod = _load_check("tool_args_dialect_probe")
        payload = "{{ cycler.__init__.__globals__.os.getcwd() }}"
        with self.assertRaises(Exception):
            mod.render_with(payload, mod.ARGS_STR)

    def test_tool_args_probe_supports_hf_helpers(self):
        mod = _load_check("tool_args_dialect_probe")
        tpl = ("{% for m in messages %}{% if m.tool_calls %}{% for tc in m.tool_calls %}"
               "{{ tc.function.arguments if tc.function.arguments is string "
               "else tc.function.arguments | tojson }}{% break %}{% endfor %}"
               "{% endif %}{% endfor %}{{ strftime_now('%Y') }}")
        out = mod.render_with(tpl, mod.ARGS_OBJ)
        self.assertIn(mod.SENTINEL, out)

    def test_qwen38_reproducer_refuses_tampered_fixture(self):
        mod = _load_check("reproduce_qwen38_reasoning_config_traps")
        with patch.object(mod, "EXPECTED_SHA", "0" * 64), \
                patch.object(mod, "make_env", side_effect=AssertionError("rendered")):
            self.assertEqual(mod.main(), mod.BLOCKING)

    def test_qwen38_reproducer_missing_fixture_is_nothing_inspected(self):
        mod = _load_check("reproduce_qwen38_reasoning_config_traps")
        with patch.object(mod, "FIXTURE", ROOT / "checks" / "no-such-fixture.jinja"):
            self.assertEqual(mod.main(), mod.NOTHING_INSPECTED)


class ReadinessHealthOnly(unittest.TestCase):
    """1.5: health-only liveness is not CLEAN."""

    def test_health_only_is_not_clean(self):
        mod = _load_check("endpoint_readiness_hierarchy_probe")
        code, rep = mod.evaluate({"health_200": True})
        self.assertEqual(code, mod.NOTHING)
        self.assertNotEqual(rep["status"], "CLEAN")


if __name__ == "__main__":
    unittest.main()
