# Trap 172: TensorFold ties an omitted seed to the prompt, so repeated samples are the same sample

**Found by @scottleimroth.**

**Status: contributor-measured, conditions as reported.** The seed rule was read
here in TensorFold source at `17c73e1`. The runs were not repeated here.

**Symptom.** You send the same prompt several times at a temperature above 0 to
take a median, a vote or the best of n. Every reply is byte-identical, so the
extra draws add nothing. Every request returns HTTP 200 and nothing in the
response says so.

| 30 prompts, temperature 0.6, top_p 0.95, no seed, 3 draws | Identical |
|---|---|
| Reply text | 30 of 30 |
| Completion tokens | 30 of 30 |
| Reasoning length | 30 of 30 |

With a different `seed` per draw, item totals differed on 29 of 29, 25 of 29 and
27 of 29 pairs.

**Mechanism.** `server/request_options.py` derives an omitted seed from the
prompt. This is deliberate, and it makes sampled output repeatable. Many other
engines use a fresh random seed instead, so code written for them silently gets
n copies of one sample. `TENSORFOLD_SEED_SALT` is set once per server, so it does
not separate repeated requests to that server.

**Stacks and builds bitten.** TensorFold 0.6.5 (CUDA), a Qwen3.8-27B-family NVFP4
checkpoint with a DFlash2 drafter, `--parallel 2`, one DGX Spark (GB10).

**The check.** Send one prompt twice at temperature 0.6 with no `seed`, then twice
with different seeds, and hash the replies. You are bitten if the first pair
matches and the second pair differs.

**The fix.** Send a different `seed` with every draw. Before trusting a median or a
vote, check that the draws really differ.

**Related.** [Trap 91](../runtime/91-concurrency-nondeterminism-has-a-prompt-length-floor.md)
is the opposite surprise: output that should repeat and does not.

**Found.** Reported 2026-10-25.

**Attribution.** @scottleimroth,
[issue #227](https://github.com/Blackwellboy/model-serving-minefield/issues/227).
