# Trap 187: a readiness check passes because the expected word appears in the model's reasoning

**Found by Blackwellboy.**

**Status: measured here, raw not published.** Seen with two servers and three test scripts.

**Symptom.** The start-up check prints PASS. The reply never gave the answer. One reply that passed
was a model repeating "We need answer user's request exactly ..." until it hit the
token limit.

**Mechanism.** The check was `expected in content`. The prompt said "Return exactly: WORD", so the
word also turns up when the model restates the task while thinking. With a limit of
32 tokens the reply was cut before the real answer, and the reasoning had ended up in
`content`. The search still found the word.

**Stacks and builds bitten.** SGLang (`lmsysorg/sglang:qwen38-27b`) with a Qwen3.8-27B NVFP4 checkpoint on an RTX
5090, and a llama.cpp start-up script with the same check.

**The check.** Look for `in content` or `grep` in your readiness script. Then feed it a saved reply
that only restates the task and ends with `finish_reason: "length"`. You are bitten if
that passes.

**The fix.** Compare the final answer for equality after removing reasoning, and require
`finish_reason == "stop"`. Ask something whose answer is not in the prompt, such as a
small sum, so a restated prompt cannot pass.

**Related.** [Trap 12](12-empty-content-at-token-ceiling.md) and
[trap 2](../template/02-orphaned-think-close-tag.md) explain how reasoning lands in
`content`.

**Found.** 2026-08-15.

**Attribution.** Blackwellboy.
