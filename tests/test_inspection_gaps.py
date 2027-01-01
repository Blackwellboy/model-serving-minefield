"""Inspectors must say what they could not read, and the redactor must not leak.

Every test here failed on the release before it was written.
"""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from minefield import scan as scan_module
from minefield.matching import _concepts, _is_anchor
from minefield.redaction import redact_document, redact_text
from minefield.results_inspector import inspect_results
from minefield.scan import scan
from minefield.static_inspector import inspect_files
from minefield.support_bundle import MAX_TAIL_BYTES, _read
from minefield.template_inspector import inspect_template


class Folder(unittest.TestCase):
    def setUp(self) -> None:
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.root = Path(holder.name).resolve()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def static_ids(self, text: str) -> set[str]:
        report = inspect_files([str(self.write("launch.sh", text))], [str(self.root)])
        return {item["trap_id"] for item in report["findings"]}


class ScanSaysWhatItSkipped(Folder):
    def test_json_that_is_not_results_keeps_the_note(self) -> None:
        report = scan(paths=[str(self.write("x.json", '{"foo": 1}'))])
        self.assertTrue(any("no answers were checked" in note for note in report["notes"]), report["notes"])

    def test_unreadable_folder_is_reported(self) -> None:
        self.write("locked/start.sh", "echo hi\n")
        real = os.scandir

        def refuse(path):
            if Path(path).name == "locked":
                raise PermissionError("no")
            return real(path)

        with mock.patch.object(scan_module.os, "scandir", refuse):
            report = scan(paths=[str(self.root)])
        self.assertTrue(any("locked" in note for note in report["notes"]), report["notes"])

    def test_folder_below_the_depth_limit_is_reported(self) -> None:
        deep = "/".join(f"d{i}" for i in range(scan_module.MAX_DEPTH + 2))
        self.write(f"{deep}/start.sh", "echo hi\n")
        report = scan(paths=[str(self.root)])
        self.assertTrue(any("deeper" in note for note in report["notes"]), report["notes"])


class StaticRules(Folder):
    def test_single_digit_memory_fraction(self) -> None:
        self.assertIn("13", self.static_ids("vllm serve m --gpu-memory-utilization 0.9\n"))

    def test_lower_memory_fraction_stays_quiet(self) -> None:
        self.assertNotIn("13", self.static_ids("vllm serve m --gpu-memory-utilization 0.8\n"))

    def test_cache_types_in_either_order(self) -> None:
        self.assertIn("45", self.static_ids("llama-server -ctv q8_0 -ctk q4_0\n"))
        self.assertNotIn("45", self.static_ids("llama-server -ctv q8_0 -ctk q8_0\n"))

    def test_evidence_masks_credentials(self) -> None:
        path = self.write("launch.sh", "python probe.py --token made-up-value | tail\n")
        report = inspect_files([str(path)], [str(self.root)])
        self.assertTrue(report["findings"])
        self.assertNotIn("made-up-value", json.dumps(report))


class Results(Folder):
    @unittest.skipUnless(hasattr(os, "mkfifo"), "needs named pipes")
    def test_named_pipe_is_refused_instead_of_blocking(self) -> None:
        pipe = self.root / "r.json"
        os.mkfifo(pipe)
        with mock.patch.object(Path, "read_text", side_effect=AssertionError("opened the pipe")):
            with self.assertRaises(ValueError):
                inspect_results(pipe)

    def test_openai_cached_tokens_field_is_read(self) -> None:
        rows = [
            {"conversation_id": "c", "content": "x", "finish_reason": "stop",
             "usage": {"prompt_tokens": n, "prompt_tokens_details": {"cached_tokens": 64}}}
            for n in (500, 900, 1500)
        ]
        path = self.write("r.json", json.dumps(rows))
        self.assertIn("155", {f["trap_id"] for f in inspect_results(path)["findings"]})

    def test_record_limit_is_reported(self) -> None:
        path = self.write("r.json", json.dumps([{"content": "x"}] * 5))
        with mock.patch("minefield.results_inspector.MAX_RECORDS", 3):
            report = inspect_results(path)
        self.assertTrue(any("first 3" in note for note in report["notes"]), report["notes"])


