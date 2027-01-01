# U40: greedy answers of an NVFP4 MoE model change from one vLLM restart to the next

**Reported by @aijanai.**

**Status: upstream-reported.** Nobody here has reproduced this.

**Maintainer engagement: none.**

**Issue state: open.**

**Primary source.** [vLLM issue #66904](https://github.com/vllm-project/vllm/issues/66904), read on 2027-01-01 in a copy saved on 2026-11-11. Proposed fix: [PR #66905](https://github.com/vllm-project/vllm/pull/66905).

**Symptom.** The same prompt at temperature 0 gives another completion after a restart.
With the default, one tuning cache gave 3 different completions in 4 restarts and a
second cache gave 2. With the option off, all 8 restarts gave the same one.

**Mechanism.** FlashInfer's MoE kernel has an option, `use_fused_finalize`, that is on
by default. It lets the autotuner choose kernels that FlashInfer documents as not
repeatable from run to run. vLLM did not pass the option on, so users could not turn it
off. Turning it off cost speed in the report: 17.6 against 14.4 tok/s with one cache,
16.8 against 15.3 with the other.

**Reported on.** FlashInfer 0.7.2.post1, torch 2.14.0, a vLLM development build
(`gf0cd8d498`), DGX Spark (GB10, SM121).

**What we have not done.** We have not repeated the restarts.

## If you have this stack

Restart the server four times with the same tuning cache. After each start, send the
same five prompts at temperature 0, one at a time, and hash the replies. Repeat with the
option set to false in the call.

**CONFIRM.** Hashes differ between restarts by default and agree with the option off.

**REFUTE.** Hashes agree in both arms, or differ in both.

## Attribution

@aijanai, vLLM issue #66904. [Trap 91](../traps/runtime/91-concurrency-nondeterminism-has-a-prompt-length-floor.md)
covers changes inside one server.
