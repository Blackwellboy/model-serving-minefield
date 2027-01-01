# Trap 184: an agent client replays all old reasoning because the model's name contains a certain word

**Found by Blackwellboy.**

**Status: measured here, raw not published.** One long agent session, read from the client's own log.

**Symptom.** Prompts are far longer than the visible conversation. In one session the active
messages held 1,153,021 characters, and 454,892 of them (39.5%) were old reasoning.
The last prompt was 382,258 tokens.

**Mechanism.** Some APIs reject a history whose reasoning is missing, so the client has a rule that
sends it all back. It applied the rule to every model whose name contains
`deepseek`, whatever server was behind it. Our server did not need it: the same
history returned HTTP 200 with the full text, with no field, with a single space, and
with one old turn missing.

**Stacks and builds bitten.** Hermes Agent with a DeepSeek-V4.1-Flash build on a local server, December 2026. Any
client that chooses its history format by model name can do this.

**The check.** Add up the characters in `reasoning_content` (or `reasoning`) over the messages the
client sends, and divide by all characters. Then send one saved history with and
without old reasoning and see whether the server accepts both. You have a choice to
make if the share is large and both return 200.

**The fix.** Choose the rule by server, not by name. Whether to drop old reasoning is a quality
question: [trap 4](../template/04-history-reasoning-stripping.md) shows a model that
stops thinking when it is removed. So test with your own tasks before you change it,
and expect one full read of the prompt after the change, because the cached prefix no
longer matches.

**Related.** [Trap 20](20-reasoning-write-field-name-diverges.md) covers which field the server reads.

**Found.** 2026-12-20.

**Attribution.** Blackwellboy.
