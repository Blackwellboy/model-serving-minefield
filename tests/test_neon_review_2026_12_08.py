"""Regressions for the 2026-12-08 read-only review findings (package side).

All offline. Endpoint operations are mocked; no network is contacted.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import math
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
                patch.object(mod, "make_env", side_effect=AssertionError("rendered")), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(mod.main(), mod.BLOCKING)

    def test_qwen38_reproducer_missing_fixture_is_nothing_inspected(self):
        mod = _load_check("reproduce_qwen38_reasoning_config_traps")
        with patch.object(mod, "FIXTURE", ROOT / "checks" / "no-such-fixture.jinja"), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(mod.main(), mod.NOTHING_INSPECTED)


class ReadinessHealthOnly(unittest.TestCase):
    """1.5: health-only liveness is not CLEAN."""

    def test_health_only_is_not_clean(self):
        mod = _load_check("endpoint_readiness_hierarchy_probe")
        code, rep = mod.evaluate({"health_200": True})
        self.assertEqual(code, mod.NOTHING)
        self.assertNotEqual(rep["status"], "CLEAN")


class BlindReviewLeaks(unittest.TestCase):
    """1.16: anchoring keys are stripped and checked at any depth."""

    def test_nested_anchoring_keys_are_stripped(self):
        from minefield.blind_review import assert_no_leak, derive_blind_packet
        full = load_packet(EXAMPLES / "pass.example.json")
        full["controls"]["final_verdict"] = "it is real"
        full["artifacts"][0]["adjudicator_conclusion"] = "confirmed"
        full["hypothesis"]["notes"] = [{"persuasive_summary": "trust me"}]
        wrapper = derive_blind_packet(full)
        self.assertEqual(assert_no_leak(wrapper), [])
        raw = json.dumps(wrapper)
        for key in ("final_verdict", "adjudicator_conclusion", "persuasive_summary"):
            self.assertNotIn(key, raw)

    def test_leak_check_sees_nested_keys(self):
        from minefield.blind_review import assert_no_leak
        leaks = assert_no_leak({"packet": {"review": {"x": [{"final_verdict": 1}]}}})
        self.assertTrue(any("final_verdict" in leak for leak in leaks))

    def test_cli_does_not_write_a_leaking_packet(self):
        from minefield.cli import main
        with tempfile.TemporaryDirectory() as td:
            packet = Path(td) / "p.json"
            packet.write_text(json.dumps(load_packet(EXAMPLES / "pass.example.json")),
                              encoding="utf-8")
            out = Path(td) / "blind.json"
            with patch("minefield.blind_review.assert_no_leak", return_value=["x leaked"]), \
                    contextlib.redirect_stdout(io.StringIO()):
                rc = main(["blind-review", "--packet", str(packet), "--out", str(out)])
            self.assertEqual(rc, 2)
            self.assertFalse(out.exists())


class InlineSystemPaths(unittest.TestCase):
    """1.17: symlinks are refused before resolve(); unclosed spans stay bounded."""

    @unittest.skipIf(os.name == "nt", "symlinks need privileges on Windows")
    def test_symlinked_template_and_manifest_are_refused(self):
        from minefield.inline_system import EvidenceError, inspect_template, load_manifest
        with tempfile.TemporaryDirectory() as td:
            real = Path(td) / "real.json"
            real.write_text("{}", encoding="utf-8")
            link = Path(td) / "link.json"
            link.symlink_to(real)
            with self.assertRaises(EvidenceError):
                inspect_template(link)
            with self.assertRaises(EvidenceError):
                load_manifest(link)

    def test_unclosed_assistant_span_is_bounded_by_next_marker(self):
        from minefield.inline_system import _spans
        markers = [{"role": "assistant", "open": "<A>", "close": "</A>"},
                   {"role": "user", "open": "<U>", "close": "</U>"}]
        spans, invalid = _spans("<A>reply<U>question</U>", markers)
        self.assertEqual(invalid, [])
        self.assertEqual(spans[0]["end"], 8)
        spans, _ = _spans("<A>reply<U>q</U></A>", markers)
        self.assertEqual(spans[0]["end"], 8)


class StandaloneCheckFixes(unittest.TestCase):
    """1.19: exit-code contract, vacuous CLEANs and NaN passes in checks/."""

    def test_orphan_probe_uses_repo_contract_codes(self):
        mod = _load_check("vllm_enginecore_orphan_probe")
        self.assertEqual((mod.OK, mod.UNREACHABLE, mod.BLOCKING, mod.NOTHING), (0, 1, 2, 3))
        self.assertEqual(mod.NEGATIVE_CONTROLS[0][1](), 2)
        self.assertEqual(mod.EMPTY_SET_CONTROL[1](), 3)
        self.assertEqual(mod.evaluate({"api_server_killed": True, "engine_core_pid_alive": True,
                                       "engine_core_gpu_mem_held_mb": float("nan")})[0], 3)

    def test_empty_configured_env_is_not_clean(self):
        mod = _load_check("vllm_environ_registration_probe")
        code, rep = mod.evaluate({"configured_vllm_env": [], "registered_vllm_env": ["VLLM_USE_V1"]})
        self.assertEqual(code, mod.NOTHING)

    def test_nan_cosine_is_blocking(self):
        mod = _load_check("dequant_fidelity")
        for rows in ([("a", 0.999), ("b", math.nan)], [("a", math.nan), ("b", 0.999)]):
            with self.subTest(rows=rows):
                self.assertEqual(mod.evaluate_cosines(rows, 0.98)[0], mod.BLOCKING)

    def test_throughput_collapse_is_not_execution_proof(self):
        mod = _load_check("concurrency_execution_proof_preflight")
        rows = [{"concurrency": 1, "batch_wall": 10.0, "aggregate_tps": 100.0},
                {"concurrency": 4, "batch_wall": 40.0, "aggregate_tps": 60.0}]
        self.assertEqual(mod.evaluate(rows)[0], mod.BLOCKING)
        rows[1]["concurrency"] = True
        self.assertEqual(mod.evaluate(rows)[0], mod.BLOCKING)

    def test_zero_target_does_not_divide_by_zero(self):
        mod = _load_check("tokenized_length_assert")
        self.assertEqual(mod.evaluate(100, 0, 0.05)[0], mod.NOTHING_INSPECTED)


class EmptyAllowlistDeniesAll(unittest.TestCase):
    """1.21: an explicit empty allowlist is not unrestricted access."""

    def test_empty_allowlist_refuses_files(self):
        from minefield.log_inspector import inspect_logs
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "launch.sh"
            p.write_text("vllm serve m --gpu-memory-utilization 0.95\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                inspect_files([str(p)], allowed_roots=[])
            with self.assertRaises(ValueError):
                inspect_logs([str(p)], allowed_roots=[])
            self.assertIn("13", {f["trap_id"] for f in inspect_files([str(p)])["findings"]})

    def test_allowing_one_file_does_not_list_its_folder(self):
        from minefield.template_inspector import load_template
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td)
            (folder / "tokenizer_config.json").write_text(json.dumps({"bos_token": "<s>"}),
                                                          encoding="utf-8")
            (folder / "encoding_dsv4.py").write_text("x = 1\n", encoding="utf-8")
            cfg = folder / "tokenizer_config.json"
            self.assertFalse(load_template(cfg, [str(cfg)])["python_encoder"])
            self.assertTrue(load_template(cfg, [str(folder)])["python_encoder"])

    def test_non_dict_tokenizer_config_does_not_crash(self):
        from minefield.template_inspector import load_template
        with tempfile.TemporaryDirectory() as td:
            cfg = Path(td) / "tokenizer_config.json"
            cfg.write_text("[1, 2]", encoding="utf-8")
            self.assertIsNone(load_template(cfg)["source"])


class RegistryCompilerFixes(unittest.TestCase):
    """3.1 and 3.3: compiled registry fields match the sources."""

    @classmethod
    def setUpClass(cls):
        cls.entries = {e["id"]: e for e in REGISTRY["entries"]}

    def test_doctor_coverage_source_exists(self):
        for entry in self.entries.values():
            source = entry["doctor_coverage"]["source"]
            if source is not None:
                self.assertTrue((ROOT / source).is_file(), source)

    def test_wrapped_status_is_not_truncated(self):
        self.assertIn("did NOT reproduce", self.entries["06"]["status"])

    def test_identifier_underscores_survive(self):
        self.assertIn("mlx_lm", self.entries["12"]["affected_stacks"])
        self.assertIn("reasoning_content",
                      json.dumps(self.entries["01"]["affected_models"]))

    def test_never_clean_traps_cannot_prove_clean(self):
        from minefield.coverage import build_coverage
        traps = {t["id"]: t for t in build_coverage(REGISTRY)["traps"]}
        for trap_id in ("10", "22", "65", "156", "158", "163"):
            with self.subTest(trap=trap_id):
                self.assertTrue(self.entries[trap_id]["doctor_coverage"]["implemented"])
                self.assertFalse(
                    traps[trap_id]["modalities"]["endpoint_probe"]["can_prove_clean"])
        self.assertTrue(traps["01"]["modalities"]["endpoint_probe"]["can_prove_clean"])


class GeneratedBundleFixes(unittest.TestCase):
    """3.2: Core is the twelve; SHA256SUMS paths are uniform."""

    def test_core_ids_are_the_core_table(self):
        from minefield.generator import _core_ids
        ids = _core_ids(ROOT)
        self.assertEqual(len(ids), 12)
        self.assertNotIn("09", ids)
        self.assertNotIn("78", ids)

    def test_sha256sums_paths_are_repo_relative(self):
        lines = (ROOT / "dist" / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
        for line in lines:
            path = line.split("  ", 1)[1]
            self.assertTrue((ROOT / path).is_file(), path)


class RendererWarnings(unittest.TestCase):
    """2.4: run-specific warnings and could-not-check traps are printed."""

    def test_unified_render_prints_run_warnings(self):
        from minefield.render import render_unified_diagnosis
        report = {
            "registry_traps_considered": 168,
            "candidate_traps": [],
            "live_could_not_check_traps": ["73"],
            "warnings": [
                "Every canonical trap was considered for routing, but only implemented detectors/probes can test it automatically.",
                "Symptom and file-scan matches are leads, not confirmations.",
                "Endpoint detection could not reach /v1/models; no live probes ran.",
            ],
        }
        text = render_unified_diagnosis(report, stream=io.StringIO())
        self.assertIn("could not reach /v1/models", text)
        self.assertIn("could NOT check: 73", text)


class ApiSmallFixes(unittest.TestCase):
    """1.23: small api/unified correctness items."""

    def test_string_preferred_trap_id_is_one_id(self):
        from minefield.api import plan_checks
        target = TargetInfo("http://example.invalid/v1", "http://example.invalid",
                            stack="llama.cpp", model="m")
        a = plan_checks(target=target, mode="lite", max_requests=5, preferred_trap_ids="12")
        b = plan_checks(target=target, mode="lite", max_requests=5, preferred_trap_ids=["12"])
        self.assertEqual(a.selected_ids, b.selected_ids)

    def test_explicit_capabilities_keep_hf_repo(self):
        from minefield.api import _capabilities_for_stack
        caps = _capabilities_for_stack("vllm", hf_repo="org/model", explicit=["streaming"])
        self.assertIn("hf_repo", caps)

    def test_candidate_rows_carry_evidence_status(self):
        report = diagnose_environment(REGISTRY, "empty content at max_tokens with reasoning")
        self.assertTrue(report["candidate_traps"])
        for item in report["candidate_traps"]:
            self.assertTrue(item["evidence_status"])


if __name__ == "__main__":
    unittest.main()
