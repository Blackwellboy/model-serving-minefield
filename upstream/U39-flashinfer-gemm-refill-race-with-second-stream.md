# U39: a FlashInfer FP8 kernel can return a wrong block when other work runs on the GPU at the same time

**Reported by @Thireus.**

**Status: upstream-reported.** Nobody here has reproduced this.

**Maintainer engagement: none.**

**Issue state: open.**

**Primary source.** [FlashInfer issue #7675](https://github.com/flashinfer-ai/flashinfer/issues/7675), read on 2027-01-01 in a copy saved on 2026-10-28. Proposed fix: [PR #7676](https://github.com/flashinfer-ai/flashinfer/pull/7676). Check both for changes since.

**Symptom.** A matrix kernel is exact when it runs alone. When a second CUDA stream is
busy, it sometimes returns one wrong output tile. The reporter saw it in CUDA graph
replays.

**Mechanism, by the reporter's analysis.** The kernel copies the next block of data
into a slot of shared memory before the previous readers are guaranteed to be done with
it. The proposed fix is one memory fence after the wait for an empty slot.

**Reported on.** FlashInfer 0.7.2, CUDA 13.3, PyTorch 2.14.1, RTX 5090 and RTX PRO 6000
Blackwell (SM120).

**What we have not done.** We have not run the reproducer or the fix.

## If you have this stack

Run the kernel many times on fixed inputs and compare every output byte: once alone, and
once while another stream copies memory and multiplies matrices. Then add the fence.

**CONFIRM.** Outputs differ only with the second stream busy, and the fence removes it.

**REFUTE.** Outputs also differ alone, or the fence changes nothing.

## Attribution

@Thireus, FlashInfer issue #7675. This registry has not reproduced it.
