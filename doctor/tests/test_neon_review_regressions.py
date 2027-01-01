#!/usr/bin/env python3
"""Regressions for the 2026-12-08 read-only review findings in the Doctor.

Each test drives one check function with scripted responses (no network) and
asserts the verdict the fixed code gives, where the old code gave a clean
verdict it had not earned, or crashed, or ran untrusted template code.

    python3 -m unittest discover -s doctor/tests -t doctor/tests
"""
import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


md = _load(REPO_ROOT / "doctor" / "minefield_doctor.py", "minefield_doctor_neon")


def _choice(content="OK", reasoning=""):
    msg = {"role": "assistant", "content": content}
    if reasoning:
        msg["reasoning_content"] = reasoning
    return {"message": msg, "finish_reason": "stop"}


def _ok(content="OK", reasoning="", usage=None):
    return 200, _choice(content, reasoning), {"usage": usage or {"prompt_tokens": 5}}


def _scripted(responses, default=None):
    """A stand-in for md.chat returning responses in call order."""
    seq = list(responses)
    calls = []

    def fake(doc, base, key, model, messages, **kw):
        doc.consume_request()
        calls.append({"messages": messages, **kw})
        if seq:
            return seq.pop(0)
        return default if default is not None else _ok()
    fake.calls = calls
    return fake


def by_trap(doc, trap):
    return [f for f in doc.findings if trap in f["traps"]]


def codes(doc, trap):
    return {f["code"] for f in by_trap(doc, trap)}


class SandboxedLocalRender(unittest.TestCase):
    """1.1: the /props chat_template is untrusted and must not run Python."""

    def _doc(self, tpl):
        doc = md.Doc()
        doc.stack = "llama.cpp"
        doc.evidence["props"] = {"chat_template": tpl}
        return doc

    def test_ssti_payload_does_not_execute(self):
        payload = ("{{ cycler.__init__.__globals__.os.popen('echo pwned').read() }}")
        doc = self._doc(payload)
        with patch.object(md, "post", return_value=(404, "")):
            prompt, how = md.render_paths(doc, "http://x", None,
                                          [{"role": "user", "content": "hi"}], {})
        self.assertIsNone(prompt)
        self.assertIsNone(how)

    def test_benign_template_still_renders_locally(self):
        tpl = ("{% for m in messages %}<{{ m.role }}>{{ m.content }}"
               "{% if loop.last %}{% break %}{% endif %}{% endfor %}")
        doc = self._doc(tpl)
        with patch.object(md, "post", return_value=(404, "")):
            prompt, how = md.render_paths(doc, "http://x", None,
                                          [{"role": "user", "content": "hi"}], {})
        self.assertEqual(prompt, "<user>hi")
        self.assertEqual(how, "local jinja2")

    def test_raise_exception_is_a_render_failure(self):
        doc = self._doc("{{ raise_exception('no system role') }}")
        with patch.object(md, "post", return_value=(404, "")):
            prompt, _ = md.render_paths(doc, "http://x", None,
                                        [{"role": "user", "content": "hi"}], {})
        self.assertIsNone(prompt)

    def test_oversized_template_is_refused(self):
        doc = self._doc("x" * (md.MAX_LOCAL_TEMPLATE_BYTES + 1))
        with patch.object(md, "post", return_value=(404, "")):
            prompt, _ = md.render_paths(doc, "http://x", None,
                                        [{"role": "user", "content": "hi"}], {})
        self.assertIsNone(prompt)


