# Trap 47: prefix caching silently auto-disabled for hybrid/recurrent architectures

**Found by TheTom.**

**Status: contributor-measured, conditions as reported.** Measured by the contributor on their own hardware; conditions are stated in the entry. Not independently reproduced here. Raw is private and available to maintainers on request, which is why this is not 'reproduced here' (see [CONTRIBUTING](../../CONTRIBUTING.md#status-vocabulary)).

**Symptom.** An engine documented as having prompt/prefix caching re-prefills the **entire**
conversation on every agent turn. Time-to-first-token stays flat as the conversation grows instead
of collapsing after turn one. Any "agentic throughput" comparison against another engine is then
measuring two different workloads while appearing to measure two engines.

**Mechanism.** vLLM **auto-disables** prefix caching for hybrid mamba/DeltaNet models, because the
recurrent state is not checkpointable in that path. It says so once, in the startup log, and never
again:

```
enable_prefix_caching=False
```

Meanwhile a llama.cpp-family server checkpoints the recurrent state and reports **97 to 100% cache
hits** on the identical traffic (`cache=58055/59835` and similar in agent logs).

**Stacks and builds bitten.** vLLM 0.24-era serving hybrid Gated-DeltaNet / Mamba architectures.
Confirmed on a Qwen3.6-27B hybrid-linear-attention checkpoint. Not a flag you can override, it is a
capability gate.

**The check.** Two lines:

```bash
# 1. the log line, at startup
grep -i 'enable_prefix_caching' server.log

# 2. behavioral: same conversation, three consecutive turns; TTFT must fall after turn 1
python3 checks/cache_hit_probe.py --base-url $URL --model $M --turns 3
```

conversation and reports TTFT per turn plus any server-reported cache ratio.

```
$ python3 checks/cache_hit_probe.py --base-url $URL --model $M --turns 3
  turn 1 TTFT 5.48s   turn 2 TTFT 5.51s   turn 3 TTFT 5.55s
  VERDICT: flat TTFT across turns, prefix cache is not engaging
```

**The fix.** None client-side; choose the engine by **workload shape**, and state the shape whenever
you publish a throughput number for a hybrid model:

- **Cold, long-context, one-shot** (fresh 30K prompt to short answer): the re-prefilling engine
wins,
  roughly **2x faster TTFT**.
- **Growing agent conversation**: the caching engine wins, because cached turns are decode-bound.

Measured on the same model, same box, prefill = 4,030-token prompt to 5-token reply, decode =
24-token prompt to 400-token generation, greedy, single request, warm server:

| | llama.cpp + MTP | vLLM, no MTP | vLLM + MTP |
|---|---|---|---|
| prefill tok/s | 3,400 | 6,530 | **6,636** |
| decode tok/s | **109** | 63.8 | 97.9 |

The prefill advantage largely evaporates under real agent traffic where the caching engine hits
97 to 100%. Neither column is "the faster engine."

**A second route to the same state, reported by @scottleimroth**
([#221](https://github.com/Blackwellboy/model-serving-minefield/issues/221);
contributor-measured, not reproduced here). NVIDIA's model card recipe for
`nvidia/NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB` on vLLM
`0.32.0rc1.dev100+g77154ca61` logs that prefix caching is on, yet a repeated
prompt reuses 0 tokens.

| Arm | Cached tokens over a 720-token probe |
|---|---|
| Card recipe with its DFlash drafter | 0 |
| Three prefix flags added, no drafter | 640 |
| Three prefix flags added, with the drafter | 0 |

The flags are `--block-size 64 --prefix-match-unit 16
--enable-mamba-shared-prefix-checkpoint`. The card recipe without the drafter also
showed 0 cached tokens on a repeated request. The drafter decoded faster (85.1
against 29.0 tok/s), so its cost only shows on repeated long prompts. So trust
the cached-token count, not the startup log line. One model, one build, one box;
whether the drafter's lack of reuse is intended is not known.

**Correction worth copying.** Our first writeup claimed the vLLM side capped at 32K context. That
was
**our own** conservative `--max-model-len`, set during an unrelated OOM fight and never re-probed , 
the KV pool actually held 93,934 tokens (visible in the `GPU KV cache size` log line). The real
structural gap was prefix caching, not context. Re-probe your own limits before attributing them to
the engine.

**Found.** 2026-07-11.

**Attribution.** TheTom. Second route by @scottleimroth, issue #221.

**Check script.** [`checks/cache_hit_probe.py`](../../checks/cache_hit_probe.py) declares the negative and empty-set controls required by [the check contract](../../checks/README.md), so it is able to report a problem. The inline assertion above remains the check; the script is a convenience wrapper for it.
