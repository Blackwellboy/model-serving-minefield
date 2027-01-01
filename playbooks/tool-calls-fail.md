# Playbook: tool calls fail, loop or come out as text

Use this when an agent describes a tool instead of calling it, calls it with no
arguments, or stops after the first result.

## 1. One tool, one request

```bash
curl -s http://HOST:PORT/v1/chat/completions -H 'content-type: application/json' -d '{
 "model":"MODEL","max_tokens":2048,
 "messages":[{"role":"user","content":"What is the weather in Paris? Use the tool."}],
 "tools":[{"type":"function","function":{"name":"get_weather","description":"Weather for a city",
   "parameters":{"type":"object","properties":{"city":{"type":"string"}},"required":["city"]}}}]}'
```

You want `tool_calls` with `{"city": "Paris"}`.

- The call is in `content` as text: the template or the tool parser is not switched on
  ([trap 19](../traps/tools/19-missing-jinja-breaks-tool-parsing.md)).
- The call is inside the reasoning: [trap 26](../traps/tools/26-tool-call-inside-unclosed-think.md).
- `tool_choice` has no effect: [trap 78](../traps/tools/78-tool-choice-accepted-and-ignored.md).

## 2. Now the second turn

Send back the call and a tool result, and ask for the answer. Most failures are here.

- The model calls again with empty arguments: the template drops arguments that are a
  JSON string ([trap 43](../traps/template/43-tool-args-string-not-mapping.md)). Run
  [`checks/tool_args_dialect_probe.py`](../checks/tool_args_dialect_probe.py).
- HTTP 400 about the template once a user turn follows the tool result: [trap 84](../traps/template/84-tool-roundtrip-then-user-turn-is-unrenderable.md).
- GLM tool results that come out empty:
  [U11](../upstream/U11-glm-tool-content-array-renders-empty.md).

## 3. Look at the prompt the model really gets

Render your messages with the model's own template, or use the server's `/tokenize` if
it has one. Check that the tool list, the arguments and the results are all there. Two
engines can render the same tools differently ([trap 148](../traps/template/148-tool-json-ascii-escaping-changes-prompt.md)), and some templates work only in
Python ([trap 24](../traps/template/24-official-template-breaks-cpp-jinja.md)).

## 4. Then look at thinking

Turning thinking off makes tool steps faster, and the reasoning in between gets worse
([trap 165](../traps/reasoning/165-thinking-off-for-agent-speed-costs-reasoning.md)). Dropped reasoning in the history changes how the model behaves later ([trap 4](../traps/template/04-history-reasoning-stripping.md)).

## 5. Check the scoring last

A harness built for one answer per question counts a correct tool call as wrong
([trap 42](../traps/evaluation/42-single-turn-harness-scores-tool-calls-as-wrong.md)).

## Done when

A three-step task (call, result, second call, result, answer) finishes five times out
of five with thinking set the way you will run it.
