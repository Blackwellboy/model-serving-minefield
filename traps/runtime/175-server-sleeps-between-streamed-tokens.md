# Trap 175: the server sleeps between streamed tokens, and a benchmark of the engine alone never sees it

**Found by Blackwellboy.**

**Status: measured here, raw not published.** Texts were identical in both arms.

**Symptom.** A client sees fewer tokens per second than the engine reports. Each step takes 6
to 16 ms longer than the sum of the engine's own parts.

| 12 fixed questions, temperature 0, one request at a time | tok/s |
|---|---|
| Server pause of 4 ms between tokens | 29.5 |
| Pause off | 32.3 (+9.5%) |

**Mechanism.** The server spaced out tokens so the text would appear smoothly, and it slept on
the thread that also drives the engine. With speculative decoding one step yields
several tokens. Every token after the first added 4 ms, and the next step waited
for it. The offline benchmark has no server in it, so this
stayed hidden while kernels were being tuned for 1 ms.

**Stacks and builds bitten.** One custom engine serving Ling 3.3 on a DGX Spark (GB10). The same pattern is
possible in any server that smooths, batches or writes its stream on the engine
thread.

**The check.** Time the same prompts twice: inside the engine, and as a client reading the
stream. Compare time per step, not only tokens per second. You are bitten if the
client's step is longer than the engine's step by more than network time. Then look
for a sleep, pacing or flush option and run again with it off.

**The fix.** Turn pacing off for measurements, and move any pause to a thread that the engine
does not wait for. Benchmark through the server at least once per change.

**Related.** [Trap 80](80-reasoning-parser-batches-sse-deltas.md) covers timings that the
stream parser distorts.

**Found.** 2026-12-27.

**Attribution.** Blackwellboy.
