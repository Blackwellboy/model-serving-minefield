# Playbook: the server hangs, or the reply is empty

Use this when requests never finish, when they return HTTP 200 with nothing in
`content`, or when a lane that was fine is now stuck. Go in order: the first steps
take a minute and rule out the most.

## 1. Send one tiny request with room to answer

```bash
curl -s --max-time 120 http://HOST:PORT/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{"model":"MODEL","messages":[{"role":"user","content":"What is 17 + 25?"}],"max_tokens":2048}'
```

Keep the whole reply. `/health` and `/v1/models` prove only that a process answers
HTTP ([trap 112](../traps/runtime/112-process-liveness-is-not-model-readiness.md)). Ask a question whose answer is not in the prompt, or a model that
restates the task can pass ([trap 187](../traps/evaluation/187-readiness-check-finds-the-answer-in-the-reasoning.md)).

## 2. HTTP 200 and empty `content`

Read `finish_reason`, `usage` and the reasoning field together.

- `length`, and the token count equals `max_tokens`: thinking used the whole budget.
  Raise the limit ([trap 12](../traps/evaluation/12-empty-content-at-token-ceiling.md)).
- You set a thinking budget: the cut itself can hide the answer ([trap 164](../traps/reasoning/164-thinking-budget-cut-hides-the-answer.md)).
- `stop`, with text in the reasoning field: the answer was filed as reasoning
  ([trap 64](../traps/reasoning/64-answer-lands-in-reasoning-on-toggle-conflict.md), [trap 162](../traps/reasoning/162-thinking-on-short-answer-never-closes-think-block.md)).
- Only the streamed version is empty: go to
  [Streaming shows nothing](streaming-shows-nothing.md).

Do not use `finish_reason` alone as the verdict ([trap 16](../traps/evaluation/16-finish-reason-is-not-a-failure-signal.md)).

## 3. No reply at all

- Is the process you started the one that holds the port? An old process can keep it
  after a restart that reported success ([trap 53](../traps/runtime/53-config-edit-never-took-effect.md)).
- Does the request hang only from one client? Compare with `curl` on the server
  itself. A dead IPv6 route adds about 30 seconds that the server never sees ([trap 48](../traps/routing/48-dual-stack-mdns-latency-tax.md)).
- Is a proxy retrying a clean rejection? Look for the first error in its log, not the
  last ([trap 146](../traps/routing/146-gateway-retry-hides-context-rejection.md)).
- Does the client give up before the first token on long prompts ([trap 189](../traps/runtime/189-stall-timer-kills-slow-prefill.md))?

## 4. It worked for hours and then stopped

- Two or more machines: check whether every rank is at the same point. One rank inside
  a collective that the other never entered is [trap 160](../traps/runtime/160-sustained-tp-rank-divergence-build-scoped.md).
- A GPU error such as `operation not permitted` after long uptime: check whether the
  container can still open the GPU devices, before you blame the model
  ([U38](../upstream/U38-docker-systemd-daemon-reload-revokes-gpu-devices.md)).
- Memory: compare free memory at the start and now. Rising and then flat is normal
  ([trap 106](../traps/memory/106-kv-occupancy-ceiling-is-not-a-leak.md)); still falling after every slot was used is not ([trap 182](../traps/memory/182-slot-count-is-not-capacity.md)).

## 5. It will not come back after a kill

Look for a leftover engine process that still holds GPU memory ([trap 123](../traps/runtime/123-vllm-v1-enginecore-orphan-holds-gpu-memory.md)), and give the
container time to return its memory before you call it a capacity problem ([trap 81](../traps/memory/81-stopped-container-has-not-released-memory.md)). On
unified memory, the old weight files can also be in the way ([trap 176](../traps/memory/176-page-cache-of-last-engine-starves-the-next.md)).

## Done when

The request from step 1 returns the right answer in `content` with
`finish_reason: "stop"`, three times in a row, from the client that had the problem.
