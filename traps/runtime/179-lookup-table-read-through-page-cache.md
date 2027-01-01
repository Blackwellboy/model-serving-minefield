# Trap 179: a model reads a 19 GB lookup table from disk on every token, and speed halves when the page cache drops it

**Found by Blackwellboy.**

**Status: measured here, raw not published.** The speeds are also in the public README of our Qwen4 engine.

**Symptom.** The first prompts after a start, or after other work on the machine, decode at a
half to a third of the usual speed. Nothing is logged. The same prompt is fast a
moment later.

| Fresh prompts, two rounds | Code | Prose |
|---|---|---|
| Table not in memory | 244 tok/s | 164 tok/s |
| Table in memory | 717 tok/s | 368 tok/s |

**Mechanism.** The model has a per-layer n-gram embedding table of about 19 GB. It stays on disk
and is read through the page cache for every token. While the pages are in memory
this costs little. When something else pushes them out, every token waits for the
disk. That eviction is the cause was inferred from the two arms; it was not traced.

**Stacks and builds bitten.** Qwen4-35B-A3B NVFP4 on an RTX 5090 with an engine that leaves the table on disk.
Applies to any engine that memory-maps a large embedding, n-gram or expert table.
Over a network share the same model ran at about 40% speed.

**The check.** See how much of the files is resident, for example with `vmtouch`, or compare the
first and second run of a fresh prompt. You are bitten if the second run is about
twice as fast and the table files are not fully resident before the first.

**The fix.** Keep the files on a local disk and leave enough free memory to hold them. Read them
once before the first request, and again every few minutes if other work shares the
machine. Never quote a speed without saying whether the table was warm.

**Related.** [Trap 54](../evaluation/54-run-order-and-warm-cache-artifacts.md) covers warm
caches in comparisons.

**Found.** 2026-12-07.

**Attribution.** Blackwellboy.
