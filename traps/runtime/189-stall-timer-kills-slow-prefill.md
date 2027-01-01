# Trap 189: a client's stalled-stream timer kills a slow prefill, and the retries make it look like truncated output

**Found by Blackwellboy.**

**Status: measured here, raw not published.** One agent session. The fix was applied; the failing prompt was not run again under both settings.

**Symptom.** An agent prints "continuation 1/4, 2/4 ..." and says the stream ended early. The
server is healthy and the context is far from full. Raising `max_tokens` changes
nothing.

**Mechanism.** The client stops a stream that is silent for 180 seconds. It used the same timer for
the wait before the first token. With 36K to 41K tokens of context on a slow local
server, reading the prompt took longer than that, so no chunk had arrived at all. The
client then treated the empty reply as cut short and asked for a continuation, up to
four times, each of which had to read the prompt again.

**Stacks and builds bitten.** Hermes Agent 0.21.2 with a DeepSeek-V4.1 build on a local server that runs two
requests at once. Any client, proxy or load balancer with one idle timer can do this.

**The check.** Measure two times separately: until the first chunk, and the longest gap between later
chunks. You are bitten if the first is longer than the client's idle limit and the
killed replies have zero characters.

**The fix.** Use a separate and much longer limit for the first token; we chose 900 seconds. Do
not continue a reply that has no text: retry once, or report the timeout. Sending
keep-alive comments during prefill also helps clients that count any bytes.

**Related.** [Trap 146](../routing/146-gateway-retry-hides-context-rejection.md) is another retry
loop that hides the first error.

**Found.** 2026-09-15.

**Attribution.** Blackwellboy.