class Trap68PartOrder(unittest.TestCase):
    """1.7: glue check on the separated arm, also when order is discarded."""

    def _run(self, render_a, render_b, media_status=400):
        doc = md.Doc()
        doc.model = "m"
        renders = iter([(render_a, "server"), (render_b, "server")])
        fake = _scripted([_ok(usage={"prompt_tokens": 9,
                                     "prompt_tokens_details": {"image_tokens": 4}}),
                          (media_status, None, "bad media")])
        with patch.object(md, "chat", fake), \
                patch.object(md, "render_paths", lambda *a, **k: next(renders)):
            md.check_multimodal(doc, "http://x/v1", "http://x", None)
        return doc

    def test_order_discarded_and_glued_reports_both(self):
        r = "<image>\nALPHAMARKERZQXOMEGAMARKERZQX"
        doc = self._run(r, r)
        self.assertIn("MM_ORDER_DISCARDED", codes(doc, "68"))
        self.assertIn("MM_TEXT_PARTS_GLUED", codes(doc, "68"))
        self.assertNotIn("MM_ORDER_PRESERVED", codes(doc, "68"))

    def test_whitespace_separator_is_not_glue(self):
        doc = self._run("ALPHAMARKERZQX OMEGAMARKERZQX",
                        "<image>\nALPHAMARKERZQXOMEGAMARKERZQX")
        self.assertEqual(codes(doc, "68"), {"MM_ORDER_PRESERVED"})

    def test_preserved_order_is_clean(self):
        doc = self._run("ALPHAMARKERZQX<image>\nOMEGAMARKERZQX",
                        "<image>\nALPHAMARKERZQXOMEGAMARKERZQX")
        self.assertEqual(codes(doc, "68"), {"MM_ORDER_PRESERVED"})

    def test_missing_markers_is_a_skip_not_order_discarded(self):
        doc = self._run("", "")
        self.assertEqual(codes(doc, "68"), {"MM_ORDER_MARKERS_MISSING"})
        self.assertEqual(by_trap(doc, "68")[0]["level"], "UNKNOWN")


class Trap72ErrorStatus(unittest.TestCase):
    """1.11: 401/403/408/429 are not a media-path classification."""

    def _run(self, status):
        doc = md.Doc()
        doc.model = "m"
        fake = _scripted([_ok(), (status, None, "x")])
        with patch.object(md, "chat", fake), \
                patch.object(md, "render_paths", lambda *a, **k: (None, None)):
            md.check_multimodal(doc, "http://x/v1", "http://x", None)
        return [f for f in by_trap(doc, "72")][0]

    def test_rate_limit_is_not_clean(self):
        for st in (401, 403, 408, 429):
            with self.subTest(status=st):
                self.assertEqual(self._run(st)["level"], "UNKNOWN")

    def test_media_shaped_4xx_is_clean(self):
        for st in (400, 404, 415, 422):
            with self.subTest(status=st):
                self.assertEqual(self._run(st)["level"], "OK")


class Trap86Prefill(unittest.TestCase):
    """1.8: a close token shorter than the window is not a bypass."""

    def _run(self, final, mid):
        doc = md.Doc()
        doc.stack = "llama.cpp"
        out = iter([(200, final), (200, mid)])
        with patch.object(md, "_apply_template_prompt", lambda *a: next(out)):
            md.check_final_assistant_prefill(doc, "http://x", None)
        return codes(doc, "86")

    def test_compliant_final_turn_ending_at_close_token(self):
        mark = "ZQX_PREFILL_86"
        head = "<|im_start|>user\nUser one.<|im_end|>\n<|im_start|>assistant\n"
        final = head + mark + "<|im_end|>\n"
        mid = head + mark + "<|im_end|>\n<|im_start|>user\nUser two.<|im_end|>\n"
        self.assertEqual(self._run(final, mid), {"FINAL_ASSISTANT_DELIMITERS_MATCH"})

    def test_raw_append_with_no_close_is_flagged(self):
        mark = "ZQX_PREFILL_86"
        head = "<|im_start|>user\nUser one.<|im_end|>\n<|im_start|>assistant\n"
        mid = head + mark + "<|im_end|>\n<|im_start|>user\nUser two.<|im_end|>\n"
        self.assertEqual(self._run(head + mark, mid),
                         {"FINAL_ASSISTANT_BYPASSES_TEMPLATE_BRANCH"})

    def test_leading_space_difference_is_flagged(self):
        mark = "ZQX_PREFILL_86"
        final = "[INST] SYS\n\nU1[/INST]" + mark
        mid = "[INST] U1[/INST] " + mark + "</s>[INST] SYS\n\nU2[/INST]"
        self.assertEqual(self._run(final, mid),
                         {"FINAL_ASSISTANT_BYPASSES_TEMPLATE_BRANCH"})


