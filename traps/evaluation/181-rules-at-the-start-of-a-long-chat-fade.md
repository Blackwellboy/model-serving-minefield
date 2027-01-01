# Trap 181: rules at the start of a very long chat can be broken more often, and repeating them near the end helps

**Found by Blackwellboy.**

**Status: measured here, raw not published.** Small counts, one made-up task. Read it as a warning, not as a rate.

**Symptom.** An assistant follows its instructions in a short chat and starts to slip once the
chat is hundreds of thousands of tokens long. The slips are small: a wrong number of
bullets, a missing separator. No reply dropped the rules altogether.

| 12 rules given at the start; replies of 48 that broke one | Setup A | Setup B |
|---|---|---|
| Short chat | 0 | 4 |
| 197K tokens | 1 | 8 |
| 197K tokens, rules repeated | 0 | 0 |
| 432K tokens | 7 | not run |
| 432K tokens, rules repeated | 1 | not run |

The limits were written down before the run (one-sided Fisher tests). Setup A was
worse at 432K than in a short chat (p = 0.006) and not at 197K (p = 0.5). Setup B was
**not** shown to get worse with length (p = 0.18). Repeating the rules helped both
(p = 0.03 and p = 0.003).

**Mechanism.** Not established. Repeating the rules goes with fewer slips at every length tested.
Whether the model could still quote the rules was not tested, and neither was
repeating them in a short chat.

**Stacks and builds bitten.** Two DeepSeek-V4.1-Flash builds on two custom engines, thinking off, temperature 0
and 1. The filler was made-up log lines.

**The check.** Give 12 rules that a script can verify, such as a fixed ending or a forbidden word.
Ask 48 questions in a short chat, 48 at your real working length, and 48 at that
length with the rules repeated. Count replies that break a rule.

**The fix.** Repeat the standing instructions close to the newest message. Ours took 138 tokens.
Do not use a needle test as proof that instructions still hold.

**Related.** [Trap 61](61-advertised-window-fails-silently.md) and [trap 55](55-supported-context-is-not-trained-context.md).

**Found.** 2026-12-21.

**Attribution.** Blackwellboy.
