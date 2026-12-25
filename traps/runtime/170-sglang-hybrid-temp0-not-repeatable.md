# Trap 170: SGLang on a hybrid Mamba model gives five different answers to five identical temperature-0 requests

**Found by @scottleimroth.**

**Status: contributor-measured, conditions as reported.** Not independently
reproduced here. The cause is not known, and this is not claimed as an SGLang bug.

**Symptom.** The same prompt sent five times, one at a time, at temperature 0
with a fixed seed returns five completions with different wording and lengths.
Every answer is correct, so an outcome check passes. Anything that replays or
hashes output fails. Prompts of 3 and 19 tokens gave one hash in every arm, so a
quick test looks clean.

| Arm (long generation, 5 requests) | Distinct completions | Completion tokens |
|---|---|---|
| Model card recipe: EAGLE, float16 Mamba state, stochastic rounding | 5 | 183, 193, 198, 221, 243 |
| Stochastic rounding off | 5 | 216, 217, 228, 232, 235 |
| Stochastic rounding and speculation off | 5 | 191, 200, 209, 233, 236 |
| vLLM nightly, same checkpoint, MTP | 1 | one length |

**Mechanism.** Not established. Speculation and stochastic rounding were ruled
out one at a time. The FlashInfer Mamba backend, chunked prefill and kernel
autotuning were not varied.

**Stacks and builds bitten.** SGLang v0.5.20 (arm64 image `sha256:b0d8718a...`),
`nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4` at `8a115b9d`,
`--mamba-backend flashinfer --max-running-requests 2
--chunked-prefill-size 8192`, one DGX Spark (GB10).

**The check.** Send one prompt that produces at least 200 tokens five times, one
request at a time, at temperature 0 with a fixed seed, and hash each completion.
More than one hash means exact replay cannot be used on this server.

**The fix.** None found. Score outcomes over repeated runs instead of comparing
text. `--enable-deterministic-inference` was not tried; read
[trap 144](144-deterministic-flashinfer-workspace-hard-cap.md) first, because
that flag caps a workspace that long prompts need.

**Related.** [Trap 91](91-concurrency-nondeterminism-has-a-prompt-length-floor.md)
needs at least two requests at once. This one appears with one at a time.

**Found.** Reported 2026-10-16.

**Attribution.** @scottleimroth,
[issue #222](https://github.com/Blackwellboy/model-serving-minefield/issues/222).