class Trap03PositiveControl(unittest.TestCase):
    """1.10: an alternate off control is not CLEAN without the on arm firing."""

    def test_alternate_off_without_on_arm_is_inconclusive(self):
        doc = md.Doc()
        doc.model = "m"
        doc.stack = "vllm"
        fake = _scripted([
            _ok("A"),                     # on: did not fire
            _ok("A", reasoning="think"),  # off: fired
            _ok("A"),                     # absent: did not fire
        ], default=_ok("A"))              # alternates: do not fire
        with patch.object(md, "chat", fake):
            md.check_reasoning_fields(doc, "http://x/v1", None)
        f03 = by_trap(doc, "03")
        self.assertTrue(f03)
        self.assertNotIn("OK", {f["level"] for f in f03})
        self.assertIn("TOGGLE_MAP_NO_POSITIVE_CONTROL", codes(doc, "03"))
        for f in doc.findings:
            if f["level"] == "OK":
                self.assertTrue(all(a.get("held", True) for a in f["assertions"]))


class Trap07And58Transport(unittest.TestCase):
    """1.11: timeouts, auth, rate limits and 5xx are not rejections."""

    def test_trap07_bogus_only_timeout_is_not_clean(self):
        for st in (None, 401, 429, 503):
            with self.subTest(status=st):
                doc = md.Doc()
                doc.model = "m"
                fake = _scripted([(400, None, "bad kwargs"), _ok(), (st, None, "")])
                with patch.object(md, "chat", fake):
                    md.check_kwarg_deadness(doc, "http://x/v1", "http://x", None)
                self.assertNotIn("OK", {f["level"] for f in by_trap(doc, "07")})

    def test_trap07_validation_rejection_is_clean(self):
        doc = md.Doc()
        doc.model = "m"
        fake = _scripted([(400, None, "bad kwargs"), _ok(), (422, None, "unknown")])
        with patch.object(md, "chat", fake):
            md.check_kwarg_deadness(doc, "http://x/v1", "http://x", None)
        self.assertIn("KWARG_UNKNOWN_REJECTED", codes(doc, "07"))

    def test_trap58_both_arms_5xx_is_not_clean(self):
        doc = md.Doc()
        doc.model = "m"
        fake = _scripted([_ok(), (503, None, ""), (None, None, "")])
        with patch.object(md, "chat", fake), \
                patch.object(md, "render_paths", lambda *a, **k: (None, None)):
            md.check_reasoning_effort_switch(doc, "http://x/v1", None)
        self.assertNotIn("EFFORT_REJECTED", codes(doc, "58"))
        self.assertIn("EFFORT_ARMS_FAILED", codes(doc, "58"))

    def test_trap58_both_arms_400_is_clean(self):
        doc = md.Doc()
        doc.model = "m"
        fake = _scripted([_ok(), (400, None, ""), (422, None, "")])
        with patch.object(md, "chat", fake), \
                patch.object(md, "render_paths", lambda *a, **k: (None, None)):
            md.check_reasoning_effort_switch(doc, "http://x/v1", None)
        self.assertIn("EFFORT_REJECTED", codes(doc, "58"))


class Trap19And26NaturalProbe(unittest.TestCase):
    """1.12: a failed natural probe is not 'the model chose not to call'."""

    def test_forced_call_with_failed_natural_probe(self):
        doc = md.Doc()
        doc.model = "m"
        call = {"id": "c1", "type": "function",
                "function": {"name": "get_time", "arguments": "{}"}}
        forced = (200, {"message": {"role": "assistant", "content": "",
                                    "tool_calls": [call]}}, {})
        fake = _scripted([forced, (500, None, "boom")])
        with patch.object(md, "chat", fake):
            md.check_tools(doc, "http://x/v1", None)
        self.assertNotIn("MODEL_ELECTS_NOT_TO_CALL", codes(doc, "19"))
        self.assertNotIn("TOOL_MARKUP_PARSED", codes(doc, "26"))
        self.assertIn("TOOL_MARKUP_NATURAL_PROBE_FAILED", codes(doc, "26"))
        self.assertIn("TOOL_CALLS_RETURNED", codes(doc, "19"))


if __name__ == "__main__":
    unittest.main()
