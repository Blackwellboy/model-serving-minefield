# U43: on Gated DeltaNet models, SGLang's prefill padding can shift token probabilities

**Reported by @Ant39140.**

**Status: upstream-reported.** Nobody here has reproduced this.

**Maintainer engagement: maintainer responded.**

**Issue state: open.**

**Primary source.** [SGLang PR #49613](https://github.com/sgl-project/sglang/pull/49613), read on 2027-01-01 in a copy saved on 2026-11-26. A collaborator, @BBuf, asked for the change to land together with PR #52384 because alone it slows the default path.

**Symptom.** The same prompt gives slightly different token probabilities depending on
how many tokens were processed together when it was read. A comparison of two models,
or of two prompts with different lengths, can pick this up as a real difference.

**Mechanism, by the PR.** Prefill with CUDA graphs rounds the number of tokens up to a
prepared size. Some matrix libraries choose another way to add up the numbers when that
size changes. In Gated DeltaNet layers the small difference enters a state that is
carried on, and that is stored for later cache hits.

**Reported on.** RTX PRO 6000 Blackwell (SM120), Torch 2.14.1+cu130, FlashInfer 0.7.4,
sglang-kernel 0.4.11, `nvidia/Qwen3.8-27B-NVFP4`.

**What we have not done.** We have not measured the size of the shift.

## If you have this stack

Ask for the log-probabilities of the same prompt with prefill graphs on and off, at a
few lengths just below and above a prepared size.

**CONFIRM.** The values differ with the graphs on and agree when the exact length is
used.

**REFUTE.** The values agree at every length, or differ equally without graphs.

When you compare two models, keep prompt lengths and graph settings the same.

## Attribution

@Ant39140, SGLang PR #49613. This registry has not reproduced it.
