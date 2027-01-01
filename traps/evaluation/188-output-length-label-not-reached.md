# Trap 188: a benchmark row labelled 1,024 output tokens was measured on about 50

**Found by Blackwellboy.**

**Status: measured here, raw not published.** Three repeats of one benchmark cell, read from the saved replies.

**Symptom.** A table says "1,024 in, 1,024 out". The replies stopped on their own after 52, 53 and
53 tokens. The speed is then compared with a test that really wrote 1,024 tokens.

**Mechanism.** `max_tokens` is a limit, not a length. The harness padded the input to 1,024 tokens
around a question with a short answer, and it put the requested length in the label.
With so few tokens, the first token and the last partial step weigh far more, and
speculative decoding sees only one kind of text.

**Stacks and builds bitten.** SGLang (`lmsysorg/sglang:qwen38-27b`), Qwen3.8-27B NVFP4, RTX 5090. Independent of
the engine: it is the harness.

**The check.** Store `completion_tokens` and `finish_reason` for every request. `minefield results`
reports files whose requested length was never reached. You are bitten if the median is
well below the label.

**The fix.** Force the length with the server's own option, such as `ignore_eos` or `min_tokens`,
or label the row with the length that was reached. Compare only rows with the same real
length.

**Related.** [Trap 49](49-prompt-not-tokenized-to-target.md) is the same mistake on the input side.

**Found.** 2026-08-15.

**Attribution.** Blackwellboy.
