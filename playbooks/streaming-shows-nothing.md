# Playbook: streaming shows nothing, or shows it in the wrong place

Use this when the same prompt works without streaming and is blank, late or misplaced
with it.

## 1. Save the raw stream before you touch the client

```bash
curl -sN http://HOST:PORT/v1/chat/completions -H 'content-type: application/json' \
  -d '{"model":"MODEL","stream":true,"stream_options":{"include_usage":true},"messages":[{"role":"user","content":"What is 17 + 25? Think first."}],"max_tokens":2048}' \
  | tee stream.txt | grep -o '"\(content\|reasoning\|reasoning_content\)":"[^"]*"' | head -40
```

Everything below is decided by this file.

## 2. Which field carries the text?

- The text is in `reasoning` or `reasoning_content` and `content` stays empty: [trap 23](../traps/reasoning/23-streaming-answer-lands-in-reasoning-channel.md).
- Your client reads one reasoning name and the server writes the other: [trap 1](../traps/reasoning/01-reasoning-field-two-names.md).
- A lone `</think>` is in `content`: [trap 2](../traps/template/02-orphaned-think-close-tag.md).
- Thinking is off and reasoning still appears in `content`: [trap 126](../traps/reasoning/126-ling-thinking-false-spills-reasoning-into-content.md).

## 3. Does the text arrive in lumps?

Put a time next to each chunk. A reasoning parser can hold text back and release it in
blocks, so time to first token and speed from this stream are wrong ([trap 80](../traps/runtime/80-reasoning-parser-batches-sse-deltas.md)). With
speculative decoding, one chunk can hold several tokens, so chunks are not tokens
([U21](../upstream/U21-spec-decode-stream-chunks-are-not-tokens.md)). If each step is a
few milliseconds longer than the engine reports, look for a pause in the server
([trap 175](../traps/runtime/175-server-sleeps-between-streamed-tokens.md)).

## 4. Does the stream end early?

A validation error can arrive inside an HTTP 200 stream
([U12](../upstream/U12-sglang-streaming-validation-http200.md)), so search the file for
`error`. If there is no chunk at all before the connection closes, compare the
client's idle limit with the time to the first token ([trap 189](../traps/runtime/189-stall-timer-kills-slow-prefill.md)).

## 5. Are the counters right?

Two reasoning tokens with no reasoning text are empty markers ([trap 158](../traps/reasoning/158-empty-thought-markers-count-as-reasoning.md)). Zero reasoning
tokens beside reasoning text mean that the server does not count them ([trap 185](../traps/evaluation/185-reasoning-tokens-zero-while-reasoning-present.md)).

## Done when

The streamed `content` joined together equals the reply without streaming for the same
prompt at temperature 0, or you can name the reason why it cannot.
