# Trap 177: a kernel benchmark saves milliseconds that the full step never shows

**Found by Blackwellboy.**

**Status: measured here, raw not published.** From our own list of 13 tested changes on one engine.

**Symptom.** A kernel is clearly faster by itself. You add up the saving over all calls and
expect a faster model. The full step hardly moves.

Over 13 changes with a predicted saving in milliseconds, 0 to 20% of the prediction
arrived. The median was about 0.

**Mechanism.** The kernel was not what the step was waiting for. One loop took 6.4 ns alone for a
small tile of weights and 21 to 24 ns for the same work inside the whole kernel; the
rest was waiting for memory. Making the 6.4 ns shorter cannot remove the wait.

**Stacks and builds bitten.** Custom CUDA kernels for quantized MoE models on DGX Spark (GB10), where decode is
limited by memory bandwidth. The size of the gap will differ elsewhere, and some
savings do arrive in full.

**The check.** Measure the same change twice: the kernel alone, and the whole step through the
server, in the order old, new, new, old on the same prompts. Divide the real saving
by the predicted one and keep that number for every change. You are bitten if the
ratio stays near zero.

**The fix.** Use the kernel benchmark to reject ideas, not to accept them. Before writing a
kernel, work out how many bytes it stops reading per token: on a bandwidth-limited
machine that bounds the gain. Scale predictions by your own past ratio.

**Related.** [Trap 102](../quantization/102-nvfp4-bottleneck-is-bf16-gemm-not-moe.md): profile
first, then tune.

**Found.** 2026-12-20, from a list kept over earlier changes.

**Attribution.** Blackwellboy.
