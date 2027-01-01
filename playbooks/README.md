# Playbooks

Ordered checklists for jobs people are actually doing when they arrive here.
Symptom playbooks name the entry each step guards and the check to run.

Nothing in a **symptom** playbook invents a new trap. Every step is a published
entry in this registry, sequenced. If a step surprises you, follow its link:
the entry carries the mechanism, the status label, and what was and was not
measured.

Research-integrity playbooks document how to keep **target bugs** distinct from
**research-stack bugs** (harness, scorer, agent evidence). They do not allocate
trap numbers.

| Playbook | Use it when |
|---|---|
| [The server will not start](server-will-not-start.md) | The container exits, hangs before it is ready, or fails on the first request |
| [The server hangs or the reply is empty](server-hangs-or-replies-empty.md) | Requests never finish, or come back as HTTP 200 with nothing in them |
| [Streaming shows nothing](streaming-shows-nothing.md) | The same prompt works without streaming and is blank, late or misplaced with it |
| [Tool calls fail](tool-calls-fail.md) | The agent describes a tool, calls it empty, or stops after the first result |
| [The quantized model is slow or wrong](quantized-model-is-slow-or-wrong.md) | A smaller format should be fast and nearly as good, and one of the two is not true |
| [Make an engine faster safely](make-an-engine-faster-safely.md) | You change kernels, engine code or settings for speed and must not change the answers |
| [Before you publish an A/B](before-you-publish-an-ab.md) | You have a delta between two arms and you are about to write it down |
| [Thinking died when I made it multi-turn](thinking-died-multi-turn.md) | Single-turn reasons, multi-turn does not, and the model still sounds fine |
| [Porting a harness to a new server](porting-a-harness.md) | Code that measured correctly on one stack is now pointed at another |
| [Long context looks broken](long-context-looks-broken.md) | A long window accepts your prompt and answers from nowhere near the start |
| [Reading a soak](reading-a-soak.md) | One configuration ran for hours and you are about to call a moving aggregate "drift" |
| [Agentic research integrity](agentic-research-integrity.md) | Agent/harness evidence must not self-certify; lifecycle and Evidence Packet |
| [Minefield repro loop](minefield-repro-loop.md) | Pin → hypothesise → control → attribute → promote (doctrine only) |

**One caveat.** [Reading a soak](reading-a-soak.md) is
the only playbook whose steps are not all previously published entries: its
weighted-aggregate reasoning is adapted from
[Hikari's per-domain evaluation discipline](https://github.com/hikarioyama/Hikari-knowledge)
(MIT), and the measured Simpson's-paradox example in it is ours and new. It is
credited in the playbook text.

## One rule that belongs to all 13

**Readiness is a completed generation, not an endpoint answering.** Wherever a
playbook says "wait for the lane", that means one small request with a real
token budget that returns content. `/v1/models` answering is not readiness: on
most stacks that route responds as soon as the HTTP server binds, which is
minutes before a large checkpoint can generate. The full statement, and the two
things it has already cost, are in
[doctor/README.md](../doctor/README.md#readiness-is-a-completed-generation-not-an-endpoint-answering).

## If you would rather not work through a list

[Run the doctor](../doctor/) against the endpoint. It implements checks for
70 of this registry's 189 numbered entries, it is a thinking-stack preflight
rather than a broad bill of health, and it prints its own coverage every run.
