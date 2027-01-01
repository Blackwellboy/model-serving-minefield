# Playbook: the quantized model is slow, or its answers are wrong

Use this when a smaller format was supposed to be fast and nearly as good, and one of
the two is not true.

## 1. Find out which kernels really run

A label such as FP4 says how the weights are stored, not how they are computed ([trap 10](../traps/quantization/10-quant-label-is-not-the-kernel-path.md)).
Read the start-up log for the kernel or backend names. Low power draw at high GPU use
points to a slow path or an old binary ([trap 46](../traps/versioning/46-stale-build-missing-arch-kernel.md)). Measure it with
[`checks/util_vs_power_tell.sh`](../checks/util_vs_power_tell.sh).

## 2. Slow: look for a silent fallback

- Some pairs of key and value cache formats run on the CPU without an error ([trap 45](../traps/quantization/45-fa-all-quants-cpu-fallback.md)).
- Flash attention is off, and depth makes it worse ([trap 18](../traps/runtime/18-flash-attention-off-halves-deep-decode.md)).
- Part of the model went to another device ([trap 97](../traps/runtime/97-partial-offload-is-invisible-in-log-and-props.md), [trap 39](../traps/runtime/39-device-map-auto-offloads-and-returns-garbage.md)).
- The model waits for something other than the quantized layers ([trap 102](../traps/quantization/102-nvfp4-bottleneck-is-bf16-gemm-not-moe.md), [trap 177](../traps/evaluation/177-kernel-saving-does-not-reach-the-step.md)).
- A large table is read from disk ([trap 179](../traps/runtime/179-lookup-table-read-through-page-cache.md)).

## 3. Wrong: compare with the original, in steps

Ask for simple facts first. A fast model that no longer knows basic facts is usually a
fault in the files or settings, not the price of fewer bits ([trap 27](../traps/quantization/27-nvfp4-accuracy-cliff-config-misses.md)).

Then compare weights and outputs layer by layer with
[`checks/dequant_fidelity.py`](../checks/dequant_fidelity.py). A cosine of 0.92 is
broken, not "close" ([trap 44](../traps/quantization/44-fp4-dequant-scale-swizzle-layout.md)). Test long and batched prompts too ([trap 180](../traps/evaluation/180-short-single-prompt-gate-misses-batched-drift.md)).

## 4. Is the drafter broken rather than the model?

Turn speculative decoding off. If the speed barely changes, acceptance was already
bad: the drafter's layers may have been left in another format ([trap 109](../traps/quantization/109-requant-skips-draft-layer-experts.md)) or missed by the
loader ([trap 133](../traps/runtime/133-dspark-loader-drops-shared-expert.md)). If only some languages are slow, look at the drafter's word list
([trap 186](../traps/runtime/186-drafter-word-list-excludes-other-languages.md)).

## 5. Measure the loss fairly

Give both arms the same sampling ([trap 17](../traps/evaluation/17-per-arm-recommended-sampling-confound.md)), the same token limit, and a limit that does
not cut one arm more often ([trap 36](../traps/evaluation/36-token-cap-is-an-arm-level-handicap.md)). Know how much two identical runs differ ([trap 35](../traps/evaluation/35-identical-weights-do-not-score-identically.md))
before you call a small gap a loss. Then follow
[Before you publish an A/B](before-you-publish-an-ab.md).

## Done when

You can name the kernel path, and the gap to the original is stated with the number of
questions and the size of difference that number can detect.