class Redaction(unittest.TestCase):
    def assertGone(self, secret: str, text: str) -> None:
        self.assertNotIn(secret, redact_text(text)[0], text)

    def test_scheme_word_does_not_shield_the_credential(self) -> None:
        self.assertGone("abcdefgh", "token: Bearer abcdefgh")
        self.assertGone("dXNlcjpwYXNz", "Authorization: Basic dXNlcjpwYXNz")

    def test_command_line_credentials(self) -> None:
        for flag in ("--api-key", "--token", "--hf-token", "--password"):
            self.assertGone("s3cr3tvalue", f"vllm serve m {flag} s3cr3tvalue --port 8000")
            self.assertIn("--port 8000", redact_text(f"vllm serve m {flag} s3cr3tvalue --port 8000")[0])

    def test_ordinary_token_flags_survive(self) -> None:
        text = "llama-server --max-tokens 4096 --token-budget 512"
        self.assertEqual(redact_text(text)[0], text)

    def test_json_user_and_host_fields(self) -> None:
        clean = redact_document('{"username": "u1", "hostname": "h1", "host": "h2"}')[0]
        for value in ("u1", "h1", "h2"):
            self.assertNotIn(f'"{value}"', clean)

    def test_json_token_counts_survive(self) -> None:
        clean = json.loads(redact_document('{"max_tokens": 4096, "hf_token": "abc", "token": 77}')[0])
        self.assertEqual(clean["max_tokens"], 4096)
        self.assertNotEqual(clean["hf_token"], "abc")
        self.assertNotEqual(clean["token"], 77)


class Template(Folder):
    def ids(self, template: str) -> set[str]:
        return {f["trap_id"] for f in inspect_template(self.write("chat_template.jinja", template))["findings"]}

    def test_default_that_stays_is_not_called_removed(self) -> None:
        found = self.ids(
            "You are a helpful assistant. Follow the user instructions carefully and stay concise."
            "{% if messages[0].role == 'system' %}{{ messages[0].content }}{% endif %}{{ messages[-1].content }}"
        )
        self.assertNotIn("30", found)

    def test_short_default_system_prompt(self) -> None:
        found = self.ids(
            "{% if messages[0].role != 'system' %}You are a helpful assistant.{% endif %}{{ messages[-1].content }}"
        )
        self.assertIn("83", found)

    def test_plain_role_words_are_not_a_system_prompt(self) -> None:
        self.assertNotIn("83", self.ids("{% for m in messages %}{{ m.role }}: {{ m.content }}\n{% endfor %}assistant:"))


class Small(Folder):
    def test_ab_is_a_word(self) -> None:
        concepts = _concepts("A/B experiment timing")
        self.assertTrue(any(_is_anchor(word) for concept in concepts for word in concept))
        self.assertNotIn({"v1/chat"}, _concepts("v1/chat/completions"))

    def test_tail_cut_inside_a_character(self) -> None:
        path = self.write("long.log", "é" * MAX_TAIL_BYTES + "x")
        self.assertTrue(_read(path).endswith("éx"))


class NewResultChecks(Folder):
    def ids(self, rows: list[dict]) -> set[str]:
        path = self.write("results.json", json.dumps(rows))
        return {item["trap_id"] for item in inspect_results(path)["findings"]}

    def test_reasoning_text_with_a_zero_counter(self) -> None:
        row = {"content": "4", "finish_reason": "stop", "reasoning_content": "2 and 2 is 4"}
        usage = {"completion_tokens": 9, "completion_tokens_details": {"reasoning_tokens": 0}}
        self.assertIn("185", self.ids([{**row, "usage": usage}]))
        self.assertNotIn("185", self.ids([row]))
        self.assertNotIn("185", self.ids([{**row, "usage": usage, "reasoning_content": ""}]))

    def test_length_label_not_reached(self) -> None:
        row = {"content": "OK", "finish_reason": "stop"}
        short = [{**row, "osl": 1024, "completion_tokens": n} for n in (52, 53, 53)]
        self.assertIn("188", self.ids(short))
        self.assertNotIn("188", self.ids([{**row, "osl": 1024, "completion_tokens": 1024}] * 3))
        self.assertNotIn("188", self.ids([{**row, "max_tokens": 1024, "completion_tokens": 52}] * 3))


if __name__ == "__main__":
    unittest.main()
