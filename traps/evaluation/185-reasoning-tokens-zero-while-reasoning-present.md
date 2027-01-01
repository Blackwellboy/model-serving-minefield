# Trap 185: usage says zero reasoning tokens while the reply contains reasoning

**Found by Blackwellboy.**

**Status: measured here, raw not published.** One session of 112 replies.

**Symptom.** A dashboard shows that the model never thinks. The replies do contain reasoning: in
one session `reasoning_tokens` was 0 on all 112 replies while `reasoning_content` was
filled on 105 of them, 1,506 characters on average.

**Mechanism.** The server fills the reasoning text and leaves the counter at its default of 0. A
zero looks like a measurement, where a missing field would look like a gap.

**Stacks and builds bitten.** A custom engine serving DeepSeek-V4.1-Flash. We did not check which other servers do
this.

**The check.** `minefield results` reports it from a saved results file. By hand:

```python
text = msg.get("reasoning_content") or msg.get("reasoning") or ""
count = (usage.get("completion_tokens_details") or {}).get("reasoning_tokens")
assert not (text.strip() and count == 0)
```

**The fix.** Count the reasoning text with the model's tokenizer and use that. Treat 0 beside
non-empty reasoning as "unknown". Report missing counters as missing.

**Related.** [Trap 158](../reasoning/158-empty-thought-markers-count-as-reasoning.md) is the
opposite: a count without any reasoning.

**Found.** 2026-12-20.

**Attribution.** Blackwellboy.
