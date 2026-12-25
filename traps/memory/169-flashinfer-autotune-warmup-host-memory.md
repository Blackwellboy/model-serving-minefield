# Trap 169: vLLM's FlashInfer autotuning at warm-up can take tens of GiB of host memory after the weights have loaded

**Found by @scottleimroth.**

**Status: contributor-measured, conditions as reported.** Not independently
reproduced here. One failed boot and one control.

**Symptom.** On a 128 GB unified-memory box the weights load normally and free
memory holds steady. Then, during warm-up, it falls by about 32 GiB in three
minutes and a memory guard stops the server before it answers anything.

| Seconds from launch | Free host memory (`MemAvailable`) |
|---|---|
| 0 | 117.5 GiB |
| 60 to 240 (weights loading, 70.1 GiB) | 39.6 to 40.8 GiB |
| 301 to 361 | 46.2 to 46.6 GiB |
| 542 | 38.9 GiB |
| 602 | 21.7 GiB |
| 663 | 13.5 GiB |
| 712 (stopped by an 8 GiB guard) | 6.3 GiB |

**Mechanism.** Partly established. The engine log shows FlashInfer's autotuner
running during the drop, on `trtllm::fused_moe::gemm2` (17 of 21 profiles) at
the stop. Which memory pool it allocates from was not traced.
`--gpu-memory-utilization 0.75` did not prevent the drop.

**Stacks and builds bitten.** vLLM `0.32.0rc1.dev190+g3f1bcfd82`,
`nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4` at `8a115b9d`,
262,144-token window, `--max-num-seqs 2`, MTP with 5 draft tokens, one DGX Spark
(GB10, 128 GB). Not tested: other models, other builds, separate GPU memory.

**The check.** Log free memory once a second from launch until the first answer,
and line it up with the autotuner lines in the engine log:

```bash
while sleep 1; do echo "$(date +%s) $(awk '/MemAvailable/{print $2}' /proc/meminfo)"; done > mem.log
```

You are bitten if memory falls sharply after "Model loading took" while the
autotuner is profiling, and does not fall with autotuning off.

**The fix.** Start with `--no-enable-flashinfer-autotune`. The same image and
checkpoint then served with 22.5 GiB free once loaded, and never fell below
18.4 GiB in later benchmark runs. The speed autotuning might have gained was not
measured.

**Limits.** 32 GiB is the drop up to the guard stop, so it may be a floor.
Whether the memory is released when tuning ends is unknown.

**Found.** Reported 2026-10-16.

**Attribution.** @scottleimroth,
[issue #219](https://github.com/Blackwellboy/model-serving-minefield/issues/219).
