# Trap 182: 24 configured slots do not mean 24 long chats fit

**Found by Blackwellboy.**

**Status: measured here, raw not published.** One build before and after a memory fix.

**Symptom.** The server accepts its slot setting and starts. Short load tests pass. With long
chats, memory runs down and the run stops well before all slots are used.

| 24 slots, 8 users, 60 chats | Chats finished | Lowest free memory |
|---|---|---|
| Before the fix | stopped after 16 | 1,518 MiB |
| After the fix | 60 | 3,029 MiB |

**Mechanism.** The slot number limits how many requests are admitted. It does not reserve memory
for the longest chat in every slot. In this build memory kept
shrinking as new chats were added.

**Stacks and builds bitten.** A custom MoE engine on two DGX Sparks (GB10) with a context pool of 1M tokens shared
by the slots. Applies to any server whose slot or sequence count is set apart from
its cache size.

**The check.** Run more chats than slots, each at your real length, and record free memory on every
machine every few seconds. Stop at a safe floor. You are bitten if free memory is
still falling after the slots have all been used once.

**The fix.** Size the cache for the chats you expect and set the slots from that. Accept a slot
number only after a run in which every chat finished and the lowest free memory
levelled out.

**Related.** [Trap 106](106-kv-occupancy-ceiling-is-not-a-leak.md): memory that
rises and then stays flat is not this fault.

**Found.** 2026-12-22.

**Attribution.** Blackwellboy.
