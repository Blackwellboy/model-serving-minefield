# Trap 178: a shortcut that looks at other rows in the batch makes an answer depend on who else is being served

**Found by Blackwellboy.**

**Status: measured here, raw not published.** Two shortcuts on one engine; counts from our own repeat test.

**Symptom.** At temperature 0 the same prompt gives one answer when it is alone and another
when other requests run beside it. With one shortcut, 0 or 1 of 20 repeats matched.

**Mechanism.** The engine skipped or regrouped MoE expert work to save time, and the decision used
the other rows of the batch. So the arithmetic for your request changed with its
neighbours. A rule that read only the token's own row did not do this.

A milder form keeps the same experts but sums them in another order depending on
how many rows share an expert. We saw differences up to 0.9% of a row's largest
value, enough to flip a close choice of token.

**Stacks and builds bitten.** A custom MoE engine. Any server that prunes, caches or regroups work
per batch can do this. It is separate from the ordinary rounding differences that
batching causes.

**The check.** Send one prompt 20 times alone, then 20 times while seven other prompts run, at
temperature 0. Hash the replies. Repeat with the shortcut off. You are bitten if the
shortcut on gives clearly more distinct replies than the shortcut off.

**The fix.** Decide per row, from that row's own values. Keep a switch that turns the shortcut
off, and use it for evaluations and for anything that must repeat.

**Related.** [Trap 91](91-concurrency-nondeterminism-has-a-prompt-length-floor.md) is the version without any shortcut.

**Found.** 2026-12-29.

**Attribution.** Blackwellboy.
