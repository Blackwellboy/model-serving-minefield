# Trap 180: a quality gate of short single prompts passes a kernel that changes answers on long or batched ones

**Found by Blackwellboy.**

**Status: measured here, raw not published.** Real text was read again by both kernels and the top next token compared.

**Symptom.** A new attention kernel passes its gate with 100% agreement. In service it picks
other tokens than the exact kernel.

| Same kernel, compared with the exact one | Next tokens changed |
|---|---|
| Gate: 320 positions, short single prompts | 0 |
| 24 texts at once | 4.88% |
| Long documents | 3.70% |
| Short documents, many positions | 5.79% |

Two exact kernels compared with each other changed 0.

**Mechanism.** The gate never ran the shapes where the kernel takes its approximate path. In this
case the change did no measurable harm: the next token was right 80.23% of the time
against 80.24% on long documents. The trap is that the gate reported "identical",
and nobody knew otherwise until the second test.

**Stacks and builds bitten.** A custom sparse-attention kernel with a DeepSeek-V4.1-Flash build. Applies to any
kernel change that is checked only with short prompts.

**The check.** Take a few thousand positions of real text. Compare the top next token of the new
and the old kernel in three layouts: short and alone, long and alone, and many at
once. Add the old kernel against itself as the control. You are bitten if the first
layout agrees and one of the others does not.

**The fix.** Gate on all three layouts. If the kernel does change tokens, say so and measure the
accuracy with enough positions to see a loss that would matter.

**Related.** [Trap 35](35-identical-weights-do-not-score-identically.md) gives the agreement
floor for scored answers.

**Found.** 2026-12-18.

**Attribution.** Blackwellboy.
