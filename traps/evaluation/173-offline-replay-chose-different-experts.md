# Trap 173: an offline MoE replay chose different experts from the engine, so its predicted gain was not real

**Found by Blackwellboy.**

**Status: measured here, raw not published.** Counts below are from our own logs of one model and one replay script.

**Symptom.** An offline replay of one layer promises a large accuracy gain. The same change
in the real engine shows nothing.

| | Offline replay, first layer | Whole model |
|---|---|---|
| Change in error | 34% less | 1.4% less, 95% interval 10% less to 8% more |
| Needed to be worth shipping | | 20% less |

**Mechanism.** The script rebuilt the input of the first layer one mixing step too early. The
router therefore saw the wrong vector and picked other experts: 38,526 of 91,080
choices differed from what the engine had picked. After the fix 905 differed, and
the gain in that layer was gone. A replay that routes differently is measuring a
different model, and its output still looks plausible.

**Stacks and builds bitten.** A custom MoE engine with a DeepSeek-V4.1-Flash build, 40 layers. Any offline
replay, pruning study or quantization study that rebuilds layer inputs by itself
can have this fault.

**The check.** Save the expert ids the engine really chose for a few texts, then compare them
with the replay, layer by layer. No GPU is needed once the ids are saved.

```python
# engine_ids, replay_ids: integer arrays [token, top_k], one pair per layer
import numpy as np
for layer, (a, b) in enumerate(zip(engine_ids, replay_ids)):
    diff = 1 - np.mean([len(set(x) & set(y)) / len(x) for x, y in zip(a, b)])
    print(layer, f"{diff:.2%} of choices differ")
```

You are bitten if any layer differs by more than about 1%. Then shift the replay
inputs by one row on purpose and confirm that the check fails, so you know it can.

**The fix.** Record the inputs each layer receives in the running engine and feed those to the
replay. Do not trust a result from one layer: run all layers before spending
hardware time on the idea.

**Related.** [Trap 50](50-hidden-state-dump-convention.md) is the same mistake with dumped hidden states.

**Found.** 2026-12-20.

**Attribution.** Blackwellboy.
