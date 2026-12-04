"""`minefield <anything>`: a URL and/or files route to diagnose, words stay a symptom."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from minefield.cli import route_anything

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "doctor" / "tests"))

from fixture_server import FixtureLane  # noqa: E402


def _cli(*args: str, cwd: Path = ROOT, env_extra: dict | None = None) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k != "MINEFIELD_API_KEY"}
    env.update({"PYTHONPATH": str(ROOT), **(env_extra or {})})
    return subprocess.run(
        [sys.executable, "-m", "minefield", *args],
        capture_output=True, text=True, env=env, cwd=cwd, check=False, timeout=120,
    )


class RouteTests(unittest.TestCase):
    def test_plain_words_stay_a_symptom(self):
        self.assertIsNone(route_anything(["streaming", "shows", "blank", "replies"]))

    def test_bare_word_that_is_a_directory_is_still_a_word(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "logs"))
            old = os.getcwd()
            os.chdir(tmp)
            try:
                self.assertIsNone(route_anything(["logs", "are", "empty"]))
                self.assertEqual(route_anything(["./logs"]), ["diagnose", "--files", "./logs"])
            finally:
                os.chdir(old)

    def test_url_files_words_and_flags(self):
        with tempfile.TemporaryDirectory() as tmp:
            start = os.path.join(tmp, "start.sh")
            Path(start).write_text("vllm serve x\n")
            routed = route_anything(
                ["localhost:8000", start, "tool", "calls", "--stack", "vllm", "--json"])
        self.assertEqual(routed, [
            "diagnose", "tool", "calls", "--files", start,
            "--base-url", "http://localhost:8000", "--stack", "vllm", "--json",
        ])

    def test_schemes_and_hosts(self):
        for token, url in (
            ("http://gpu:8000/v1", "http://gpu:8000/v1"),
            ("https://example.test/v1", "https://example.test/v1"),
            ("127.0.0.1:30000/v1", "http://127.0.0.1:30000/v1"),
            ("localhost:9", "http://localhost:9"),
        ):
            self.assertEqual(route_anything([token])[-1], url, token)

    def test_two_urls_is_an_error(self):
        with self.assertRaises(SystemExit):
            route_anything(["localhost:1", "localhost:2"])


class OneCommandCliTests(unittest.TestCase):
    def test_version(self):
        proc = _cli("--version")
        self.assertEqual(proc.returncode, 0)
        self.assertRegex(proc.stdout, r"^minefield \d+\.\d+\.\d+ \(registry: \d+ traps\)")

    def test_unreachable_endpoint_is_untested_not_clean(self):
        proc = _cli("localhost:9", "--text")
        self.assertEqual(proc.returncode, 3, proc.stdout + proc.stderr)
        self.assertIn("Could not reach http://localhost:9/v1", proc.stdout)
        self.assertIn("nothing was tested live", proc.stdout)

    def test_url_runs_lite_and_fail_on_problem_exits_1(self):
        with FixtureLane(stream_channel="reasoning") as url:
            proc = _cli(url, "--text")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("Live: 5 request(s)", proc.stdout)
            self.assertIn("Trap 23", proc.stdout)
            strict = _cli(url, "--json", "--fail-on-problem")
            self.assertEqual(strict.returncode, 1, strict.stderr)

    def test_clean_lane_with_fail_on_problem_exits_0(self):
        # The fixture's defaults carry two defects (77, 57); turn both off.
        with FixtureLane(validates_top_level=True, string_false_truthy=False) as url:
            proc = _cli(url, "--json", "--fail-on-problem")
            self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_api_key_from_environment_is_sent_and_never_printed(self):
        secret = "sk-SENTINEL-minefield-env-key"  # pragma: allowlist secret  (fake fixture key)
        with FixtureLane() as url:
            proc = _cli(url, "--json", env_extra={"MINEFIELD_API_KEY": secret})
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertNotIn(secret, proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
