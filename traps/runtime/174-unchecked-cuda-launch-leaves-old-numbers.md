# Trap 174: a CUDA launch that asks for too much shared memory fails, and an unchecked return value leaves old numbers in the buffer

**Found by Blackwellboy.**

**Status: measured here, raw not published.** Hit in our own kernels and fixed there.

**Symptom.** A kernel returns plausible but wrong numbers for some shapes or bit widths and
nothing raises. The output is whatever the buffer held before.

**Mechanism.** On the GPU we used, one block may use at most 101,376 bytes of shared memory, and
its static arrays and `cudaFuncAttributeMaxDynamicSharedMemorySize` count
together. Above that, setting the attribute fails and the launch fails too. Both
report it only through their return value. Code that ignores the value goes on and
reads the old buffer.

There is a second limit that is about speed, not errors. One SM has only about
that much shared memory for all its blocks, so two blocks run side by side on an
SM only if each stays under about 51,200 bytes.

**Stacks and builds bitten.** Hand-written CUDA kernels for quantized MoE weights on DGX Spark (GB10). Only some
bit widths needed too much memory, so the same kernel was correct for the others.

**The check.** Query the limit, then ask for more than it on purpose:

```cpp
int limit = 0;
cudaDeviceGetAttribute(&limit, cudaDevAttrMaxSharedMemoryPerBlockOptin, 0);
cudaError_t e = cudaFuncSetAttribute(
    kernel, cudaFuncAttributeMaxDynamicSharedMemorySize, limit + 1);
assert(e != cudaSuccess);   // must fail; your wrapper must report it
```

You are bitten if your code carries on after that call. A second test that needs no
code reading: fill the output buffer with NaN before the launch and look for NaN
afterwards.

**The fix.** Check the return value of every attribute call and every launch, and stop on an
error. Compute the shared memory each shape needs when the kernel is chosen, not
when it runs.

**Related.** [Trap 99](99-sdpa-causal-attention-fails-gfx1151.md) is another GPU error that shows up away from its cause.

**Found.** 2026-12-27.

**Attribution.** Blackwellboy.
