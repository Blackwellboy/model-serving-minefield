# Changelog

Newest first. Every pull request that changes behaviour, a check, a trap, the Doctor, the
CLI/MCP surface or the docs adds an entry at the top of this file, under a
`## YYYY-MM-DD - short title` heading. CI (`.github/workflows/changelog.yml`) fails a
pull request that changes those paths without touching this file; label it
`no-changelog` for a change nobody would look for here (typo, CI-only).

## 2027-01-01 - release 0.2.3

- Package version **0.2.3** (PyPI `model-serving-minefield`). Since 0.2.2: traps 167 to 189, the scan, results and redaction fixes below, and the review fixes dated 2026-12-08, which land on `main` with this release.
- The Hermes downstream check tests against the current `hermes-minefield` main commit; the commit it pinned before no longer exists.
- The README gives the Doctor ceiling as 48 small completions, matching `doctor/README.md`.

## 2027-01-01 - traps 173 to 189, six playbooks, a shorter front page, and a scan that says what it could not read

- Added [173](traps/evaluation/173-offline-replay-chose-different-experts.md): an offline replay of one MoE layer promises a big accuracy gain and the full model shows none.
- Added [174](traps/runtime/174-unchecked-cuda-launch-leaves-old-numbers.md): A custom CUDA kernel returns plausible wrong numbers for some shapes or bit widths, with no error.
- Added [175](traps/runtime/175-server-sleeps-between-streamed-tokens.md): client tokens per second stay well below the engine's own benchmark and each step is 6 to 16 ms too long.
- Added [176](traps/memory/176-page-cache-of-last-engine-starves-the-next.md): the next engine runs out of memory on a unified-memory box although memory looks free.
- Added [177](traps/evaluation/177-kernel-saving-does-not-reach-the-step.md): A kernel microbenchmark shows a clear win and the full model step does not get faster.
- Added [178](traps/runtime/178-approximation-reads-other-rows-in-the-batch.md): the same temperature-0 prompt changes its answer when other requests share the batch, far more than rounding explains.
- Added [179](traps/runtime/179-lookup-table-read-through-page-cache.md): decode speed drops to a half or a third after a restart or other disk activity, then recovers by itself.
- Added [180](traps/evaluation/180-short-single-prompt-gate-misses-batched-drift.md): A new kernel matches the old one perfectly in the gate and then changes answers on long or batched prompts.
- Added [181](traps/evaluation/181-rules-at-the-start-of-a-long-chat-fade.md): an assistant starts breaking its own instructions once the chat is very long.
- Added [182](traps/memory/182-slot-count-is-not-capacity.md): the server starts with many slots but long chats run it out of memory long before the slots are full.
- Added [183](traps/versioning/183-config-hash-ignores-mounted-files.md): same config hash, different speed or behaviour, or HTTP 401 while `/health` is fine.
- Added [184](traps/reasoning/184-client-replays-all-reasoning-by-model-name.md): agent prompts are much longer than the visible chat, and a large share is old reasoning.
- Added [185](traps/evaluation/185-reasoning-tokens-zero-while-reasoning-present.md): usage reports zero reasoning tokens although the reply contains reasoning text.
- Added [186](traps/runtime/186-drafter-word-list-excludes-other-languages.md): speculative decoding speeds up English and code but barely helps other languages.
- Added [187](traps/evaluation/187-readiness-check-finds-the-answer-in-the-reasoning.md): A readiness or smoke test passes although the model never gave the answer.
- Added [188](traps/evaluation/188-output-length-label-not-reached.md): A throughput table says 1,024 output tokens but the replies are about 50 tokens long.
- Added [189](traps/runtime/189-stall-timer-kills-slow-prefill.md): an agent keeps asking for continuations and reports early stream ends while the server is healthy.
- All 17 are **measured here, raw not published**. Registry 172 to 189.
- Dated additions to traps 04, 07, 16, 19, 29, 36, 37, 54, 112 and 135.
- Six new playbooks: [the server will not start](playbooks/server-will-not-start.md), [the server hangs or the reply is empty](playbooks/server-hangs-or-replies-empty.md), [streaming shows nothing](playbooks/streaming-shows-nothing.md), [tool calls fail](playbooks/tool-calls-fail.md), [the quantized model is slow or wrong](playbooks/quantized-model-is-slow-or-wrong.md) and [make an engine faster safely](playbooks/make-an-engine-faster-safely.md).
- Upstream reports U39 to U43 (FlashInfer, vLLM, GPTQModel, Docker Desktop, SGLang). Nobody here has reproduced them.
- `minefield scan` now reports unreadable folders, folders below its depth limit, JSON files it did not recognise as results, and results files it read only in part. Before, these looked the same as a clean result.
- Two new results checks: reasoning text beside a count of 0 (trap 185), and an output-length label that was not reached (trap 188). 133 of the 189 traps have at least one automatic check. Doctor coverage is unchanged at 70.
- Detection fixes: a memory fraction of exactly 0.9 (trap 13), cache-type flags in either order (trap 45), short default system prompts (trap 83), fewer false hits for trap 30, and `cached_tokens` in its nested place.
- Redaction fixes: values after `--api-key`, `--token`, `--hf-token` and `--password`, credentials after an authorization scheme word, and user and host names in JSON are masked. Token counts such as `max_tokens` stay readable.
- Named pipes are refused instead of hanging the results check, and a log tail cut inside a character no longer fails.
- The README starts with a table of routes, the symptom table is in number order, and the older "Recently added" notes are at the end of this file.

## 2026-12-25 - traps 169 to 172 and four additions, all reported by @scottleimroth

- Added [169](traps/memory/169-flashinfer-autotune-warmup-host-memory.md): vLLM's FlashInfer autotuning at warm-up took about 32 GiB of host memory on a unified-memory box after the weights had loaded (#219).
- Added [170](traps/runtime/170-sglang-hybrid-temp0-not-repeatable.md): five identical temperature-0 requests to SGLang v0.5.20 on a hybrid Mamba model gave five completions; cause not known (#222).
- Added [171](traps/runtime/171-single-file-bind-into-read-only-bind.md): mounting a single file into a read-only model folder needs that file to exist there already (#225).
- Added [172](traps/evaluation/172-omitted-seed-keyed-to-prompt.md): TensorFold ties an omitted seed to the prompt, so repeated samples are the same sample (#227). The seed rule was read in source here.
- Trap 47 gains a second route to zero prefix reuse (#221), trap 91 gains repeat-run spread on a scored suite (#229), trap 164 gains the `finish_reason: "stop"` shape (#228), and [Agentic research integrity](playbooks/agentic-research-integrity.md) gains a hash verifier that deleted good files (#220).
- All eight are **contributor-measured, conditions as reported**, and none of the runs was reproduced here. Registry 168 to 172. Doctor coverage unchanged at 70; no new entry has a Doctor check.

## 2026-12-25 - open trap queue: issues 246 to 251 preregistered

- `registry/OPEN_TRAP_ISSUES.md` gains queue entries Q246 to Q251 for the six open `[trap]` issues that were missing, each with an issue link and **CONFIRM**, **REFUTE** and **Boundary** criteria drawn from the issue's own text and a source check.
- The published-count check follows the website's current wording ("serving faults documented").
- No trap number is allocated, nothing is promoted or closed, and no registry or Doctor count changes.

## 2026-12-25 - offline results check accepts UTF-8 files that start with a byte-order mark

- `minefield` read JSON and JSONL results files as plain UTF-8 and rejected valid files that start with a byte-order mark. They now give the same report as files without one. Contributed by Jeff Walsh (@jeffwalsh728-tech) in #238, with a test for both formats. Registry count and Doctor coverage are unchanged.

## 2026-12-08 - review fixes: sandboxed template renders, no unearned CLEAN, registry compiler

Fixes from a read-only code review, each checked against the code first and each with a regression test (`tests/test_neon_review_2026_12_08.py`, `doctor/tests/test_neon_review_regressions.py`).

- **Security.** The Doctor rendered an endpoint's `/props` `chat_template` with an unsandboxed jinja2 environment when no server render route answered, so a hostile endpoint could run Python on the client. It, `checks/tool_args_dialect_probe.py` and `checks/reproduce_qwen38_reasoning_config_traps.py` now render only in `ImmutableSandboxedEnvironment`; the reproducer never renders a fixture whose SHA-256 does not match its pin. `evidence-preflight` confines artifact refs to `--artifact-root` (no absolute path, `..` or symlink). An explicit empty allowlist now allows nothing instead of everything.
- **Crash.** `diagnose --mode doctor` crashed after the live run on the Doctor's advisory ids (`mm-surface`); they are reported under `live_advisory_findings`.
- **False clean verdicts removed.** Doctor traps 03, 07, 19, 26, 58, 68, 72 and 86 no longer report CHECKED AND CLEAN on a failed probe, a timeout, an auth error, a rate limit or a 5xx; trap 86 no longer flags compliant templates whose close token is short. `endpoint_readiness_hierarchy_probe` no longer returns CLEAN for health-only liveness. `vllm_environ_registration_probe`, `dequant_fidelity` and `concurrency_execution_proof_preflight` no longer pass on an empty list, a NaN or a throughput collapse; `vllm_enginecore_orphan_probe` follows the check exit-code contract, and the contract test now requires 2 from every negative control. `evidence-preflight` rejects a negative or boolean `observed_count`. MCP `interpret_doctor_report` reads the Doctor's `traps` list, so `executed_trap_ids` is no longer always empty.
- **Scanner rules.** Rule 13 catches `--gpu-memory-utilization 0.9` and `1.0`; rule 122 is no longer suppressed by `FULL_AND_PIECEWISE`.
- **Registry and bundles.** `doctor_coverage.source` names `doctor/minefield_doctor.py`; wrapped Status lines compile whole (trap 06); identifiers keep their underscores (`mlx_lm` is back in trap 12's stacks). `can_prove_clean` is true for 37 Doctor traps, the ones that can reach a clean verdict, not all 70. The lite and skill bundles list the Core 12 only. `dist/SHA256SUMS` uses root-relative paths and verifies with `sha256sum -c`. `agent-bundle --verify` reports stale, new and missing files by name.
- **Other.** `blind-review` strips anchoring fields at any depth and refuses to emit a packet that still leaks. The open-issue queue gate matches whole issue URLs. The web page's modality filter and search work as labelled. `diagnose` prints its run warnings. README: the Doctor ceiling is 48 completions and it says nothing about the other 98 entries.
- Registry count and Doctor coverage are unchanged at 168 and 70.

## 2026-11-22 - secret scan on new commits, ignore rules for weights and secrets

- CI gains a `secret-scan` job: gitleaks (checksum-pinned binary, values redacted) scans only the commits in each push or pull request. `.gitleaks.toml` allowlists known fake-credential fixtures.
- `.gitignore` gains rules for model weights, caches and secret/auth/session files. Tracked files are unaffected. Registry count and Doctor coverage are unchanged.

## 2026-11-08 - traps 167 and 168: a validated-pack gate with a family exemption, and `down --all` that stops one group

- Added [167](traps/runtime/167-validated-pack-gate-carries-a-family-exemption.md): REXL3 v0.1.0 boots any DeepSeek-V4.1 pack without `--allow-unvalidated-pack`, because the gate exempts configs that mention `deepseek_v41` (or `qwen3_5_moe`), and the boot facts then report the operator's flag as the reason. **Reproduced here** with a source check and a CPU-only test against the public v0.1.0 source; confirmed by the maintainers in REXL3/REXL3#86, fix due in the next engine release.
- Added [168](traps/runtime/168-bulk-down-all-acts-on-the-first-group-only.md): `rexl3-cluster down --all` (and `up`, `supervise`, `logs`, `exec`, `env`) acts on the first group of a multi-group file and exits 0; a top-level per-rank `min_free_gib` list shorter than a group passes the missing ranks at 0 GiB. **Reproduced here** with a `--dry-run` against the shipped two-group example; reported with a patch as REXL3/REXL3#92.
- [Agentic research integrity](playbooks/agentic-research-integrity.md) gains a section on a model-run code audit: 10 of 110 high and medium findings survived a source check, the severity label did not predict which, and a second-pass checker's own number was wrong once. **Measured here, raw not published.**
- Registry 166 to 168. Doctor coverage unchanged at 70; neither new entry has a Doctor check.
- `registry/OPEN_TRAP_ISSUES.md` gains queue entry Q232 for open trap issue #232 (`thinking_token_budget` enforced, rejected or ignored by server), with **CONFIRM**, **REFUTE** and **Boundary** criteria from the issue's own text. The `integrity` check's open-trap-issue step had gone red on it. No number is allocated.

## 2026-11-02 - scan notes say when a detector count was capped

- `minefield scan` stops counting after 8 matches per rule and 256 findings per file. That was recorded only in the JSON `truncations` list, so the text view showed a capped rule as `x8` with nothing to say it had been cut. Each detector truncation now also adds a note: for the per-rule cap, that the count shown is a lower bound; for the per-file cap, that later matches in that file were not reported. The scan-truncation regression test asserts the note. Registry count and Doctor coverage are unchanged.

## 2026-11-02 - open trap queue: issues 219 to 227 preregistered

- `registry/OPEN_TRAP_ISSUES.md` gains queue entries Q219, Q221, Q222, Q223, Q224, Q225 and Q227 for the seven open `[trap]` issues that were missing, each with an issue link and **CONFIRM**, **REFUTE** and **Boundary** criteria drawn from the issue's own text. This clears the open-trap-issue queue step of the `integrity` check, which had been red on `main` since 2026-10-17.
- No trap number is allocated, nothing is promoted or closed, and no registry or Doctor count changes.

## 2026-11-02 - docs: release state brought up to date

- [Hermes setup](docs/HERMES_SETUP.md) no longer says the `menu` command and `list_menu` MCP tool are unreleased and need a clone of `main`; both shipped in 0.2.2.
- The 0.2.1-era "PyPI-ready, not yet published" line now points at the publish, and the publishes and the `msmf` alias have their own dated entry below (2026-10-08).

## 2026-10-15 - release 0.2.2

- Package version **0.2.2** (PyPI `model-serving-minefield`). Since 0.2.1: traps 160-166 (registry 159 -> 166), the numbered `minefield menu` and `--json` catalogue, MCP `list_menu`, Doctor DeepSeek-V4.1 render fixes, offline readiness and Doctor execution contracts, the leak-scan hygiene pass, and the one-changelog rule.
- Hermes Agent users get it through the `hermes-minefield` plugin (`hermes minefield update --yes`, or Hermes rebuilding its plugin environment), whose `>=0.2.1,<0.3` range already admits it.

## 2026-10-15 - traps 165 and 166: thinking off for agent speed, and the cache cost of switching

- Added [165](traps/reasoning/165-thinking-off-for-agent-speed-costs-reasoning.md): on a DeepSeek-V4.1-Flash EXL3 vLLM lane inside a real agent harness, thinking off keeps tool follow-ups (14/15), planning (12/12) and final answers (9/9) but fails 16 of 24 in-agent reasoning tasks, so quick checks pass; thinking on every step made an 11-step real stretch take 258 s against 70 s off and 53 s for "think after the user speaks, off on tool continuations". **Measured here, raw not published**; the entry carries a check to run on your own prompt.
- Added [166](traps/reasoning/166-per-call-thinking-switch-splits-prefix-cache.md): every thinking setting and effort level is its own prefix-cache entry on that lane. The first call at a new setting had `cached_tokens` 0 in 10 of 10 cases, including `low` to `high` at identical `prompt_tokens`; all 6 returns to an earlier setting hit. **Reproduced here** with a runnable check. A separate, unexplained 4,096-token partial hit is recorded in the entry, not claimed.
- README symptom rows, models row for DeepSeek V4.1, and symptom benchmark queries (tune and holdout) for both. Registry count moves **164 -> 166**; Doctor coverage stays **70** (no Doctor check for either yet).
- Sanitizer waivers re-keyed with `integrity/rekey_adjudications.py` against `origin/main`; 48 waivers added, all for new offsets in regenerated mirrors (`dist/`, `web/registry-data.js`). Both scanners report the same per-pattern counts as `main`; the new entries add no hits.

## 2026-10-15 - leak-scan hygiene: stale waivers, a private reference in trap 29, a test IP

- Trap 29's 2026-09-18 extension named two private repositories (an evidence path and a lab commit) and private client route aliases in public text. Replaced with *(private evidence archived)* and neutral wording; the measured table, status and lesson are unchanged.
- `tests/test_offline_detectors.py` used a private-range LAN address as a fixture; rebuilt as `203.0.113.20` (documentation range). No detector depends on the range.
- `integrity/_proofs/sanitizer_adjudicated.txt`: waivers are keyed by path and line number, so every insertion or regeneration moved them onto other lines. Of 2,301 waivers, 1,573 pointed at the wrong line and 86 at text or files that no longer exist. New `integrity/rekey_adjudications.py` re-keys each waiver to the line that still carries the exact text it was reviewed for (or drops it), never adding one; run it with the last reviewed commit as its base. Then the Hermes Agent / hermes-minefield integration lines added this week were reviewed line by line and waived with the standard reason.
- `minefield.menu` field `hermes` renamed `slash` (the matching chat command, any harness); schema `minefield.menu.v1` is days old and has no consumer of that field yet.
- Remaining scanner hits are pre-existing and listed in the PR: a public vendor image name in generated mirrors, and style-only dash characters.

## 2026-10-15 - trap 164: a thinking-token budget that cuts the reasoning hides the answer

- Added [164](traps/reasoning/164-thinking-budget-cut-hides-the-answer.md): on a DeepSeek-V4.1-Flash EXL3 vLLM lane (`deepseek_v41` parsers, DSpark k=3, TP=2 on two DGX Spark), a `thinking_token_budget` that the reasoning reaches stops the reasoning mid-sentence and then spends the rest of `max_tokens` on output that appears in neither `content` nor the reasoning field, streamed or not: 0/6 answers at budgets 32 and 64 against 3/3 uncapped, `finish_reason: length`, about 2.5x slower decode. **Reproduced here**; mechanism not established. Runnable two-request check in the entry.
- Neighbours separated in the entry: 153 (budget never fires), 12 (reasoning itself fills `max_tokens`), 162 (answer filed as reasoning, `stop`).
- Models index row for DeepSeek V4.1 gains 164; symptom benchmark gains its tune and holdout queries. Registry count moves **163 -> 164**; Doctor coverage stays **70** (no Doctor check for 164 yet).

## 2026-10-15 - a menu for people, harnesses, MCP and Hermes

- `minefield` on its own (or `minefield menu`) shows a numbered menu of everything the tool does. Each item says what it touches before it runs (nothing, files you name, or a set number of requests to your endpoint), asks for its inputs, and asks for a yes before a full Doctor. `minefield menu --json` (schema `minefield.menu.v1`) gives harnesses the same catalogue: id, inputs, `argv`, what it touches, and whether it confirms.
- New read-only MCP tool `list_menu` returns that catalogue (13 tools, was 12).
- [Hermes setup](docs/HERMES_SETUP.md) rewritten around the `hermes-minefield` plugin's `/minefield` menu, then MCP, then the skill; README points Hermes users there.
- This file now has one `# Changelog` header (it had three, from entries pasted above it) and a rule, enforced in CI.

## 2026-10-15 - Doctor reads DeepSeek-V4.1 renders correctly

- Found running the Doctor against a live DeepSeek-v4.1-Flash-EXL3 vLLM lane: three verdicts contradicted that lane's own `/tokenize` render.
- [02](traps/template/02-orphaned-think-close-tag.md): the encoder's `<｜Assistant｜></think>` turn prefix (DeepSeek V4.x chat mode and dropped history thinking) no longer counts as an orphaned close tag. A ChatML `assistant\n</think>` still does.
- [04](traps/template/04-history-reasoning-stripping.md): before reporting "no preservation path", history is rendered again with one tool defined. DeepSeek V4.x keeps prior reasoning whenever tools are present, so the lane now reports `HISTORY_STRIPPED_UNLESS_TOOLS` (chat-only multi-turn runs the stripped arm; agent loops resend every reasoning block) instead of a verdict that is backwards for agents.
- [58](traps/reasoning/58-reasoning-effort-injects-hidden-preamble.md) / [07](traps/reasoning/07-reasoning-effort-silently-ignored.md): the effort probe also compares render-only prompts (no extra chat requests). A numeric `Reasoning Effort: N` budget is one token whatever N is, so prompt-token counts reported INCONCLUSIVE on a lane whose budget moved 50 -> 25 -> 100. When the template writes a DeepSeek-style budget, named levels are compared with the encoder reference (default/high 75, low 50, max 100) and a shifted ladder is a trap-07 PROBLEM (`EFFORT_LADDER_DIVERGES_FROM_REFERENCE`).
- New mock lane `doctor/tests/mock_dsv41_lane.py` follows the checkpoint's Python encoder, with a `served` ladder (as measured) and a `reference` ladder. Seven tests; each fix mutation-checked (reverting it fails a test). Probe count, request ceiling and coverage counts unchanged.

## 2026-10-13 - offline readiness and exact Doctor execution contracts

- Corrected three stale probe-to-trap declarations from the #210 review and the reasoning-toggle request estimate (four including alternate control). Full conservative catalogue cost is 48 generation requests, not the earlier documented 42; this includes legacy completions.
- Added explicit probe allowlists and pre-network validation, preserved planned invocation order, and recorded per-probe execution status, actual request counts and unstarted work in API JSON.
- Threaded pinned HF revisions and existing operator-supplied token/marker inputs through CLI, unified API and MCP without enabling new checks by default.
- Stopped treating transport/auth/rate-limit/server failures or malformed tool-choice responses as successful validation.
- Added static catalogue/finding consistency, loopback fixture budgets, interruption/error and option propagation regressions. No model endpoints contacted for development; canonical 163 / Doctor-covered 70 / automatic 131 remain unchanged.

## 2026-10-13 - MiniCPM Doctor 70 and live qualification protocol

- Two scoped Doctor entries: [162](traps/reasoning/162-thinking-on-short-answer-never-closes-think-block.md), matched MiniCPM-V 4.7 thinking on/off short-answer field placement, and [163](traps/versioning/163-quantized-sibling-repo-ships-stale-processor-metadata.md), pinned public Hugging Face processor `auto_map` module inventory without remote-code execution. Missing preconditions stay UNKNOWN; one negative cannot clear an intermittent failure.
- Matched faulty/non-faulty and missing-metadata fixtures. Doctor 68→70/163 and any automatic 129→131/163 expected from regenerated coverage. Full-run bounded request ceiling rises by two.
- Added the [staged live inference qualification protocol](docs/LIVE_MODEL_QUALIFICATION.md) for user-authorised RTX 5090 and DGX Spark testing, including lane identity, resource limits, evidence hygiene and independent concurrence/soak gates.

## 2026-10-13 - MiniCPM-V 4.7 bring-up: traps 162-163

- Added [162](traps/reasoning/162-thinking-on-short-answer-never-closes-think-block.md): with thinking on, short multiple-choice answers end the turn without closing the template-opened think block, so `--reasoning-parser qwen3` files the whole answer as reasoning and `content` is null with `finish_reason: stop`. Reproduced here with a five-request procedure; 24/40 short items affected at both temperature 0 and card sampling on a private benchmark slice, 0/40 with thinking off.
- Added [163](traps/versioning/163-quantized-sibling-repo-ships-stale-processor-metadata.md): the official AWQ repository still ships `auto_map` and a processor class pointing at remote-code files it does not contain, after the base repository moved to native transformers configs. Reproduced here with a standard-library check against both public repositories at pinned revisions.
- New model row for MiniCPM-V 4.7 in the [per-model index](models/README.md). Considered and not added as entries: the hybrid model's startup refusal when `max_num_seqs` exceeds its state blocks (the engine's own error names the fix), and an internal throughput probe that measured request overhead.
- Registry count moves **161 -> 163**. Doctor coverage stays **43**; neither new entry adds a Doctor check.

## 2026-10-13 - Doctor 68 runtime visibility and benchmark controls

- Added eight scoped live Doctor entries: [49](traps/evaluation/49-prompt-not-tokenized-to-target.md) (declared exact benchmark text token count), [60](traps/runtime/60-cold-prefill-and-cache-hit-disagree.md) (cache-correlated output divergence), [91](traps/runtime/91-concurrency-nondeterminism-has-a-prompt-length-floor.md) (serial greedy repeatability screen, not concurrency qualification), [96](traps/memory/96-list-devices-reports-host-memory-as-device-free-memory.md) (per-device contradictory memory listing), [106](traps/memory/106-kv-occupancy-ceiling-is-not-a-leak.md) (KV/preemption snapshot), [117](traps/runtime/117-fuse-gemm-comms-accepted-then-disabled.md) (requested vs resolved compilation flags), [130](traps/runtime/130-cudagraph-clamp-runs-top-shape-eager.md) (effective graph capture list), and [135](traps/evaluation/135-concurrent-http-clients-are-not-concurrent-model-execution.md) (request-admission counter versus true concurrent execution).
- Optional `--benchmark-target-tokens` and `--benchmark-prompt-text` explicitly supply a concrete prompt. Synthetic prompts do not substitute for a user's benchmark. Scoped configured/metrics screens never emit a false CLEAN.
- Added paired negative and missing-evidence fixture scenarios. Eight new checks, at most four additional chat-completion requests. Full-run ceiling documented as 40; lite routing retains a strict budget.
- Derived coverage target: Doctor 60 -> 68 and automatic checks 123 -> 129 of the same 161 canonical entries, subject to generated coverage and protected CI gates.

## 2026-10-13 - Doctor 60: controlled and evidence-gated live diagnostics

- Eleven numbered live Doctor entries added: [24](traps/template/24-official-template-breaks-cpp-jinja.md), [32](traps/runtime/32-mlx-server-max-tokens-is-a-default-not-a-cap.md), [56](traps/template/56-checkpoint-ships-no-chat-template.md), [59](traps/reasoning/59-reasoning-roundtrip-confabulation.md), [93](traps/template/93-clock-in-system-prompt-is-inert-and-the-mitigation-is-inverted.md), [126](traps/reasoning/126-ling-thinking-false-spills-reasoning-into-content.md), [138](traps/evaluation/138-ngram-prompt-lookup-duplicates-structured-output-tokens.md), [148](traps/template/148-tool-json-ascii-escaping-changes-prompt.md), [153](traps/reasoning/153-thinking-budget-hardcodes-wrong-marker-ids.md), [155](traps/runtime/155-prefix-slot-policy-thrashes-long-conversations.md), and [157](traps/runtime/157-ngram-speculation-disables-async-scheduling.md).
- Render helper now accepts tool definitions to inspect the actual schema serialization. All new checks distinguish observed narrow failures from unverified root causes and never infer a CLEAN from absent optional evidence.
- Two new optional CLI inputs enable evidence-bound checks for server token defaults and thinking-budget marker IDs. Conditional full-run request ceiling documented as 35; selected lite probes retain their existing budget cap.
- Added synthetic bad/negative/no-evidence regression fixtures for the newly registered probes. Coverage targets: live Doctor 49→60; overall automatic 121→123, pending derived generation and integrity gate.

## 2026-10-13 - faster CI fixtures and six bounded Doctor probes

- Accelerated the local fixture-server stop polling interval from 0.5s to 0.01s. The full verdict suite and mutation suite still gate merging.
- Added live Doctor checks for [112](traps/runtime/112-process-liveness-is-not-model-readiness.md) (authenticated model identity plus actual generation), [64](traps/reasoning/64-answer-lands-in-reasoning-on-toggle-conflict.md) (matched text-toggle answer-field routing), [65](traps/reasoning/65-parser-only-rescue-kwarg.md) (force_nonempty_content under a confirmed empty-at-cap precondition), [149](traps/evaluation/149-thinking-on-json-schema-can-runaway.md) (thinking-on/off strict JSON), [156](traps/evaluation/156-exllamav3-requeue-undercounts-output-tokens.md) (reported completion usage versus retokenized output), and [158](traps/reasoning/158-empty-thought-markers-count-as-reasoning.md) (post-tool empty-text two-reasoning-token signature).
- New conditional inference probes use at most nine additional chat-completion requests in a full run; lite prioritization remains bounded. No new claims about untested causes; ambiguous/unavailable evidence remains inconclusive.
- Doctor 43 -> 49 / 161; automatic diagnostic coverage expected 120 -> 121 / 161 once regenerated, with one previously unautomated trap now having a bounded live test.

## 2026-10-13 - double batch: Doctor 43 and four exact fingerprints

- Added six bounded Doctor checks: Trap [30](traps/template/30-default-system-message-silently-replaced.md) (default system replacement three-arm render), [38](traps/template/38-template-owns-the-opening-think-tag.md) (template-owned think prefill, inconclusive on offline-rollout effects), [43](traps/template/43-tool-args-string-not-mapping.md) (tool-arguments mapping-versus-string replay), [69](traps/template/69-minor-template-defects.md) (empty system header and tool-first tag mismatch; negative remains inconclusive because the entry has additional subcases), [85](traps/reasoning/85-enable-thinking-typechecked-though-never-read.md) (llama.cpp type rejection for an unused kwarg), and [110](traps/evaluation/110-unscreened-bench-on-a-shared-endpoint.md) (read-only request contention snapshot; never CLEAN).
- Added matched positive, negative and unavailable-path controls and two tightly scoped CLEAN contracts. Added **zero** chat-generation requests to the existing budget.
- Added high-specificity routing fingerprints for Traps 103 (AutoProcessor/torchvision), 115 (exit 137 with no oom_kill event), 142 (Docker bind-source mismatch), and 158 (empty thought pair counted as two reasoning tokens). Fingerprints are leads, not confirmed causes.
- Live Doctor **37 -> 43 / 161**. Automatic diagnostic coverage should be regenerated and derived, not hand-inferred.

## 2026-10-13 - Doctor 37 render-path coverage expansion

- Added three zero-generation live Doctor probes: [66](traps/template/66-in-text-thinking-toggle-mutates-user-text.md) for thinking-marker path deletion, [67](traps/template/67-history-rendered-as-object-repr.md) for Python text-part object repr in multi-turn history, and [113](traps/template/113-inline-system-role-is-not-a-stable-contract.md) for distinct inline-system role preservation, dropping or welding into a user role.
- Added positive and matched-clean fixture controls for all three, plus unavailable-render controls. CLEAN claims remain specific to the exact inspected render and template dialect. No generation-request ceiling increase.
- Added routing fingerprints for first-forward `embed_token failed` (Trap 116) and paired `max_num_partial_prefills` / preemption evidence (Trap 128). These remain unconfirmed leads.
- Doctor **34 -> 37 / 161**. Automatic diagnostic coverage remains **119 / 161** because all three trap IDs already had offline automation.

## 2026-10-12 - Doctor 34 small diagnostic batch

- Added routing fingerprints for Trap 101 transformers input_embeds/create_causal_mask errors and Trap 147 NVIDIA container hook read-only scratch errors. These remain candidates, not confirmations.
- Added zero-generation render-only Doctor check for [83](traps/template/83-template-carries-a-baked-default-system-prompt.md), comparing no-system versus explicit-empty-system prompts. A directly visible added system-marked payload is a PROBLEM; all ambiguous or merely different renders remain INCONCLUSIVE, never CLEAN.
- Doctor **33 -> 34 / 161**. Automatic coverage remains **119 / 161**.

## 2026-10-11 - half batch: two fingerprints + Doctor 33

- Added structured routing fingerprints for combined `hipErrorInvalidValue` / `gfx1151` -> Trap 99 and pinned `NCCL_IB_GID_INDEX=N` -> Trap 114. Fingerprint hits remain diagnostic leads, never proof of cause.
- Added zero-generation, llama.cpp `/apply-template` Doctor check for [84](traps/template/84-tool-roundtrip-then-user-turn-is-unrenderable.md), with paired baseline, rejected four-message sequence and rescued five-message control. CLEAN requires both tool and subsequent user markers in the successful render; unavailable or ambiguous controls do not clear the trap.
- Doctor **32 -> 33/161**, automatic coverage remains **119/161**; request-generation ceiling unchanged.

## 2026-10-08 - on PyPI: model-serving-minefield 0.2.1 and the `msmf` alias

- **model-serving-minefield 0.2.1 published to PyPI** through the tag-triggered release workflow with trusted publishing (no stored token).
- **New `msmf` alias package, 0.1.0, published to PyPI** (#187): a thin package in `packages/msmf/` that depends on `model-serving-minefield` and exposes the same CLIs, so `pipx install msmf` is a shorter install. It has its own tag-triggered `release-msmf` workflow (tag `msmf-v0.1.0`), also on trusted publishing.
- README install instructions switched to `pipx install msmf` (#188).

## 2026-10-08 - half batch: two fingerprints + Doctor 32

- Added high-specificity routing fingerprints for `hipErrorInvalidImage` -> Trap 100 and `cudagraph_capture_sizes` -> Trap 130. They are routing leads only and do not confirm mechanism by themselves.
- Added zero-generation live Doctor coverage for [82](traps/template/82-system-prompt-relocates-to-last-user-turn.md): render a marked multi-turn conversation and directly inspect whether the unique system marker stays ahead of the first user turn or migrates into the final-user region.
- Doctor moves **31 -> 32 of 161** with no increase to the chat-generation request ceiling. Automatic coverage remains **119/161** because Trap 82 already had offline/template automation.
- Corrected the Doctor README render-path dependency list so it now includes the render-dependent checks added in the previous batches as well as Trap 82.

## 2026-10-08 - half batch: two fingerprints + Doctor 31

- Added two high-specificity routing fingerprints: `MemoryMax=` -> Trap 125 and the paired `sliding_window` / `max_window_layers` Qwen config shape -> Trap 143. Both remain routing leads and never confirm a mechanism by themselves.
- Added render-only live Doctor coverage for [57](traps/reasoning/57-thinking-kwarg-truthiness-coercion.md): compare `enable_thinking=true`, JSON boolean `false`, and string `"false"`. CLEAN requires the typed true/false renders to differ and string `"false"` to match boolean false; if the typed control is not established the result stays inconclusive.
- Doctor moves **30 -> 31 of 161**. This probe adds **zero generation requests**. Automatic coverage remains **119/161** because Trap 57 already had offline/template automation.
- Closed stale PR #192 as superseded by merged #193/#194; its over-broad all-caps fingerprint approach is intentionally not revived.

## 2026-10-08 - structured diagnostic fingerprints

- Added a high-specificity fingerprint routing layer for exact diagnostic identifiers/error shapes. Fingerprint hits bypass the ordinary two-concept admission threshold, receive a strong ranking boost, are labelled separately from log-signature and prose matches, and **remain leads rather than confirmations**.
- First batch is benchmark-grounded and intentionally small: Trap 77's vLLM unknown-environment-variable diagnostic, Trap 118's `shm_broadcast.py:705` line, Trap 119's `max_total_tokens ... larger than the profiled value` diagnostic, and Trap 19's explicit auto-tool-choice/parser requirement.
- Real pasted-report benchmark moves from **2/6 top-1 and 3/6 top-5 to 6/6 top-1 and 6/6 top-5**. Written holdout remains **88.8% top-1 / 93.2% top-5**, reported-wording holdout remains **50.0% / 58.3%**, and off-domain false alarms remain **0%**.
- Deliberately not added: fingerprints for generic reporter prose such as "30% below steady state" or "403 seconds and no answer". Those stay with the ordinary matcher rather than overfitting the benchmark.

## 2026-10-08 - Doctor 30 and automatic coverage 119

- Added live Doctor coverage for [58](traps/reasoning/58-reasoning-effort-injects-hidden-preamble.md), [80](traps/runtime/80-reasoning-parser-batches-sse-deltas.md), and [88](traps/runtime/88-cache-prompt-false-does-isolate-here.md). Doctor moves **27 -> 30 of 161**.
- Added automatic checks for [121](traps/runtime/121-ssh-fanout-mangles-json-args.md), [124](traps/runtime/124-dgx-spark-gb10-stuck-low-power-state-under-load.md), [125](traps/memory/125-cgroup-memorymax-does-not-account-gb10-cuda-uma.md), [128](traps/runtime/128-admission-flag-never-read-decode-starvation.md), [132](traps/runtime/132-cold-prefill-spec-placeholder-corrupts-prompt-tail.md), [133](traps/runtime/133-dspark-loader-drops-shared-expert.md), [136](traps/evaluation/136-pipeline-reports-consumer-status-not-producer-failure.md), [137](traps/evaluation/137-kernel-selector-return-is-not-process-exit-status.md), [149](traps/evaluation/149-thinking-on-json-schema-can-runaway.md), [155](traps/runtime/155-prefix-slot-policy-thrashes-long-conversations.md), [156](traps/evaluation/156-exllamav3-requeue-undercounts-output-tokens.md), and [159](traps/memory/159-vision-alias-omitted-from-admission-accounting.md).
- Expected generated coverage after this batch: **119/161** with any automatic check, **78** static/offline checks, **31** log signatures, and **30/161** live Doctor.
- New Doctor semantics remain bounded: accepted-but-inert-looking reasoning_effort stays inconclusive, stream batching requires a completion-token denominator, and cache_prompt isolation is scoped to llama.cpp with an observed cached-token counter.

## 2026-10-08 - Doctor 27 and automatic coverage 104

- Added three zero-generation-request Doctor checks: [63](traps/reasoning/63-reasoning-round-trip-one-correct-shape.md) (four-arm reasoning field x preservation-gate render matrix), [86](traps/template/86-final-assistant-turn-bypasses-the-template-branch.md) (llama.cpp final-vs-mid assistant render delimiters), and [87](traps/runtime/87-llamacpp-props-reports-per-slot-context.md) (GET-only `/props` versus `/slots` context semantics). Live Doctor coverage moves **24 -> 27 of 161** without increasing the generation-request ceiling.
- Added automatic checks for eight more traps: Docker implicit image pulls (145), context-limit retry/compression loops (146), tool-JSON ASCII escaping (148), layered patch files surviving pip upgrades (151), cold JIT/weight-load memory overlap (152), hard-coded Qwen3 thinking marker IDs (153), TensorFold 0.6.1 NVFP4 precision-default drift (154), and empty two-token thought markers after tool turns (158).
- Automatic coverage moves **93 -> 104 of 161**. Static/offline coverage moves **63 -> 68**; log-signature coverage moves **26 -> 29**; Doctor moves **24 -> 27**.
- Every new Doctor check has a paired bad/control fixture. Every new static/log/result detector has a positive and matched-safe control.

## 2026-10-08 - unified diagnose + first coverage expansion

- Added **`minefield diagnose` as a unified front door**: one invocation can combine a plain-language symptom, explicit files/folders, and an optional OpenAI-compatible endpoint while keeping symptom similarity, offline findings, and live Doctor evidence separate.
- Lite live planning can now prioritise probes whose trap IDs already matched the symptom or supplied files, so a five-request budget is spent on relevant checks before generic probes.
- Added automatic detector coverage for six recent canonical traps: deterministic SGLang/FlashInfer risk (144), read-only `/run` NVIDIA hook collision (147), `docker save | ... docker load` sender staging (150), n-gram speculation disabling async scheduling (157), sustained distributed rank-stall signatures (160), and DFlash draft-budget-2 / FP4 contiguity startup failure (161).
- Automatic coverage moves **87 -> 93 of 161**. Static/offline coverage moves **59 -> 63** and log-signature coverage moves **23 -> 26**; live Doctor remains **24** in this phase.
- Added regression tests for evidence fusion, scriptable diagnose JSON, matched-trap probe priority, and positive/safe-control pairs for every new detector.

## 2026-10-08 - Scott follow-up batch: traps 160-161

- Promoted [160](traps/runtime/160-sustained-tp-rank-divergence-build-scoped.md) from issue #89: sustained TP=2 rank divergence under load, with the canonical claim bounded to the measured old-build/new-build outcome split and **not** assigning unresolved ownership to vLLM, NCCL or FlashInfer.
- Promoted [161](traps/runtime/161-dflash-k2-cuda-graph-fp4-startup-cliff.md) from issue #105: deterministic DFlash draft-budget-2 startup failure during draft-worker CUDA-graph FP4 capture, while explicitly leaving the depth-to-layout mechanism unproven.
- Registry count moves **159 -> 161**. Doctor coverage remains **24**, leaving **137** canonical entries without Doctor checks. Automatic coverage remains 87.
- Scott's remaining open trap queue after this batch is #113 and #172 only.

## 2026-10-07 - Scott promotion batch: traps 144-159

- Promoted **16 contributor-measured/source-bounded findings** from @scottleimroth: [144](traps/runtime/144-deterministic-flashinfer-workspace-hard-cap.md) (#87), [145](traps/runtime/145-docker-run-implicit-pull-inside-launch-timeout.md) (#132), [146](traps/routing/146-gateway-retry-hides-context-rejection.md) (#147), [147](traps/runtime/147-run-bind-mount-breaks-nvidia-container-hook.md) (#150), [148](traps/template/148-tool-json-ascii-escaping-changes-prompt.md) (#156), [149](traps/evaluation/149-thinking-on-json-schema-can-runaway.md) (#158), [150](traps/runtime/150-docker-save-stages-sender-temp-copy.md) (#160), [151](traps/versioning/151-pip-uninstall-leaves-patch-added-files.md) (#161), [152](traps/memory/152-cold-jit-compile-overlaps-weight-load.md) (#162), [153](traps/reasoning/153-thinking-budget-hardcodes-wrong-marker-ids.md) (#166), [154](traps/versioning/154-engine-upgrade-changes-nvfp4-default-arithmetic.md) (#168), [155](traps/runtime/155-prefix-slot-policy-thrashes-long-conversations.md) (#169), [156](traps/evaluation/156-exllamav3-requeue-undercounts-output-tokens.md) (#171), [157](traps/runtime/157-ngram-speculation-disables-async-scheduling.md) (#174), [158](traps/reasoning/158-empty-thought-markers-count-as-reasoning.md) (#175), and [159](traps/memory/159-vision-alias-omitted-from-admission-accounting.md) (#178).
- Folded #134 into Trap 125 (watchdog policy is part of the serving configuration), corrected #146 into Trap 14 (bare compliance does not certify an edited model in real agent context), and folded #154 into Trap 53 (live production config must prove performance-critical features actually took effect).
- Registry count moves **143 -> 159**. Doctor coverage remains **24**, leaving **135** canonical entries without Doctor checks. Existing automatic checks remain 87; this batch does not claim new automation coverage.
- Deliberately still open: #89 (needs fresh distributed-runtime replay with loaded NCCL binary identity), #105 (needs exact custom SGLang pin plus tensor-layout instrumentation), #113 (62% page-cache performance claim needs counterbalanced repeated arms), and #172 (two Whisper mechanisms need their missing controls/split adjudication).

## 2026-10-07 - Scott corroboration and research-integrity sweep

- Folded Scott's open corroborations into the canonical entries they actually strengthen instead of allocating duplicate trap IDs: 03, 05, 12, 14, 16, 19, 54, 70, 111, 119 and 135.
- Recorded the request-level thinking override that invalidated an engine A/B (#163), refusal-detector wording sensitivity (#173), long-context token-ceiling false failures and bounded-thinking controls (#151/#165), stock-drafter behavior after a refusal edit (#153), finish-reason masking hazards (#167), the loud missing-tool-parser variant (#149), cache-state probe contamination (#170), reasoning-parser symptom corroboration (#148), speculative-path provenance/counterexamples (#133), UMA page-cache/capacity diagnostics (#113/#157/#159), and completed-work concurrency arithmetic (#164).
- Added an agentic-research-integrity rule from #155: stress-test rates, LLM-judge labels and production base rates are different estimands; review judge positives and use an orthogonal cross-turn detector.
- Contributor credit for @scottleimroth is expanded in the Hall of Fame. Canonical trap count is unchanged at 143.

## 2026-09-27 - 0.2.1: `minefield scan` and 53 more traps with an automatic check

- **`minefield scan PATH...`** reads the files you name (launch scripts, compose files, a model folder, a chat template, server logs, eval results), routes each to the matching offline detector, and prints findings grouped by file with the trap, how sure the rule is, what to check and a link. Piped output is JSON. Also exposed to agents as the MCP `scan_files` tool, confined to `MINEFIELD_ALLOWED_ROOTS`.
- **Automatic coverage goes from 34 to 87 of 143 traps** (`minefield coverage`, new `any_automated_check`). Offline file checks: 10 -> 59 traps. Log signatures: 9 -> 23. Doctor: 20 -> 24.
- New **chat-template analyzer** renders the template in Jinja's `ImmutableSandboxedEnvironment` (as Hugging Face `apply_chat_template` does) against probe conversations and checks the rendered text for traps 04, 20, 24, 25, 30, 38, 43, 56, 57, 66, 67, 68, 69, 82, 83, 84, 93 and 113. On the repo's real Qwen3.8 fixture it finds the injected reasoning-effort system prompt, empty think shells in history, glued text parts, string tool arguments that fail to render, and a string `"false"` that turns thinking on.
- New **model-folder inspector** (traps 10, 21, 27, 55, 61, 71, 89, 109, 131, 143) and **eval-results checker** (traps 12, 16, 36, 37, 42, 64).
- 16 new launch/compose rules (13, 18, 32, 33, 45, 48, 97, 98, 114, 117, 118, 122, 127, 130, 138, 142), with optional same-file `requires`/`excludes` context so a rule stays quiet when the risky setting is already handled. 14 new log signatures (51, 72, 85, 98, 101, 112, 115, 116, 117, 119, 123, 131, 140, 142).
- **Doctor:** new trap-15 probe (one `echo`+`logprobs` request; CLEAN requires non-empty `token_logprobs`, not an HTTP 200). The multimodal checks that ran under advisory ids now report under their published entries 68, 72 and 73. Doctor coverage 20 -> 24; README, doctor README, playbooks and open-issue counts updated.
- Every new rule has a positive fixture and a matched safe control in `tests/test_offline_detectors.py`; coverage has a regression floor.
- **Template renders time out after 3 seconds.** The sandbox caps `range()` but not nested loops, so a crafted template could hang `scan`. After one timeout the remaining probes are skipped at once, and the notes say those checks did not run, not that the template is clean.
- **Recursive scan fixes from review.** Launch scripts, logs and results that sit inside a model folder are now checked (they were dropped). Model-folder metadata reads, HF cache-ref reads and a loose template's sibling `tokenizer_config.json` count toward the global 256 MB scan budget. A non-canonical template beside model metadata (for example `alternate_template.jinja`) is checked as a loose template. A named `.jinja` file is rendered itself, including when only that file is an allowed root. A named `config.json`, `tokenizer_config.json` or `hf_quant_config.json` that is the only allowed root is inspected on its own, and checks that need the rest of the folder say they were not run. Text files read by both the config and log detectors, and JSON that falls back to the config detector, are charged once per read. Overlapping scan roots no longer spend the file limit on files already found. Doctor: a trap-15 probe whose request fails before an HTTP status is `UNKNOWN` (`ECHO_LOGPROBS_PROBE_FAILED`), not a `PROBLEM`. With allowed roots set, the isolated template worker no longer reads a sibling `tokenizer_config.json` outside them. `minefield scan` exits 2 when none of the named paths could be read (a path that resolves but cannot be opened or listed does not count), and the report carries an additive `accepted_paths` count.
- The README's automatic-coverage sentence is now checked: `registry_integrity` recomputes `any_automated_check` from the tree's own package and fails `AUTOMATED-COUNT` on a stale number (mutation tests 62-66).
- **The symptom benchmark now includes real reports.** 25 cases in reporters' own words, one per closed trap report or corroboration issue with a single owning trap, split 13 tune / 12 holdout. On them the matcher does much worse than on the written set: holdout top-1 33.3%, top-5 58.3% before this change. Two tokenizer fixes found on tune (sentence punctuation stuck to words; compound identifiers like `--tool-call-parser` could not meet their prose words) take reported holdout top-1 to 50.0% (top-5 unchanged) and written holdout top-1 from 83.2% to 88.8% (top-5 unchanged at 92.3%). Off-domain false alarms stay 0%. CI floors updated, with a separate floor on the reported cases. See [benchmarks/README.md](benchmarks/README.md).
- **Paste an error line and get its trap.** `minefield <text>`, `--log`, the MCP search tool and `match_symptom()` now check pasted text against the log signatures `minefield scan` uses, including lines a terminal wrapped. A signature hit is ranked first, labelled `log line match` with the reason, and carries a new additive `log_signature` field; it remains a lead, never a confirmation. On the detector fixtures' 12 signature lines the right trap is first 12 times (was 8). On 6 log lines copied from real reports nothing changed, because 4 of them have no signature yet; see [benchmarks/README.md](benchmarks/README.md), which also records an experiment that was not shipped (indexing reporters' phrasings showed no measured gain).
- **Example GitHub Action** ([docs/GITHUB_ACTION_SCAN.md](docs/GITHUB_ACTION_SCAN.md)) for your own serving repository: runs `minefield scan` on the compose files, launch scripts, Dockerfiles, systemd units and chat templates a pull request changes, and keeps one PR comment updated with the findings. It never fails the build, uses `pull_request` only, and writes to the job summary on fork PRs where the token cannot comment.
- **PyPI-ready** (first published as 0.2.1 on 2026-10-08; see that dated entry). `pyproject.toml` gains a PyPI description, URLs and classifiers; the README installs with `pipx install model-serving-minefield`. The tag-triggered release workflow now checks the tag against the package version, runs `twine check --strict`, smoke-tests the installed wheel outside the checkout, and has a `publish-pypi` job using trusted publishing (no stored token) behind a `pypi` environment. It also installs jinja2 before the unit tests, which it previously did not. `tests/test_packaging.py` checks every `minefield/data` file is shipped and that the release runs only on a tag.

## 2026-09-25 - 0.2.1 (part 1): readable answers and a measured matcher

- **`minefield <what you see>`** now works with no subcommand and no quotes, and in a terminal prints a short answer instead of 250 lines of JSON: the few traps that match, how strong each match is, the one check to run next, and a clickable link. Piped or redirected output is still the full JSON contract, so scripts and agents see no change; `--text` / `--json` force either. `--limit` and `--log EXCERPT` are new.
- **New [symptom benchmark](benchmarks/README.md):** two plain-language user phrasings for every one of the 143 traps (a tune split and a holdout split) plus 40 off-domain questions. On holdout the matcher now ranks the right trap first 83.2% of the time (was 70.6%), in the top five 92.3% (was 86.0%), and returns a trap for 0% of off-domain questions (was 70%). `tests/test_symptom_benchmark.py` fails CI below a floor just under these numbers.
- Matcher changes behind those numbers: a real stop-word list (so "how do I" is not two concepts), rarity-weighted and stemmed matching, an on-topic gate that also covers the unverified-lead tier, title weighting, and a symmetric gibberish/garbage/nonsense synonym set.
- Each match carries a new additive `evidence_weight` field; the CLI's strong / possible / weak labels are calibrated thresholds on it. No existing field changed. Version 0.2.1 stays inside the `>=0.2,<0.3` pin integrations use.
- No registry entry changed. Registry count remains 143.

## 2026-09-24 - integration contract and private-path hygiene

- Package version moves to **0.2.0** because this release adds the supported public integration contract. Downstream adapters should pin `model-serving-minefield>=0.2,<0.3` rather than depending on registry internals.
- New `minefield.api.match_symptom()`: offline symptom ranking for integrations, returning the same diagnosis contract as `minefield guide`. `tests/test_integration_contract.py` pins it and the registry's `entries` layout. The Hermes plugin's incident matcher read a `traps` key that never existed, so `/minefield wtf` returned zero trap matches on every call without an error; it should call this function instead.
- Lead `source_refs` no longer point at `../mining/...`, a path this repository refuses by policy (39 dead links that also shipped private note filenames in every agent bundle). They are now `private-evidence:<note-id>` identifiers; a test refuses any other form and scans the shipped bundles for private paths.
- `community/impact.json` carried a private intake path, so `community/generate_impact.py --check` failed on main. Neither that check nor `community/tests` ran anywhere; both now run in `agent-platform` CI and `make test` / `make verify-generated`.
- `minefield --help` now describes every subcommand, and says that `guide` is the non-interactive form of `diagnose`.
- No registry entry changed. Registry count remains 143; Doctor coverage remains 19.

## 2026-09-18 - Traps 141-143 contributor promotion batch

- [**141**](traps/evaluation/141-sglang-python-chat-model-name-not-validated.md) - @scottleimroth: the affected SGLang Python OpenAI chat route can return ordinary HTTP-200 content for a request naming a base model the server does not serve. Current source shows sibling Rust chat and Responses paths performing model validation; scope remains route-specific. Status **contributor-measured, conditions as reported**.
- [**142**](traps/versioning/142-docker-volume-missing-bind-source-becomes-directory.md) - @scottleimroth: Docker creating bind syntax can turn a missing host source into a directory, moving the visible failure into model/config startup; fail-closed `--mount type=bind` and Compose long syntax provide controls. Status **contributor-measured, conditions as reported**.
- [**143**](traps/memory/143-qwen3-sliding-window-config-can-resolve-full-attention.md) - @scottleimroth: on pinned Transformers 5.12.1, a declared Qwen3 `sliding_window` can still reconstruct as all-full-attention because `use_sliding_window` defaults false and `max_window_layers` defaults 28. Blackwellboy independently reproduced the config-only mechanism; the separate ModelOpt exporter observation remains corroborating context. Status **contributor-measured, conditions as reported**.
- Registry count moves from 140 to 143; Doctor coverage remains 19, leaving 124 canonical entries unimplemented.

## 2026-09-17 - Trap 140 sparse-MLA request-row bounds during CUDA-graph warmup

- [**140**](traps/memory/140-sparse-mla-warmup-metadata-can-index-nonexistent-request-row.md) - Blackwellboy: on the pinned historical vLLM sparse-MLA lane, CUDA-graph warmup could produce metadata naming a request row that did not exist in the block table; the downstream mapper could turn that invalid row into either a wrong KV slot or an illegal access. Status **measured here, raw not published**.
- Current-main source re-check is explicitly narrower: padded block-table construction appears to avoid the historical producer/cardinality mismatch at the cited revision, while independent request-row and block-column bounds remain the defensive consumer contract. No upstream known-good pin is claimed.
- Registry count moves from 139 to 140; Doctor coverage remains 19, leaving 121 canonical entries unimplemented.

## 2026-09-14 - Trap 139 switchless NCCL peer/device selection

- [**139**](traps/runtime/139-stock-nccl-round-robins-hcas-to-the-ring-successor.md) - @btcxoomer: on the reported 3-node DGX Spark switchless lane, NCCL selected an interface that could not physically reach the intended peer; the same failure reproduced in the serving bring-up and a minimal collective. Status **contributor-measured, conditions as reported**.
- Independent public implementation and four-node qualification evidence is credited to **Alex Ellis (@alexellisuk), OpenFaaS Ltd**, via `alexellis/switchless-nccl`. The entry keeps Alex's four-node evidence separate from @btcxoomer's exact 3-node mechanism and preserves Alex's own upstream provenance.
- Corrected the earlier draft's GID guidance: one numeric GID index is not a portable cross-host fix; Trap 114 remains the canonical portability warning.
- Registry count moves from 138 to 139; Doctor coverage remains 19, leaving 120 canonical entries unimplemented.

## 2026-09-07 - Trap 138 structured-output corruption

- [**138**](traps/evaluation/138-ngram-prompt-lookup-duplicates-structured-output-tokens.md) - @scottleimroth: on the reported vLLM 0.28.0 aarch64 / Qwen3.8-27B BF16 lane, draftless n-gram prompt lookup produced HTTP-successful responses whose assistant `content` duplicated ordinary keys/values and became invalid JSON; the matched speculation-off control removed those malformed cases. Status **contributor-measured, conditions as reported**.
- Scope stays narrow: the A/B isolates the reported draftless n-gram configuration and does not generalize to all speculative decoding, engines, checkpoints, or n-gram settings.
- Registry count moves from 137 to 138; Doctor coverage remains 19, leaving 119 canonical entries unimplemented.

## 2026-09-02 - fail-closed probe and implementation-path evidence

- [**136**](traps/evaluation/136-pipeline-reports-consumer-status-not-producer-failure.md) - @vcruz305: a successful log consumer can replace a crashing probe's status and turn a visible traceback into `rc=0`. Status **contributor-measured, conditions as reported**.
- [**137**](traps/evaluation/137-kernel-selector-return-is-not-process-exit-status.md) - @vcruz305: EXL3 extension dispatch selectors were misclassified as process failure codes despite correct finite output. Status **contributor-measured, conditions as reported**.
- Playbook [`agentic-research-integrity.md`](playbooks/agentic-research-integrity.md) adds a fail-closed implementation-path proof gate: build, load, call, output, negative-control, and timing identity.
- Registry count moves from 135 to 137; doctor coverage remains 19, leaving 118 canonical entries unimplemented.

## 2026-08-25 - FlashRDMA follow-up (Trap 134 TRANSPORT corroboration + trap 135)

- [**134**](traps/evaluation/134-link-up-is-not-path-proof-for-the-interface-under-test.md) addendum - controlled same-endpoint / same-pin / path-only wired-versus-Wi-Fi A/B with path proof; offline attribution preflight returned **`TRANSPORT`**. Status unchanged: **measured here, raw not published**. Does not claim universal Ethernet superiority, Flash-caused gain, RoCE, or GPUDirect.
- [**135**](traps/evaluation/135-concurrent-http-clients-are-not-concurrent-model-execution.md) - Blackwellboy: concurrent HTTP clients are not concurrent model execution. Status **measured here, raw not published**. Distinguishes client concurrency from completed-work / execution concurrency; related but not owned by traps 41 / 46 / 110 / 128.
- Playbook [`before-you-publish-an-ab.md`](playbooks/before-you-publish-an-ab.md) §11 - contrasting composite versus controlled `TRANSPORT` examples for the same "wired was faster" narrative.
- Offline helper [`checks/concurrency_execution_proof_preflight.py`](checks/concurrency_execution_proof_preflight.py) flags `CLIENT_CONCURRENCY_NOT_EXECUTION_PROOF` from ladder metadata.
- Registry count moves from 134 to 135; doctor coverage remains 19, leaving 116 canonical entries unimplemented.

## 2026-08-25 - FlashRDMA transport attribution harvest (trap 134 + Trap 49 addendum)

- [**134**](traps/evaluation/134-link-up-is-not-path-proof-for-the-interface-under-test.md) - Blackwellboy: link-up / negotiated speed is not path proof that the labelled interface carried a transport benchmark. Status **measured here, raw not published**. Multi-homed measurement footgun; claim boundary excludes protocol/switch/RDMA/GPUDirect failure claims.
- [**49**](traps/evaluation/49-prompt-not-tokenized-to-target.md) gains a dated FlashRDMA corroboration addendum: character/repeated-text "8K" fixtures understated tokenizer depth; corrected fixtures **61 / 1015 / 4019 / 8004**. TheTom remains Found by.
- [Before you publish an A/B](playbooks/before-you-publish-an-ab.md) §11 adds the MODEL / SERVING_ENGINE / TRANSPORT / END_TO_END claim ladder, a sanitized cross-session FlashRDMA example deliberately classified `END_TO_END_COMPOSITE_ONLY` (path + endpoint + revision moved), and a native RoCE/GPUDirect claim boundary.
- Offline metadata gate: [`checks/benchmark_attribution_preflight.py`](checks/benchmark_attribution_preflight.py) + [`docs/benchmark-attribution.schema.json`](docs/benchmark-attribution.schema.json). Not part of live Doctor.
- Public mining note: private evidence archive *(private evidence archived)* (W32 under test; PR#12 map/UDP fixes remain engineering-only).
- Registry count moves from 133 to 134; doctor coverage remains 19, leaving 115 canonical entries unimplemented.

## 2026-08-25 - PR #61 adjudicated + Q16/Q17 promoted (canonical 127-133)

Maintainer pass over **@sethforprivacy** PR #61 plus the two long-standing strong candidates from **@tonyd2wild**. Contributor commits/credit are preserved; numbers are assigned gaplessly at merge as MAINTAINING requires.

- [**127**](traps/versioning/127-bind-mount-shadow-drift-crash-loop.md) - @sethforprivacy: whole-file bind-mount shadow + unattended image drift can turn a previously valid operator patch into an import crash loop.
- [**128**](traps/runtime/128-admission-flag-never-read-decode-starvation.md) - @sethforprivacy: `max_num_partial_prefills` can be accepted/configured while the measured scheduler path never reads it, leaving decode starvation invisible to the preemption counter.
- [**129**](traps/memory/129-prefix-cache-hit-min-across-kv-groups.md) - @sethforprivacy: shared prefix reuse can collapse past a sliding-window horizon because the common hit is the minimum across KV groups; high aggregate hit rate can hide it.
- [**130**](traps/runtime/130-cudagraph-clamp-runs-top-shape-eager.md) - @sethforprivacy: CUDA-graph capture-size clamping can leave the largest speculative decode shape eager even while smaller shapes are captured.
- [**131**](traps/versioning/131-hf-refs-file-breaks-offline-resolution.md) - @sethforprivacy: HF hub `refs/*` byte/mapping defects can break offline revision resolution. This is PR #61's proposed 133, renumbered at merge; the trailing-newline half has public upstream corroboration in huggingface_hub #4133.
- [**132**](traps/runtime/132-cold-prefill-spec-placeholder-corrupts-prompt-tail.md) - @tonyd2wild, original scheduler-guard fix credited to @Roady001: cold chunked prefill can receive speculative placeholders and corrupt the prompt tail while warm smoke tests remain clean (issue #36 / Q16).
- [**133**](traps/runtime/133-dspark-loader-drops-shared-expert.md) - @tonyd2wild: a DSpark draft-loader mapping gap can silently skip the shared expert, collapsing speculative acceptance/throughput while target-verified output stays coherent (issue #38 / Q17).

PR #61 dispositions that deliberately did **not** get their proposed numbers:

- proposed **131** parallel-loader/UMA wedge: **HELD in mining**, because the observed NCCL timeout + hard worker wedge is strong but the claimed transient-UMA-memory cause is not isolated from other distributed-loader failure modes;
- proposed **132** first-request JIT: **FOLDED into Trap 54**, because cold compilation/graph/cache warm-up and first-arm A/B contamination are already Trap 54's mechanism. Seth's 10+ minute cold-boot observation and JIT log signature are retained there.

Second-lane additions from @sethforprivacy to Traps **61, 71 and 124** are retained; Trap 124's prose was repaired during integration so the clock-query caveat no longer duplicates/truncates the existing fix paragraph.

Also corrects the newly merged Trap 10 AutoRound addendum after Codex review: the matched behavior fixture stayed green, but the separate tiny intelligence smoke was **8/8 Frozenlock vs 7/8 OBLIT** (one strict tool-call-format near-miss), so no intelligence-equivalence claim is made.

## 2026-08-24 - traps 125-126: community DGX Spark memory guard + Ling thinking-off semantics

- [**Trap 125**](traps/memory/125-cgroup-memorymax-does-not-account-gb10-cuda-uma.md), found by **@scottleimroth**: on the measured DGX Spark / GB10 cgroup-v2 path, `MemoryMax` did not account CUDA unified-memory allocations strongly enough to enforce the cap; a plain host-allocation positive control did. Scope stays contributor-measured and GB10-specific.
- [**Trap 126**](traps/reasoning/126-ling-thinking-false-spills-reasoning-into-content.md), found by **@scottleimroth**: on inclusionAI's working Ling-3.0 fork, free-text `thinking:false` left reasoning token work essentially unchanged and spilled the trace into `content`, while the same toggle under JSON structured output materially reduced tokens.
- Issues #57 and #58 remain in the preregistered open queue until the maintainer integration lands and their issue lifecycle can close cleanly.

## 2026-08-21

### Trap 124: DGX Spark / GB10 can get stuck in a low-power state while reporting P0 and high utilization

First-party measurement on an NVIDIA DGX Spark using GB10. Status **measured here,
raw not published**.

- [124](traps/runtime/124-dgx-spark-gb10-stuck-low-power-state-under-load.md)
  records a persistent low-power platform state: under sustained load the unit
  stayed at high utilization and `P0` while SM/graphics clocks and power draw
  remained abnormally low, with both low-level BF16 compute and LLM serving
  degraded. `nvidia-smi -lgc` accepted an applications-clock lock without
  recovering observed clocks or throughput. A complete AC power removal changed
  the platform power state; clocks, power, BF16, and Ornith SGLang throughput
  recovered together. A post-recovery ~6h33m longevity window (505 telemetry
  samples; decode 71.47-74.48 tok/s; BF16 91.49-92.64 TFLOP/s;
  `LOW_POWER_RECURRENCE=NO`) showed the recovered state remained healthy without
  proving a permanent fix or recurrence rate.
- Claim boundary is deliberate: the entry proves the stuck low-power state and
  the AC-removal recovery on the measured NVIDIA DGX Spark / GB10 unit. It does
  **not** prove a specific PD, EC, or SoC firmware root cause, that ordinary
  reboot fails as a first-party measured claim (public reports are corroboration
  only), a permanent fix, or first-party applicability beyond DGX Spark / GB10.
- Registry count moves from 123 to 124; doctor coverage remains 19, leaving
  105 canonical entries unimplemented.

## 2026-08-19

### Trap 123: abrupt API-server PID kill can leave vLLM V1 EngineCore orphaned with GPU memory

Contributed by **vcruz305**; measured on a DGX Spark (GB10) running vLLM
build `0.1.dev1+g75231eff2.d20260809` and `NemotronHForCausalLM` at NVFP4.
Status **contributor-measured, conditions as reported**; the registry has not
claimed an independent reproduction.

- [123](traps/runtime/123-vllm-v1-enginecore-orphan-holds-gpu-memory.md)
  records Cruz's contributor-measured parent-only SIGKILL failure: the outer
  API-server PID exited while a distinct `VLLM::EngineCore` survived and still
  owned 104277 MiB of GPU memory. Current upstream retains explicit graceful
  EngineCore shutdown machinery, so the canonical claim is intentionally
  scoped to abrupt/naive parent-only teardown rather than all vLLM shutdowns.
- The fix is to kill the `VLLM::EngineCore` PID directly, found via
  `ps aux` or by cross-referencing `nvidia-smi --query-compute-apps`, or to
  launch inside a process group (`setsid`) and kill the whole group.
- Offline adjudicator: `checks/vllm_enginecore_orphan_probe.py`.
- Registry count moves from 122 to 123; doctor coverage remains 19, leaving
  104 canonical entries unimplemented.

## 2026-08-17

### Trap 122: FULL CUDA-graph capture silently corrupts Qwen3.8 MTP verification on vLLM 0.27.1

Contributed by **ayayalar (A Y)**; measured on the contributor's single RTX
5090 with vLLM 0.27.1 and `unsloth/Qwen3.8-27B-NVFP4`. Status remains
**contributor-measured, conditions as reported**; the registry has not claimed
an independent reproduction.

- [122](traps/runtime/122-full-cuda-graph-corrupts-qwen38-mtp-verification.md)
  records a silent HTTP-200 output collapse under FULL CUDA-graph capture of the
  MTP verification path. The finding was first exposed with
  `turboquant_4bit_nc` KV, but the contributor later reproduced the same FULL-
  graph collapse with `fp8` KV, refuting the original "4-bit KV is the gate"
  hypothesis.
- The discriminating control is now **FULL versus PIECEWISE**, not merely MTP-on
  versus MTP-off. Dynamic speculative decoding forces PIECEWISE on this build
  and restores correct output with MTP still active; the public working recipe
  reports tools 12/12, needles 8K-196K PASS and ~148.5 tok/s single-stream at
  its published default.
- Trap 62 remains the owner of its older DeepSeek/drafter-configuration evidence
  and unisolated full-graph report. Trap 122 is the scoped Qwen3.8/vLLM 0.27.1
  graph-mode A/B and does not retroactively strengthen Trap 62's evidence.
- Registry count remains 122 after the renumber from the contributor's original
  provisional ID 117; doctor coverage remains 19, leaving 103 canonical entries
  unimplemented.

## 2026-08-16

### Multi-node serving traps from a 4x DGX Spark GB10 fleet (117-121)

Contributed by **tonyd2wild**, measured on four DGX Spark (GB10, sm_121a,
aarch64) nodes over RoCE serving GLM-5.2. Five new canonical entries, all
contributor-measured. One additional source-level candidate is retained in
`mining/` rather than counted because no replication is actually running:

- [117](traps/runtime/117-fuse-gemm-comms-accepted-then-disabled.md) a
  compilation flag is echoed back enabled and runs disabled; forcing it via the
  documented override crashes multi-node, because the fused path rendezvouses
  through symmetric memory within a single host
- [118](traps/runtime/118-ray-log-monitor-off-hides-worker-progress.md) a
  healthy boot looks deadlocked because `ray start --include-log-monitor=false`
  keeps every worker line off the driver log
- [119](traps/memory/119-free-memory-drifts-down-after-churn.md) unified-memory
  free drifts down after churn, so a tuned utilization starts failing and the
  NCCL errors that dominate the log belong to the ranks that did not fail.
  Temporal companion to [13](traps/memory/13-utilization-fraction-on-unified-memory.md)
- [120](traps/runtime/120-indexer-block-table-omits-spec-overhang.md) an
  indexer block table sized from `max_model_len` alone is one block short once
  MTP spec tokens push past it, which only shows at three or more concurrent
- [121](traps/runtime/121-ssh-fanout-mangles-json-args.md) structured argv
  is re-parsed by a remote shell in an SSH fanout; container IDs are not worker
  readiness, and Docker state alone is not used to diagnose the quoting fault
- prepack name/format collision candidate *(private evidence archived)*:
  source inspection shows a decoder-selection path driven by tensor names rather
  than dtype/metadata. The suspect conversion was not run, so this remains a
  mining lead with pre-registered CONFIRM/REFUTE criteria rather than a numbered trap

Reported first as issues
[#43](https://github.com/Blackwellboy/model-serving-minefield/issues/43),
[#44](https://github.com/Blackwellboy/model-serving-minefield/issues/44),
[#45](https://github.com/Blackwellboy/model-serving-minefield/issues/45),
[#46](https://github.com/Blackwellboy/model-serving-minefield/issues/46).

## 2026-08-15

### Qwen3.8 reasoning/template configuration traps (first-party extension)

Independently reproduced by **Blackwellboy** on
`RadixArk/Qwen3.8-27B-NVFP4@52d1adc` (template SHA `c3cf9e34...`). Prior
public lead: **TheTom/offlabel**.

Extends existing entries rather than allocating four new numbers:

- [trap 03](traps/reasoning/03-enable-thinking-default-drift.md) - unset effort defaults to **xhigh**
- [trap 07](traps/reasoning/07-reasoning-effort-silently-ignored.md) - **medium** accepted without instruction
- [trap 04](traps/template/04-history-reasoning-stripping.md) - preserve defaults **true** (replay polarity)
- [trap 25](traps/template/25-empty-think-blocks-poison-prefix-cache.md) - empty think wrappers on content-only priors

Public offline check + Apache-2.0 template fixture:
`checks/reproduce_qwen38_reasoning_config_traps.py`,
`checks/fixtures/qwen38_nvfp4_52d1adc/`.

Mining note:
private evidence archive *(private evidence archived)*.

## 2026-08-11

- Muse Glimmer 30B campaign (llama.cpp + DFlash): **no new trap IDs.** Existing-owner extensions and one mining note only.
  - Mining: 2026-08-11-muse-glimmer-30b-reasoning-control-and-stack.md *(private evidence archived)* - card system-low dual LOW+HIGH render vs clean kwargs-low; full EvalPlus coding cost **not demonstrated**; ops latency/reasoning-length reduction bounded; claim boundaries for Qwen practical lane and DFlash.
  - Addenda: [07](traps/reasoning/07-reasoning-effort-silently-ignored.md), [12](traps/evaluation/12-empty-content-at-token-ceiling.md), [21](traps/versioning/21-no-generation-config-server-defaults-win.md), [42](traps/evaluation/42-single-turn-harness-scores-tool-calls-as-wrong.md), [77](traps/reasoning/77-only-one-request-field-is-validated.md), [78](traps/tools/78-tool-choice-accepted-and-ignored.md), [111](traps/evaluation/111-greedy-spec-decode-medians-are-a-content-lottery.md).
  - Index: [models/README.md](models/README.md) Muse row; [stacks/llama-cpp.md](stacks/llama-cpp.md) render check; playbooks `before-you-publish-an-ab` and `porting-a-harness` (render SHA + content-only extract).
  - Explicit non-owner: trap [113](traps/template/113-inline-system-role-is-not-a-stable-contract.md) is **not** the dual-directive mechanism.

## 2026-08-08

- [Trap 116](traps/runtime/116-successful-load-does-not-prove-first-forward-dtype-path.md): successful multi-rank model load does not prove the first-forward F16 embedding/dtype helper path (0008 fail after load; 0009 old error absent without proven completion; 0010 instrumented embed+generation proof). Patch author: Victor Cruz / vcruz305. Hardware qualification: Blackwellboy.
- Registry count 115 to 116; doctor coverage remains 19, leaving 97 entries unimplemented.

- [Trap 114](traps/runtime/114-hardcoded-rdma-gid-index-is-not-portable.md): a hard-coded RDMA/RoCE GID index is not portable across hosts (forced index can fail while automatic selection succeeds; measured on multi-host Spark-class fabric; sanitized).
- [Trap 115](traps/evaluation/115-exit-137-is-not-oom-killer-proof.md): exit status 137 is SIGKILL-class termination, not OOM-killer proof by itself (keep allocation failure, exit 137, and kernel OOM-killer evidence separate).
- Trap 112 addendum: distributed lifecycle ladder (protocol green ≠ resident ≠ first forward ≠ generation complete ≠ clean teardown), including LoadReady-class and finish-ack classes under the same readiness owner.
- Registry count 113 to 115; doctor coverage remains 19, leaving 96 entries unimplemented.

## 2026-08-06

- [Trap 113](traps/template/113-inline-system-role-is-not-a-stable-contract.md): inline system role is not a stable render contract (classifier + pinned evidence; credit @wqh17101 for source map).
- Trap 56 addendum: pinned source/render boundary for DeepSeek and cross-model Jinja classes.
- CLI: `minefield classify-inline-system`.

## 2026-08-06

- [Trap 77](traps/reasoning/77-only-one-request-field-is-validated.md): startup-configuration unvalidated control addendum (issue #19, @scottleimroth).
- [Trap 112](traps/runtime/112-process-liveness-is-not-model-readiness.md): process liveness is not authenticated model readiness (issue #21, @scottleimroth).
- Checks: `vllm_environ_registration_probe`, `endpoint_readiness_hierarchy_probe`.

New entries and structural changes, newest first. Cadence: entries land as
they are verified; issue reports get a first maintainer response within a
few days.

## 2026-08-03

- **Traps [109](traps/quantization/109-requant-skips-draft-layer-experts.md) through [111](traps/evaluation/111-greedy-spec-decode-medians-are-a-content-lottery.md): a requant whose exclusion list broke its own drafter, and the two measurement traps stepped in while proving it.** The source is a first-party NVFP4 routed-experts requant of DeepSeek-V4-Flash-0731, served by a vLLM-derived NVFP4 fused-MoE build at tensor parallel 2 on 2x RTX PRO 6000 Blackwell. All three land at **measured here, raw not published**, and each names what a stranger can check without us. [109](traps/quantization/109-requant-skips-draft-layer-experts.md) is the one to read: the requant excluded the MTP layers, their expert weights stayed in the source MXFP4 format, the NVFP4 fused-MoE path loaded them anyway without a single log line, and cumulative draft acceptance sat at **14.7%** against the vendor's published 50.8% while speculation lost to its own no-speculation baseline. The recovery is a closed-form MXFP4 to NVFP4 recast of the MTP experts, 603,979,776 of 603,979,776 blocks bit-identical, and the recast checkpoint with its conversion report is public on the hub, which is what makes the layout half of the entry checkable. The recovery was itself nearly rolled back over a drafter sampling method garble, and the entry records the inversion against [62](traps/runtime/62-spec-decode-garble-under-wrong-drafter-config.md): the method that garbles on this lane is the method that stabilised that one. [110](traps/evaluation/110-unscreened-bench-on-a-shared-endpoint.md) is why the first benchmark of the fix read 41 to 77 tok/s on a lane that cleanly does 167 to 302: co-tenant traffic inside the timing window, screened afterwards by two reads of `/metrics` per timed run, 12 of 12 windows clean, and it scopes the co-tenancy null in [95](traps/runtime/95-two-gpu-co-tenancy-does-not-perturb-either-lane.md): sharing a host was not the hazard, sharing an endpoint is. [111](traps/evaluation/111-greedy-spec-decode-medians-are-a-content-lottery.md) is the variance that survives screening: two clean suites, same config, same twelve prompts, medians 242.5 and 199.9 tok/s, because greedy tie-breaks resample the generated text across sessions and acceptance prices the text, roughly linearly, 2.8 accepted per step decoding at about 168 tok/s and 5.6 at about 302. Its fix is quoting the range and the acceptance profile next to any speculative median, and refusing cross-session A/Bs below about a 20% effect. Registry count 108 to 111.

## 2026-07-30

- **Trap [98](traps/runtime/98-speculative-decode-default-max-seqs-oom-uma.md) lands from [@smfworks](https://github.com/smfworks) at `contributor-measured, conditions as reported`.** On his vLLM 0.25.1, Laguna S 2.1 NVFP4, DFlash K=15, 128 GB UMA configuration, `max-num-seqs=256` OOMed before ready, 32 OOMed under concurrent agent traffic, and 4 was stable over the reported four-day operational interval. A separate @Blackwellboy 12-hour soak was stable at K=7 / sequences=32; it is retained as a differently configured counter-observation, without borrowing its session or turn counts. The two runs show that a sequence value validated at one speculative depth must not be assumed safe at another. They do **not** isolate direct K x sequences scaling or a universal threshold. The check now records startup, first-request, bounded-concurrency and declared-window outcomes separately for the exact configuration instead of treating one successful request or a product calculation as a pass. Registry count 107 to 108; doctor coverage remains 19, leaving 89 entries unimplemented.

## 2026-07-29

- **Traps [105](traps/evaluation/105-acceptance-estimator-unnamed.md) through [108](traps/evaluation/108-burn-canary-is-bistable-not-degrading.md): four entries from two long soaks, and three of the four are instrumentation traps rather than serving defects.** Sources are a 2,400-request / 10.20 h soak of a community abliterated DeepSeek-V4-Flash (vLLM `0.21.1rc1.dev339+g1967a5627bc3`, TP=2 on two GB10 nodes, MTP K=3) and a 2,045-turn / 13.009 h soak of NVIDIA Nemotron 3 Super 120B A12B NVFP4 (vLLM 0.20.0, single node). Both are **single serves with no baseline arm**, both land at **measured here, raw not published**, and every entry says so. [105](traps/evaluation/105-acceptance-estimator-unnamed.md) is the one to read: on the same 2,400 requests, token-weighted acceptance is **72.70%** and request-weighted is **66.39%**, a **6.31 point** gap where neither number is wrong, and `/metrics` will hand you a third, process-wide **73.4%** that is not scoped to your requests at all. Pairing that unscoped numerator against a request-scoped denominator inflated our own published gap from 6.31 to 7.0 until it was caught, and the entry keeps that admission because the entry's thesis is exactly the error it made. Per task family the same run spans **43.37% to 78.14%**, a 34.78-point spread against a pooled 66.39% that describes no family on the lane. [106](traps/memory/106-kv-occupancy-ceiling-is-not-a-leak.md) and [107](traps/memory/107-soak-duration-changes-the-verdict.md) are the same error in opposite directions: KV occupancy climbing +3.6 points per 60 requests to a 96.4% ceiling is a prefix cache doing its job (and our own per-request `cache_salt` forcing misses), while container memory rising monotonically for 5.4 h is a **bounded transient that fully reverts** by 13 h, ending below its own h=1.09 value. A short soak would have published both as leaks. [108](traps/evaluation/108-burn-canary-is-bistable-not-degrading.md) is why a consecutive-pair burn detector is the wrong detector: 25 fixed-seed temperature-0 samples produced **exactly 2 distinct outputs**, 21 and 4, alternating, so a detector comparing each sample to the previous one fires on every switch and reports degradation that is not happening. Also in this batch: a dated addendum to [12](traps/evaluation/12-empty-content-at-token-ceiling.md) giving the organic-load rate (**92 of 2,045 turns, 4.50%**, all thinking-on and all `finish_reason: length`, against **0 of 1,022** thinking-off) and the per-family concentration behind it (reasoning **30.82%** of thinking-on turns, three of seven families never once), plus three private evidence archive *(private evidence archived)* notes. Registry count 103 to 107. Trap **98 remains held** and the numbering helper still reports it as the next free number.

- **The first published SGLang evidence surfaces, from [@newageinvestments25-byte](https://github.com/newageinvestments25-byte) on a DGX Spark.** A pinned Nemotron NVFP4 control generated first; Laguna S 2.1 then loaded its `CompressedTensorsW4A4Nvfp4MoE` path and generated a correct first token, which refutes Q7 under the criterion written before the run without claiming that Laguna's degraded longer output is healthy. Two 14-request doctor runs confirm Q8 portability and add SGLang conditions to traps [02](traps/template/02-orphaned-think-close-tag.md), [12](traps/evaluation/12-empty-content-at-token-ceiling.md) and [77](traps/reasoning/77-only-one-request-field-is-validated.md), all labelled **contributor-measured, conditions as reported**. The same run found a bounded doctor defect: SGLang identifies itself through `owned_by: "sglang"` in `/v1/models`, while the doctor looked only for `/props` and `/version`; the detector and fixture now carry that response shape. Pinned conditions and disposition *(private evidence archived)*.

- **Traps [99](traps/runtime/99-sdpa-causal-attention-fails-gfx1151.md) through [104](traps/versioning/104-stale-launch-script-silently-reverts-config.md): the registry's first gfx1151 coverage, and its second external batch**, from [@smfworks](https://github.com/smfworks), measured on a mixed DGX Spark, gfx1151 and SM120 fleet. All six land at **contributor-measured, conditions as reported**, which is the label he applied himself, unprompted and correctly, to all seven he filed. That is the first time the [status vocabulary](CONTRIBUTING.md#status-vocabulary) has been used correctly by a contributor without a maintainer correcting it afterwards, and the vocabulary was rewritten in the previous batch precisely because it had misled the previous contributor. The one to read is [100](traps/runtime/100-oem-kernel-kfd-rejects-gfx1151-code-objects.md): GPU memory allocates, the device enumerates, and every kernel then fails with `hipErrorInvalidImage`, because the OEM kernel's KFD rejects every code object built for the card. Nothing in that sequence points at the kernel. [99](traps/runtime/99-sdpa-causal-attention-fails-gfx1151.md) is the same shape one layer up: causal SDPA fails on gfx1151 and the error surfaces asynchronously on a later `torch.cat`, so the traceback names an operation that is not the fault. [102](traps/quantization/102-nvfp4-bottleneck-is-bf16-gemm-not-moe.md) is a redirect rather than a bug: on an NVFP4 MoE serve the BF16 GEMMs are 44% of the time and the MoE path is 22%, so the flag everyone reaches for is tuning the smaller half. Its measurement is [@Hikari_07_jp](https://github.com/hikarioyama/qwen36-a6b)'s and the entry says so; @smfworks is the reporter, not the measurer, and neither of them had to be asked to make that distinction. [104](traps/versioning/104-stale-launch-script-silently-reverts-config.md) pairs with [53](traps/runtime/53-config-edit-never-took-effect.md) and inverts it: there the edit never reached the process, here the running process is correct and the script that would restart it is not, so the configuration is right until the day something restarts it.

- **The seventh entry of that batch is held, and the number is held with it.** His 98 attributes a 12-hour crash-free run to `max-num-seqs=4`. The soak it cites is ours, and ours ran `K=7 / max-num-seqs=32` ([primary](https://github.com/Blackwellboy/laguna-s21-lab/blob/main/soak/LAGUNA_SOAK_12H_20260725_RESULTS.md)), so either the trap is a real measurement on his own fleet whose counts have been attached to the wrong run, or it is a citation error. Those need different fixes and only he can say which, so it is a correction request rather than a rejection and the reconciliation is not ours to do. Trap 98 stays unassigned in the meantime: the [numbering helper](integrity/registry_integrity.py) derives the next free number from the tree and now reports 98, so the entry keeps its number if it comes back.

- **A style rule stopped gating contributor prose, and a leak rule did not.** The push that carried this batch was refused on 27 em dashes by a rule that appeared in no contributor-facing document, alongside one genuine finding: a `HOST:PORT` example carrying a real internal port. Those two were the same check and are now two. Style is the dash class, it is skipped on registry entries whose Status line says contributor-measured, and every skip is printed. Leak is hostnames, ports, home paths, LAN, tailnet and corpus identifiers, and it is whole-tree with no exemption of any kind. See [House style](CONTRIBUTING.md#house-style), which is also now the first place either rule has been written down where a contributor would find it.

## 2026-07-28

- **A fourth tier, [upstream-reported](upstream/), and the fifty-candidate queue behind it is now worked out rather than sitting still.** Roughly fifty mined upstream candidates had been unpublished for months, most blocked as not-testable for want of a stack we do not run, several of them maintainer-confirmed with reproductions in the thread. That is real information helping nobody, and publishing it also creates the one thing a private queue cannot: somewhere for a reader who **does** have the stack to settle it. Eleven are published; twenty-two are closed as too weak so they stop being re-queued; nine are named as already covered by a measured entry. The tier lives in its own **directory**, not behind a word in a status line, so a stranger can tell measured from reported at a glance. Every entry must carry a primary source **with the date somebody opened it**, the reporter, whether a maintainer engaged and the issue state, both from closed vocabularies, an explicit sentence that nobody here has reproduced it, and an invitation with CONFIRM and REFUTE criteria. `integrity/upstream_integrity.py` asserts all seven per entry plus five separations: never in [Core](CORE.md), never in the doctor's `TRAP_PATHS`, never a README symptom row, never a file under `traps/`, and **no new "reported by others" entry in `traps/`** against a recorded snapshot of the twenty-three that predate the tier, without that last one the easy path for the next such report is the old label and the directory separation never gets used. Twenty-four mutation cases, twenty-two firing and two honest controls. One of the controls is the bug this checker shipped with: `read on` and its date land on separate lines in hard-wrapped entries, and the single-space version of the pattern failed 4 of the first 11, every one correctly dated. That is the same line-wrap defect written up in `contradiction_gate.py`, reappearing in the next checker written after it.

- **Reading the primary sources corrected six misdescribed candidates across four classes (out of roughly thirty-five with a source we could read), and two of them we had been about to test for a bug that is not there.** The classification note *(private evidence archived)* records every disposition. R2-23, the VL reranker, was ranked seventh of fifty as a well-attested vLLM scoring defect and our own blocked-candidates note carried a test plan to confirm it; the thread closes with **the reporter** saying the scores were fine once the chat template was supplied, and then that a **hand-copied** template still misbehaved where a **downloaded** one did not. That correction is on the blocked note now, and the trap that is actually there, a scoring path has no correctness signal, so it returns confident, well-formed, near-reversed numbers, is published as [U10](upstream/U10-vllm-vl-reranker-without-chat-template.md). Two candidates cited a maintainer's **tracking index** for claims it does not make; one source had been **retracted by its own author**; one had its headline answered by a maintainer with "which is demonstrably incorrect", while the sibling claim in the same issue stayed open and unanswered, and that sibling is what [U02](upstream/U02-ollama-go-runner-drops-sampling-penalties.md) publishes, with the dispute stated. A desk mining list is a lead. The tier's evidence bar now says so and the checker enforces it.

- **The strongest thing in the new directory is two bugs a maintainer reproduced and a bot closed.** [U08](upstream/U08-sglang-harmony-commentary-channel-valueerror.md) carries `maintainer reproduced`, @byjiang1996 wrote "Successfully reproduced the issue" and posted the evidence, with `bug` and `high priority` still attached when an inactivity bot closed it two months later. Anyone searching that tracker today sees a closed issue and reasonably infers it was resolved; nothing in the thread supports that. **`closed, not fixed` is a value in the issue-state vocabulary for exactly this**, and a mutation test asserts that writing a stale close as "closed (stale bot)" fails rather than silently reading as a fix. [U11](upstream/U11-glm-tool-content-array-renders-empty.md) is the opposite kind of provenance and the best-sourced entry here: a report **from the model vendor**, pinned on their own repository, with the fixed template shipped, and it is an independent instance of the mechanism we measured ourselves in trap [67](traps/template/67-history-rendered-as-object-repr.md), reaching the tool role on two other stacks.

- **Five stack pages that exist to say we have measured nothing.** [TensorRT-LLM](stacks/tensorrt-llm.md), [text-generation-inference](stacks/text-generation-inference.md), [TabbyAPI and ExLlama](stacks/tabbyapi.md), [LM Studio](stacks/lm-studio.md) and [text-generation-webui](stacks/text-generation-webui.md). Each names which of our mechanism classes most likely apply **and why**, with the measured entry each class comes from, the check a reader would run, and how to report. TGI is the largest unexplained hole in this registry: not one entry names it in either direction. Writing them caught two counting errors that would have overstated coverage: LM Studio's single entry is **inherited**: trap [24](traps/template/24-official-template-breaks-cpp-jinja.md) names it as an environment the C++ Jinja defect applies to, and that entry was measured on llama.cpp, and the five entries naming **EXL3** name a quantization format, not TabbyAPI or ExLlamaV2 as a server, so the TabbyAPI row is 0 and not 5. Reading those five as stack coverage would have been the exact error trap [10](traps/quantization/10-quant-label-is-not-the-kernel-path.md) is about. The stacks index now carries a separate upstream-reported column, and the two never add together.

- **The front door now warns people before they paste, and blank issues are off.** The trap form asks a stranger what they saw and the honest answer is usually a log, and it carried no redaction guidance at all. It now leads with a prominent scrub warning, a required scrub checkbox, and a worked sanitised-versus-unsanitised log excerpt, because "remove sensitive data" is advice nobody can act on and two placeholder-substituted lines are. A [SECURITY.md](SECURITY.md) covers the case that had no path at all: reporting a credential leak privately, **including one already published in an issue by mistake**, with rotate-first as step one because it is the only step that protects the reporter and it needs nothing from us. Blank issues are disabled, since a blank issue routes around every one of those warnings and a warning the reporter can skip in one click is decoration; a second short form exists so that questions, corrections and "I need to report something privately" still have a door, and it carries the same warning. **The example itself was rewritten once:** the first draft used a realistic token prefix and a private-range address, and the whole-tree sanitizer refused the push over the redaction guidance. It is now built from documentation-reserved values. Adjudicating a waiver would have been the wrong fix, and the file records why.

- **The PR template taught three of the five status labels, and now cannot.** It listed reproduced here, reported by others and under test, missing **contributor-measured, conditions as reported** and **measured here, raw not published**: precisely the two an external contribution needs. That is the same defect that made this registry's first external contribution arrive mislabelled, which we corrected publicly and recorded as **our documentation bug**. CONTRIBUTING was fixed at the time. The template that taught the wrong set was not, because nothing asserted the two agree. The template now carries all five with an evidence-pointer requirement, and `reference_integrity.py` asserts the agreement four ways: the canonical table in CONTRIBUTING is parsed and compared against `contradiction_gate.LABELS`, against this checker's own stem list, against every surface carrying a `status-vocabulary` marker, and against any line anywhere in the tree that slash-joins two or more labels without carrying all five. Eight mutation cases, six firing and two honest controls; the honest controls are not padding, since the first version of the check reported a correctly wrapped label as missing and a guard that fires on good surfaces gets waved through. Two live defects fell out of writing it: two broken links in the new template, and a file-wide containment test that could not see a label deleted from an enumeration when the same label appeared elsewhere in the file.

- **CI now runs what the pre-push hook runs.** `checks/tests/test_check_contract.py`, the guard against a check that cannot fail, was in the local `run_checks` and **not** in the Actions workflow, which named `test_preflight_kwargs.py` alone. So a vacuous-check regression depended on somebody having the hook installed, and that hook had already failed to fire once this week because a file was not executable. Naming files is what let one go missing, so the step now loops over every `test_*.py` under `checks/tests` and **fails on zero collected**, since a pass over an empty set is the exact defect that file exists to catch. The contradiction gate and the status-vocabulary checks are not separate steps, because they are not separate programs, but both are now named in their step titles and in the verdict block rather than being discoverable only by reading an import list. The divergence ran the other way too: CI scanned the Pages site for claim propagation and `run_checks` could not, so a pre-push run passed while the most public of the three surfaces went unscanned. `run_checks` takes `--bbio` now and says plainly when it is not given.

- **Trap [77](traps/reasoning/77-only-one-request-field-is-validated.md) gets a check in the doctor, taking Core coverage to 9 of 12 and total coverage to 19 of 97.** The entry names the probe as its own fix, so implementing it was reading the entry: send one deliberately misspelled parameter and see whether you get a 400. It runs **first**, because it decides whether a 200 from this lane carries any information about whether a parameter was read, and every check after it sends parameters. The CLEAN is paired and the pairing is the whole verdict: the invented field must be rejected **while the identical request without it returns 200**, or a wrong model name, an expired key or a server still loading reads as a strict server. That is the false-CLEAN shape this tool has emitted four times, and it now has a fixture that produces it and a test that refuses to credit it. Scoped narrowly and stated in `CLEAN_CONTRACT`: it rules out "your typo is silently accepted", never that a particular toggle took effect, which stays behavioural with traps 03 and 29. Of the remaining Core three, 35, 53 and 61, none is reachable by a request-shaped probe and [CORE.md](CORE.md) says so.

- **Two stack pages that mostly say what they do not have.** [HF transformers](stacks/hf-transformers.md) has seven entries and **not one of them was measured here on that stack**; six are @Hikari_07_jp's and one is TheTom's, and the two entries whose status lines say "reproduced here" were reproduced on a different build class, which the page states rather than letting the label imply otherwise. [SGLang](stacks/sglang.md) has **zero** entries and the page exists anyway, because "no page" and "no entries" read identically from outside and mean different things. Writing them surfaced a drift of exactly the kind the vocabulary check now catches: the stacks index still said no server had been started on SGLang for this registry, which stopped being true when it was brought up first-party, and [CONTRIBUTING](CONTRIBUTING.md#where-coverage-is-thin) was corrected at the time while the index was not. The count stays at zero until those results are published, because the count is of published entries.

- **Traps [91](traps/runtime/91-concurrency-nondeterminism-has-a-prompt-length-floor.md) to [97](traps/runtime/97-partial-offload-is-invisible-in-log-and-props.md): the determinism axis, plus the registry's first cross-architecture and co-tenancy coverage.** Same lane as 82 to 88: llama.cpp `b9878-2da668617` with `--jinja` against a Mistral-family Q8_0 GGUF of **unstated provenance** supplied by **Exile**, this time on two consumer GPUs of different architectures in one host. Same scoping rule as that batch: no capability claims, no benchmarks, no refusal or alignment probing, and every finding scoped either to that artifact or, where the mechanism is server-side, to the build. The one to read is [91](traps/runtime/91-concurrency-nondeterminism-has-a-prompt-length-floor.md), because its failure mode is a **false negative**: temperature-0 divergence under continuous batching needs concurrency of at least 2 **and** a prompt above roughly 220 tokens, and the smallest reproduction anyone would write is shorter than that. Pooled with `cache_prompt: false`, 108 to 136 token prompts diverged in 0 of 256 concurrent responses, 220-token prompts in 74 of 256, and 444 to 1900 token prompts in 88 of 512, against a concurrency-1 control of 0 of 512. The divergences are semantic and all correct, so a sampled eyeball passes and only a hash comparison catches it. Two separately queued candidates gave opposite first answers purely because one used a long prompt: the shared system prompt in the second was not special for being shared, it was special for being long.

- **Trap [93](traps/template/93-clock-in-system-prompt-is-inert-and-the-mitigation-is-inverted.md) corrects received advice, and the correction is that the usual remedy is the harmful move.** Measured against a freshly restarted server per arm: a per-turn clock at the head of the **system** prompt moved prefix reuse from 136 cached tokens to 135, because the template relocates the system block onto the last user turn ([trap 82](traps/template/82-system-prompt-relocates-to-last-user-turn.md)), so nothing placed there is in a prefix position. The same clock at the head of the **first user turn** took reuse from 474 tokens to 4 and prefill from 82 ms to 216 ms. So "keep the clock out of your system prompt" is a no-op on this template and "put volatile context in the first user message instead" is the single change that takes reuse from 77% to 0.6%. The surviving rule is positional rather than role-based. A second effect falls out of the same table: identical static text costs about 340 tokens of reuse per turn purely for arriving in the system role, 25% against 77%. **This advice has never appeared in this registry**; the entry corrects wisdom in circulation elsewhere, and no published entry here needed changing.

- **Trap [92](traps/runtime/92-prompt-cache-is-a-second-divergence-source.md) is a self-caught error, recorded because the mistake was ours.** A prefix-reuse A/B re-run in the reverse arm order against the same long-lived server process inverted its own conclusion: the same arm read 4 cached tokens in isolation and 655 with history, having inherited hits from prompts issued roughly a thousand requests earlier. Both runs were internally consistent and one was measuring the other's history. The isolation that works is a **server restart per arm**, asserted by `cached_tokens == 0` on the first request after it; `cache_prompt: false` is not a substitute, because it measures no reuse rather than clean reuse. Separately, the same entry establishes the cache as an independent divergence source visible at **concurrency 1**, tied to partial cache hits, which must be switched off before the batching effect in 91 can be characterised at all.

- **Trap [94](traps/runtime/94-temp0-reproducibility-is-architecture-dependent.md) is a regime, not a ranking, and the middle row is what keeps it honest.** One binary compiled for both architectures, one file, identical flags, two GPUs in one host. At 108 to 136 tokens both are deterministic. At 220 tokens **both** diverge, `sm_86` marginally worse (41 against 33 off-majority responses). At 444 to 1900 tokens `sm_120` diverged in 29 of 32 cells and `sm_86` in **zero** of 32. Confounds excluded and stated: memory pressure (repeated with 12610 MiB free, identical), context size, build skew (one `system_fingerprint` from `/props` on both lanes), prompt cache, and a busy neighbour. No kernel-level mechanism is claimed and no vendor or generation is ranked; what is established is that the axis exists and belongs in any reproducibility claim.

- **Trap [95](traps/runtime/95-two-gpu-co-tenancy-does-not-perturb-either-lane.md) is a negative that removes a standing caveat, and it names the case it does not cover.** Decode medians moved -0.4% and +0.3% under a busy neighbour, inside the sample spread, and divergence rates were identical in all 12 correctness cells. The prefill move on the larger card, -8.0%, is **n=6 with no repeat** and lands explicitly as a **lead, not a result**. Both lanes had headroom, so this does not test two models competing for one GPU's memory pool, which is the case people usually mean by eviction.

- **Traps [96](traps/memory/96-list-devices-reports-host-memory-as-device-free-memory.md) and [97](traps/runtime/97-partial-offload-is-invisible-in-log-and-props.md): two things this server will not tell you about itself.** 96 prints 43781 MiB free for a card with 292 MiB actually free and a printed total of 24575 MiB on the same line, because the free-memory query returns host `MemAvailable` under WSL2; the portable check is the self-contradiction, `free_mib <= total_mib`. 97 measures partial offload at 83.3, 3.8 and 2.7 tok/s for `-ngl` 999, 16 and 8, and finds **zero** log lines naming the split at default verbosity or from a foreground run with stderr captured, and no `/props` field for it either; VRAM is no proxy, since the `-ngl 8` lane still held 14078 MiB on a 7.3 GiB file. The refinement is that operators are not merely failing to notice partial offload: on this build there is nothing to notice.

- **Five deferred llama.cpp mining candidates adjudicated** in one place, here *(private evidence archived)*, including the two that turned out to be one effect with a length floor, and the reporting half of the unified-memory candidate moving from blocked-for-hardware to reproduced in an adjacent configuration. The cache-sizing half stays open, the VL reranker and SGLang candidates stay blocked, and the llama.cpp-tagged candidates outside this session's scope are recorded as neither confirmed nor refuted rather than swept up.

- **Routing, not new entries: four playbooks, four stack pages, and a Core tier.** At 40 entries a catalog was the right shape. At 90 the symptom table is the bottleneck rather than the science, because operators arrive with a job rather than a clean symptom. Nothing was added to the registry and nothing was renumbered; the existing entries were made findable. New: [playbooks/](playbooks/), four ordered checklists (publishing an A/B, thinking dying multi-turn, porting a harness to a new server, long context looking broken) where every step names the entry it guards against and the check to run. New: [stacks/](stacks/), one page per serving stack with the five entries that bite hardest there and the three checks to run first. New: [CORE.md](CORE.md), twelve load-bearing entries selected on evidence of what has cost people evenings rather than on which entries have the best data, with the rest explicitly Extended rather than lesser. The front page now routes on the job, and the symptom table keeps its premise and its place. private evidence archive *(private evidence archived)* is linked from the front page for the first time, as the three things it actually holds: did not reproduce, blocked or not testable, and specification only.

- **The doctor is named honestly: a thinking-stack preflight, not a minefield doctor.** Its 18 checks cluster on reasoning fields, templates, thinking control, tool parsing and ceilings, and it has nothing to say about kernel paths, toolchains, memory, MoE routing, harness confounds or long context. That is now stated on the front page, in [doctor/README.md](doctor/README.md) and in the tool's own docstring, so a clean run cannot be over-read. Its findings are also now ordered **Core tier first** within each verdict bucket, and every run prints which Core entries it implements, which it exercised, and which four (35, 53, 61, 77) it cannot check at all.

- **Traps [82](traps/template/82-system-prompt-relocates-to-last-user-turn.md) through [88](traps/runtime/88-cache-prompt-false-does-isolate-here.md): a fourth serving stack.** llama.cpp `b9878-2da668617` with `--jinja`, against a Mistral-family Q8_0 GGUF of **unstated provenance** supplied by **Exile** for coverage and doctor portability. The checkpoint is deliberately not characterised: no capability claims, no benchmarks, no refusal or alignment probing, and every finding is scoped either to that artifact or, where the mechanism is server-side, to the llama.cpp build. Five template traps, one server introspection trap, and one negative. The one to read is [84](traps/template/84-tool-roundtrip-then-user-turn-is-unrenderable.md): a completed tool round trip followed by a user turn cannot be rendered at all, and the HTTP 400 blames the template rather than the message list, so the operator debugs the wrong thing. [83](traps/template/83-template-carries-a-baked-default-system-prompt.md) is the one with the widest blast radius: a hard-coded default system prompt is injected whenever the request omits one, which means every no-system-prompt control arm ever run on this checkpoint was not a control.

- **Trap [88](traps/runtime/88-cache-prompt-false-does-isolate-here.md) is a negative, recorded with the same care as a positive.** `cache_prompt: false` **does** isolate a request from prior slot state on this build, which is a third data point that does **not** reproduce two prior stacks. It lands at measured here, raw not published, and with its build qualifier attached, because the whole value of a negative is the conditions under which it was obtained.

- **Traps 89 and 90, from [@drowzeys](https://github.com/drowzeys) (Keys)**, shared from his public notes rather than submitted, and credited by handle at his agreement. [89](traps/evaluation/89-hardlink-shard-pollution-invalidates-a-ladder.md): an in-place weight edit mutates the "stock" copy through a shared inode, so a quantisation ladder is measured against a baseline that moved. [90](traps/versioning/90-kernel-library-ships-cubins-for-one-arch-only.md): a kernel library ships cubins for one architecture only, and the six errors on the way there each look like a fixable config bug; **its check cannot be run on our hardware and stays inline, marked unverified, rather than going under `checks/` where the contract would imply we had exercised it.** Two more of his findings landed inside traps 62 and 79 rather than taking numbers.

- **Trap [33](traps/routing/33-moe-inference-topk-expansion-tax.md) promoted to reported by others + reproduced here**, on a quantised build. The finder's numbers are all bf16 under HF transformers; ours are NVFP4 on vLLM, which under our own different-quant-different-unit rule left the question open rather than settled. It survives at roughly the reported magnitude: monotone across k in {8, 16, 24, 32}, two scoring protocols, two independent passes each, with the pre-registered primary contrast at **-4.50 points** paired at n=600, discordant 37/10, exact McNemar **p = 9.8e-05**, and an independent replicate at -4.00 points, 37/13, p = 0.000936. The same run re-measured our own noise: all four same-k restart pairs landed inside the plus-or-minus 1.3 point band (largest 0.83), every raised-k contrast outside it. The choice-logprob arms, which are the finder's own protocol, came back at -3.17 and -3.67 against his reported -3.67. Every published figure was re-derived from the answer sheets before publication by a checker written separately from the analyser that produced them. Raw is **not** shipped: [MAINTAINING](MAINTAINING.md#shipping-raw-data-in-the-repo) reserves in-repo raw for calibration constants other entries cite, and applying that rule to our own result rather than making an exception for it is the point. The runnable scripts do ship. Writeup *(private evidence archived)*. **Second first-party confirmation of an external contributor's finding** in this registry, after trap [35](traps/evaluation/35-identical-weights-do-not-score-identically.md); the **Found by** line did not move in either case.

- **Traps 75 to 81: first Ollama coverage**, plus two findings that are not Ollama. Ollama was named in CONTRIBUTING as a stack with no entries at all and is now off that list. The one with the highest operator cost is [77](traps/reasoning/77-only-one-request-field-is-validated.md): exactly one request field is validated and every other one is accepted and dropped, so a harness ported from another server measures its whole thinking-off arm on a thinking lane and every request returns 200. [78](traps/tools/78-tool-choice-accepted-and-ignored.md) is the one to check today if you run agents: `tool_choice` is inert in both directions, so the standard way to gate a turn **fails open**. Entries: [75](traps/versioning/75-release-asset-renamed-pinned-url-404.md), [76](traps/runtime/76-device-rejection-log-line-is-not-fatal.md), [77](traps/reasoning/77-only-one-request-field-is-validated.md), [78](traps/tools/78-tool-choice-accepted-and-ignored.md), [79](traps/memory/79-out-of-range-context-request-accepted.md), [80](traps/runtime/80-reasoning-parser-batches-sse-deltas.md) (a reasoning parser batching the SSE stream, which cost us a published speculative-decoding figure that reversed sign from +12.6% to -32.2% when re-measured), and [81](traps/memory/81-stopped-container-has-not-released-memory.md).

- **Two Ollama findings landed inside existing entries**: a third reasoning field name, split by route, with `reasoning_content` on none of them ([01](traps/reasoning/01-reasoning-field-two-names.md)); and the injection mirror of the in-text thinking toggle, where the template appends the marker to the user's last message and it leaks into the scored answer ([66](traps/template/66-in-text-thinking-toggle-mutates-user-text.md#the-mirror-case-injection-on-ollama)).

- **R2-39 settled on the stack it was scoped to.** Refuted as stated: empty content tracks tools alone, in both thinking states, and every empty response carried a tool call. Not a defect, a harness reading `content` and ignoring `tool_calls`. Also recorded: SGLang is not infeasible *(private evidence archived)* on aarch64 GB10 CUDA 13, which is the opposite of the expected result and is why the note exists.

- **Traps 63 to 74: the NVIDIA Nemotron 3 family**, three checkpoints on GB10-class nodes across vLLM 0.20.0 and 0.25.1, including this registry's first multimodal lane. The one to read is [63](traps/reasoning/63-reasoning-round-trip-one-correct-shape.md): the history-preservation gate on this family is called `truncate_history_thinking` and **`true` means discard**, which is the opposite polarity to the `preserve_thinking` this registry already documents, so a pipeline standardised on the known name silently does nothing. The field name compounds it: the template source reads `reasoning_content`, but the server drops that key before rendering and maps its own `reasoning` instead, so reading the template produces the wrong fix with high confidence. Entries: [63](traps/reasoning/63-reasoning-round-trip-one-correct-shape.md), [64](traps/reasoning/64-answer-lands-in-reasoning-on-toggle-conflict.md), [65](traps/reasoning/65-parser-only-rescue-kwarg.md), [66](traps/template/66-in-text-thinking-toggle-mutates-user-text.md), [67](traps/template/67-history-rendered-as-object-repr.md), [68](traps/template/68-multimodal-part-order-discarded.md), [69](traps/template/69-minor-template-defects.md), [70](traps/runtime/70-in-repo-parser-not-bundled.md), [71](traps/runtime/71-mtp-config-key-and-draft-count.md), [72](traps/runtime/72-media-fetch-errors-are-5xx.md), [73](traps/evaluation/73-multimodal-token-cost-not-attributable.md), [74](traps/evaluation/74-non-speech-audio-fabricated-captions.md).

- **Eight more Nemotron findings landed inside existing entries rather than as new numbers**, which is the deduplication outcome CONTRIBUTING describes and the one that keeps the registry from fragmenting: a measured empty-content floor plus the demonstration that no single floor is safe to copy ([12](traps/evaluation/12-empty-content-at-token-ceiling.md), pointer in [22](traps/evaluation/22-family-card-budget-floors-differ-by-size.md)), two quant-label instances failing in opposite directions plus the labelling pattern itself ([10](traps/quantization/10-quant-label-is-not-the-kernel-path.md)), host-side rather than CUDA memory pressure ([13](traps/memory/13-utilization-fraction-on-unified-memory.md)), an inverted generation-config instance ([21](traps/versioning/21-no-generation-config-server-defaults-win.md)), a family whose card-versus-config answer differs per member ([17](traps/evaluation/17-per-arm-recommended-sampling-confound.md)), the parser-less default ([02](traps/template/02-orphaned-think-close-tag.md)), three read-but-undocumented kwargs against one documented ([07](traps/reasoning/07-reasoning-effort-silently-ignored.md)), and a third route to an empty `content` ([23](traps/reasoning/23-streaming-answer-lands-in-reasoning-channel.md)).

- **R2-29 unblocked and settled**: tool calls as raw text on Nemotron NVFP4 is refuted as worded and reframed *(private evidence archived)*. The leaked format is nested XML, not JSON, and on vLLM a tools request without the parser flags is rejected with HTTP 400 rather than degraded, so the plain claim is unreachable there.

- **Traps 56 to 62: first coverage of a DeepSeek-V4-Flash serving path**, measured at request level only against a live two-node lane on 2026-07-28. Statuses are split rather than uniform, because the evidence is: the four structural findings are **reproduced here** and name the public source file a stranger reads to check them, while the two behavioural ones (the cold-versus-cached divergence, the depth curve) are **measured here, raw not published** and say so. Entries: [56](traps/template/56-checkpoint-ships-no-chat-template.md), [57](traps/reasoning/57-thinking-kwarg-truthiness-coercion.md), [58](traps/reasoning/58-reasoning-effort-injects-hidden-preamble.md), [59](traps/reasoning/59-reasoning-roundtrip-confabulation.md), [60](traps/runtime/60-cold-prefill-and-cache-hit-disagree.md), [61](traps/evaluation/61-advertised-window-fails-silently.md), [62](traps/runtime/62-spec-decode-garble-under-wrong-drafter-config.md), plus a [model page](models/deepseek-v4-flash.md) and a pre-registered but unrun experiment *(private evidence archived)*. Entry 61 was **renamed at merge**: it collided on a title with trap 55 from the external block, the two are distinct material, and ours was the one renamed because the framing was the contributor's first. They cross-link.

- **Traps 43 to 55: the registry's first large external contribution**, from [@TheTom](https://github.com/TheTom), who maintains the offlabel operator guide. Thirteen entries land at **contributor-measured, conditions as reported**: he measured every one on his own hardware and stated the conditions, and we have not reproduced them here. He originally marked them "reproduced here", which was **our documentation bug rather than his error**: CONTRIBUTING then defined that label as "you ran it and can link or produce the raw", which he satisfied exactly. The [status vocabulary](CONTRIBUTING.md#status-vocabulary) now says what we meant by it. Of the fifteen in his PR, one more is **folded rather than held**: his 44 lands as an amendment inside traps [12](traps/evaluation/12-empty-content-at-token-ceiling.md) and [22](traps/evaluation/22-family-card-budget-floors-differ-by-size.md), at his own suggestion and credited in both, supplying the reason a budget floor has to be a distribution rather than a number. Exactly **one entry is held**, his 56, pending the with-and-without chunked-prefill pair its status promises and never states. His eight check scripts are in separate review against the check contract, so the entries land with their inline assertions intact and their `Runnable:` pointers removed; every stripped line is recorded verbatim and goes back unchanged when the scripts land. **Numbering is provisional and was assigned at merge**, because five staged sets competed for the same range. His block kept its internal ordering and its **base**, so 43 is still 43. It did **not** keep its numbers: one entry folded and one was held, so everything above 43 slid down one place against the numbers published in the PR, and twelve entries moved. This line originally claimed no entry of his moved, which was wrong; the [PR-to-main map](MAINTAINING.md#the-pr-to-main-number-map) is published so a bookmarked number can be resolved. See [MAINTAINING.md](MAINTAINING.md#numbering-in-this-merge). Entries: [43](traps/template/43-tool-args-string-not-mapping.md), [44](traps/quantization/44-fp4-dequant-scale-swizzle-layout.md), [45](traps/quantization/45-fa-all-quants-cpu-fallback.md), [46](traps/versioning/46-stale-build-missing-arch-kernel.md), [47](traps/runtime/47-prefix-caching-autodisabled-hybrid.md), [48](traps/routing/48-dual-stack-mdns-latency-tax.md), [49](traps/evaluation/49-prompt-not-tokenized-to-target.md), [50](traps/evaluation/50-hidden-state-dump-convention.md), [51](traps/quantization/51-single-backend-nan-fused-path.md), [52](traps/evaluation/52-speed-measured-on-a-broken-config.md), [53](traps/runtime/53-config-edit-never-took-effect.md), [54](traps/evaluation/54-run-order-and-warm-cache-artifacts.md), [55](traps/evaluation/55-supported-context-is-not-trained-context.md).

- [minefield-doctor](doctor/) hardened after two independent adversarial
  audits both ranked it their second finding: the tool could report CHECKED
  AND CLEAN for conditions it had not verified, against its own documented
  contract that anything uncheckable goes to COULD NOT CHECK. Every `ok()`
  call was audited. **Eight false-clean classes were converted**, six of them
  found during the audit rather than named in it: bogus-kwarg acceptance with
  no readable template; a non-200 kwarg probe credited as server strictness
  with no no-kwarg control; a rejection that came from `reasoning_effort`
  rather than from unknown-kwarg strictness; thinking-on returning no
  reasoning field and no think tags; a thinking toggle map in which no arm
  fires; an orphan-tag check reported clean across arms that never returned;
  empty content that did **not** hit the cap; and sampling defaults called
  "matching" a shipped `generation_config` when the two sides declared no keys
  in common. A fourth output bucket, **INCONCLUSIVE**, now separates "the
  probe ran but several materially different states produce this result" from
  "the probe could not run", matching the `UNKNOWN` level
  [checks/preflight_template.py](checks/preflight_template.py) already uses.
- Doctor: `--hf-revision`. `--hf-repo` always read `resolve/main`, so an
  operator serving a pinned revision was compared against today's mutable main
  and told they had drift. The revision is now resolved through the hub API to
  an immutable commit sha, that sha is printed in every config finding, and an
  unresolvable ref is reported as INCONCLUSIVE rather than silently used.
- Doctor: the tool probe no longer over-diagnoses. It forces a call with
  `tool_choice` where the server supports it, which separates
  `MODEL_ELECTS_NOT_TO_CALL` and `TOOL_CALLING_UNAVAILABLE` from
  `TOOL_MARKUP_NOT_PARSED`. Where `tool_choice` is unsupported the ambiguity
  cannot be removed, so the verdict is INCONCLUSIVE, printed with
  **CONFIDENCE: LOW** and all six candidate states listed, instead of the
  PROBLEM the old code asserted.
- Doctor: honest coverage. The root README's "checks most of this registry"
  is corrected to **17 of 42**, and every run now prints
  `implemented N/42 | executed on this stack N | clean N | problems N |
  inconclusive N | not implemented N` plus the caveats that make even 17 an
  overstatement: 25 shares trap 04's heuristic, 16 and 22 are annotations on
  the trap-12 finding, 10/17/21 need `--hf-repo`, and 04/20/25 need a render
  path.
- Doctor: committed regression suite. `doctor/tests/fixture_server.py` is a
  declared-behaviour fixture lane plus a fixture hub;
  `doctor/tests/test_doctor_verdicts.py` asserts the verdict for every
  scenario, pairs each defect with a control lane that differs only in the
  flag under test, and enforces two structural invariants: a CLEAN cannot be
  emitted without at least one assertion that held, and a not-clean verdict
  cannot be emitted without at least one that failed. `--json` now carries
  those assertions verbatim, not only prose. 31 tests, plus the two existing
  suites, all stdlib-only and contacting no network.
- Doctor and [checks/preflight_template.py](checks/preflight_template.py):
  landed the previously staged fixes. vLLM render path
  (`/v1/chat/completions/render` plus `/detokenize`, falling back to
  `/tokenize`), so traps 04, 20 and 25 are no longer skipped on every vLLM
  lane; multimodal probes (surface, usage attribution, content-part ordering,
  media error classification, with audio and video declared uncovered);
  quantisation read from `hf_quant_config.json` when `config.json` is silent,
  so a ModelOpt NVFP4 checkpoint is no longer reported as unquantized; and
  four kwarg-enumeration false-positive classes removed (Jinja tests, filters,
  macro parameters, namespace keyword arguments) while the self-defaulting
  idiom that had been suppressing real kwargs is recovered.
- Trap [35](traps/evaluation/35-identical-weights-do-not-score-identically.md)
  promoted from **reported by others** to **reproduced here**, and generalised.
  [@Hikari_07_jp](https://github.com/hikarioyama/qwen36-a6b) remains the
  originating report (98.7% cross-machine agreement, bf16 under HF
  transformers). First-party measurement on a different build class,
  Qwen3.6-35B-A3B NVFP4 under vLLM nightly `a346d589` on two GB10 nodes:
  pooled 3513/3600 = **97.58%** item agreement across six pairings of four
  identical-configuration runs, MMLU n=600 greedy. The generalisation is that
  **two machines are not required**: the cross-machine pairs (97.17%, 97.83%,
  98.33%) straddle the within-process pair (97.33%), so the disagreement lives
  inside a single server process and same-machine serial execution does not buy
  determinism. Speculative decoding ruled out as the cause (97.33% to 98.17%
  with overlapping intervals). Raw, serial scorer and an independent
  re-derivation script published in
  private evidence archive *(private evidence archived)*;
  write-up in
  private evidence archive *(private evidence archived)*.
  Calibration adopted: an MMLU-style paired delta below about **1.3 points at
  n=600** is not distinguishable from a re-run on that stack. The band is an
  accuracy delta over four-way multiple-choice items and does **not** transfer
  to binary-outcome results such as firing-rate counts.
- Trap
  [42](traps/evaluation/42-single-turn-harness-scores-tool-calls-as-wrong.md):
  a single-turn eval harness scores tool-call exits as wrong answers.
  Found by [@apollo-mg](https://github.com/TheTom/offlabel/pull/10#issuecomment-5093534067)
  and measured at n=492 on Laguna S 2.1 UD-Q2_K_XL under llama.cpp on 4x
  Tesla P100: pooled pass@1 71.95% against his own 90.85% baseline, a drop
  of 18.90 points, with WRONG moving 30 to 31 and accuracy conditional on
  attempting at 354/386 = 91.71%. Lands as **reported by others** with
  **raw published** (12.7 KB tarball: verbatim system prompt, tool schemas,
  per-sample buckets and token counts for all 164x3, run and driver logs).
  The depth-side half of the same exit-path mechanism was measured here
  independently on NVFP4 under vLLM 0.25.1 on GB10.
- The trap carries an explicit open question rather than a settled claim:
  the termination benefit (no-extractable 11 to 0, cap-hits 12 to 1) is
  untested with tool output fed back, and both parties recorded opposing
  predictions before the discriminating arm runs. Cite it as measured
  under schema-presence-only.
- Nine traps ([33](traps/routing/33-moe-inference-topk-expansion-tax.md)
  through
  [41](traps/runtime/41-static-batching-buys-power-not-throughput.md))
  mined from [@Hikari_07_jp](https://github.com/hikarioyama/qwen36-a6b)'s
  public research log on raising a pretrained MoE's inference top-k from 8
  to 32, offered by him for this purpose and credited by handle. All nine
  land as **reported by others**; three of them were re-scored here from the
  per-item JSON he publishes, and the recomputations match his stated
  p-values.
- New category [traps/routing/](traps/routing/) for MoE expert routing and
  activation config. Trap 33 did not fit quantization (nothing is
  quantized) or runtime (it is a model-config knob, not a stack property),
  and filing it under either would have hidden it from the people who need
  it. As MoE serving knobs proliferate, this is where they go.
- Trap [33](traps/routing/33-moe-inference-topk-expansion-tax.md) is the
  headline: raising a MoE's active-expert count costs accuracy **before any
  training**, with no error and no warning, because the selected gate scores
  are renormalized and the extra experts dilute rather than add. Selection
  is intact and the nesting is exact. Measured monotone in k on two
  benchmarks (MMLU 84.33 to 80.67, GSM8K 89.33 to 86.50, k=8 to k=32,
  n=600 paired, both significant), and repaid with zero training by scaling
  the tail ranks back down.
- The other eight are measurement traps that made real numbers wrong:
  [34](traps/evaluation/34-baseline-you-degraded-yourself.md) a baseline you
  degraded yourself (same arm, same items: a significant +6.10 pt win
  against the handicapped reference, no effect against the shipped one),
  [35](traps/evaluation/35-identical-weights-do-not-score-identically.md)
  identical weights agreeing on only 98.7% of items across machines,
  [36](traps/evaluation/36-token-cap-is-an-arm-level-handicap.md) token caps
  binding at 33.4% of items for one arm and 0.0% for another,
  [37](traps/evaluation/37-uniform-zero-is-a-harness-verdict.md) three
  distinct all-arms-zero results that were all harness faults, one of them
  reporting `infra_error_n=0`,
  [38](traps/template/38-template-owns-the-opening-think-tag.md) the opening
  think tag that the template supplies and the model never writes,
  [39](traps/runtime/39-device-map-auto-offloads-and-returns-garbage.md)
  `device_map="auto"` spilling onto an excluded device and returning
  gibberish,
  [40](traps/evaluation/40-ngram-decontamination-false-positives.md) a
  contamination screen removing 31.7% of a corpus on the strength of one
  boilerplate n-gram, and
  [41](traps/runtime/41-static-batching-buys-power-not-throughput.md) static
  batching that raised GPU utilization to 100% and throughput not at all.
- Verification queue recorded in
  private evidence archive *(private evidence archived)*: trap 33 is
  the first candidate for a **reproduced here** upgrade, since we have a
  Qwen 3.6 35B-A3B NVFP4 lane and his measurements are all bf16 on HF
  transformers.

## 2026-07-27

- [Doctor](doctor/) portability notes from its first mlx_lm field run: 6 of
  9 check families port cleanly with no misfires; the two gaps (stack
  identification, and history-assembly checks lacking a render path on
  stacks without a template endpoint) degrade to explicit COULD NOT CHECK
  rather than wrong output. A `--template-file` argument is recorded as a
  tracked enhancement so the history-assembly checks can run from the
  `chat_template.jinja` that ships next to local weights.
- Trap [32](traps/runtime/32-mlx-server-max-tokens-is-a-default-not-a-cap.md)
  landed, reproduced here: mlx_lm's server `--max-tokens` launch flag is a
  per-request default, not a ceiling. A client sending a larger
  `max_tokens` runs straight past it (measured 1600 through a 1024 flag,
  167 s on a lane whose normal replies take 1 to 2 s), with no warning and
  nothing in the response distinguishing clamped from obeyed. Behavioral on
  mlx-lm 0.31.3; source-confirmed at that release and current main, where
  the flag's own help text calls it a default. Combined with trap
  [29](traps/reasoning/29-server-reasoning-off-is-not-an-off-switch.md) on
  the same stack, mlx_lm has no server-side gate a client cannot exceed by
  asking.
- MLX coverage becomes real: a read-only characterization pass on a stock
  mlx_lm lane (prism-ml Ternary-Bonsai-27B-mlx-2bit, Apple silicon) lands
  MLX-scoped sections in five entries. Trap
  [01](traps/reasoning/01-reasoning-field-two-names.md): `reasoning` is the
  one live field name on mlx_lm (non-streaming and streaming), plus two MLX
  wrinkles: empty channels are ABSENT keys (a thinking cap-hit has no
  `content` key at all, so `msg["content"]` raises KeyError), and every
  streaming delta carries `role="assistant"`. Traps
  [03](traps/reasoning/03-enable-thinking-default-drift.md) and
  [29](traps/reasoning/29-server-reasoning-off-is-not-an-off-switch.md):
  `--chat-template-args` is mlx_lm's spelling of the
  server-supplies-the-kwarg arm, and it is a per-request default, not a
  gate (second stack for 29). Trap
  [07](traps/reasoning/07-reasoning-effort-silently-ignored.md): third
  stack, with a wider acceptance surface: even invented TOP-LEVEL body keys
  return 200, so a typoed parameter is a silent behavior change. Trap
  [12](traps/evaluation/12-empty-content-at-token-ceiling.md): reproduced,
  with the absent-key flavor of the signature. Traps
  [20](traps/reasoning/20-reasoning-write-field-name-diverges.md) and
  [04](traps/template/04-history-reasoning-stripping.md): the server emits
  `reasoning` while the shipped template only reads back
  `reasoning_content`, confirmed behaviorally with a marker round-trip;
  naive replay silently strips all prior reasoning on this lane. Per-model
  and per-stack index rows added for mlx_lm.
- New private evidence archive *(private evidence archived)* area: verification notes on mined candidates that
  did not (or could not) promote to entries, so negatives and blocked tests
  are recorded instead of lost. First three notes, from a hardware
  verification pass over the round-2 queue: R2-39 (thinking plus tools
  yields empty output, Ollama-reported) did not reproduce on vLLM across a
  2x2 kwarg-by-tools matrix on two lanes, scoping the candidate to Ollama;
  R2-31 (DeepSeek V4 system-message quality cliff) did not reproduce at
  small n on the production lane, with an identical system-independent miss
  in all three arms; and R2-27/R2-23/R2-10/R2-29 are recorded as not
  testable on current lanes with exactly what each test needs.
- Trap [06](traps/reasoning/06-identity-sentence-eviction.md) status
  resolved: the promised independent test on a second stack is in, and the
  prefix-key mechanism did not reproduce there (identity as literal first
  line fired 0/40 at the critical cell). A position-generic tail effect was
  found instead: roughly 29 tokens of any token-band-matched text appended
  at the END of the system prompt reopens the gate on both tested builds
  (hybrid and NVFP4, in-run interleaved controls, every suffix vs bare
  p <= 0.025; identity vs matched fillers NS). Entry now scopes both
  results by stack, and the check and fix cover both ends of the prompt.
  Full data and drivers: laguna-s21-lab `identity-prefix/`.
- Trap [22](traps/evaluation/22-family-card-budget-floors-differ-by-size.md)
  gains the production-lane replication (28-row ceiling audit, three
  lanes, n=2 to 3 per cell): the budget floor is a distribution, not a
  number. The 27B produced 26K to 61K reasoning chars on the identical
  prompt, so even a 16384 ceiling fails 1 in 3; every capped tail was
  honest truncation, not degeneration. A no-thinking control completes
  everywhere in 1.5K to 5K tokens, tying the floor to
  [trap 29](traps/reasoning/29-server-reasoning-off-is-not-an-off-switch.md)'s
  client-kwarg re-enable path.
- Trap [31](traps/evaluation/31-leftover-oracle-reranker.md) landed,
  reproduced here on one frozen suite: a leftover oracle re-ranker (a
  temp-directory debugging script that boosts candidates by expected id,
  or looks them up by the answer's file name stem) turns a failing
  retrieval eval into a passing one, and the inflated number outlives the
  script. Arms were reconstructed mechanisms run in one labelled harness
  next to the honest engine, not recovered original code. Ships the two
  detection fingerprints (top-1 equals top-3 exactly for expected-id
  boosting; saturation at exactly 1.0 for answer-derived lookups) and a
  copyable no-oracle negative control that fails the run when injected
  answer metadata changes a ranking.
- Trap [30](traps/template/30-default-system-message-silently-replaced.md)
  landed, reproduced here (structural, read from the shipped chat template
  of the serving checkpoint pair): the template's built-in default system
  message is used only when the caller sends no system message at all, and
  any caller system message replaces it wholesale. Consequences: every
  with-system-prompt condition is confounded with default-identity-absent
  by construction, and "no system message", "empty system message", and
  "any system message" are three distinct rendered prompts. Found while
  designing the identity-prefix study, before any cell ran.
- Cross-family measurements spliced into three existing entries (staged by
  the standardized probe sweep, landed after review): trap
  [04](traps/template/04-history-reasoning-stripping.md) gains the Qwen 3.6
  template confirmation (same stripping machinery, different rendering, no
  behavioral collapse) and the version-dependent-fix warning (Qwen 3.5
  reads no `preserve_thinking`); trap
  [07](traps/reasoning/07-reasoning-effort-silently-ignored.md) upgraded to
  reproduced-here on two Qwen models on llama.cpp, plus the
  bogus-kwarg-accepted-with-200 finding; trap
  [03](traps/reasoning/03-enable-thinking-default-drift.md) gains the
  four-lane absent-kwarg landing map.
- [minefield-doctor](doctor/) shipped: a single stdlib-only file that
  diagnoses any OpenAI-compatible endpoint against the registry.
  Read-only and bounded (at most 8 small temperature-0 completions),
  three-section output (PROBLEMS / CHECKED AND CLEAN / COULD NOT CHECK),
  every finding linked to its trap, and a `--report` flag that emits a
  paste-ready "I hit a trap" block. Acceptance-tested on five lanes
  across llama.cpp, vLLM, and MLX, where it independently rediscovered
  traps 21, 29, 07, and the 22-class cap behavior already measured there.
- Trap [29](traps/reasoning/29-server-reasoning-off-is-not-an-off-switch.md)
  landed, reproduced here: a server-side reasoning-off flag is a default,
  not a gate; any client kwarg re-enables thinking and blows non-thinking
  token budgets (15K to 61K chars of reasoning measured through an 8192
  cap).
- Verification round on our fleet: traps
  [26](traps/tools/26-tool-call-inside-unclosed-think.md) and
  [24](traps/template/24-official-template-breaks-cpp-jinja.md) gain dated
  not-reproduced-on-current-build notes (30/30 forced-tool turns clean with
  thinking engaged on llama.cpp b9066/b9193; full tool schema rendered by
  the C++ engine despite `|items` in the template), and the per-model index
  gains a clean-preflights table starting with Ternary-Bonsai-27B on MLX.
  Negative results are recorded, not dropped.
- Traps [21](traps/versioning/21-no-generation-config-server-defaults-win.md)
  and [22](traps/evaluation/22-family-card-budget-floors-differ-by-size.md),
  reproduced here on our llama.cpp lanes: no generation_config.json means
  the server's built-in sampling silently becomes "the model's settings"
  (five parameters diverged from the card on Qwen3.5-9B, matched exactly on
  the Qwen3.6-27B control), and the thinking budget floor differs by size
  within one family (9B converts at 8192, 27B needs 16384 on the same
  byte-identical task).
- Six new reported-by-others traps mined from upstream trackers and
  community template work, every linked source read and verified before
  writing (two candidates were dropped when their GitHub issues turned out
  to be resolved as user error):
  [23](traps/reasoning/23-streaming-answer-lands-in-reasoning-channel.md)
  streaming answer in the reasoning channel,
  [24](traps/template/24-official-template-breaks-cpp-jinja.md) official
  templates break C++ Jinja engines,
  [25](traps/template/25-empty-think-blocks-poison-prefix-cache.md) empty
  think blocks poison prefix cache,
  [26](traps/tools/26-tool-call-inside-unclosed-think.md) tool call inside
  unclosed think,
  [27](traps/quantization/27-nvfp4-accuracy-cliff-config-misses.md) NVFP4
  accuracy cliffs from config misses,
  [28](traps/runtime/28-mtp-fails-only-under-concurrency-or-temperature.md)
  MTP fails only under concurrency or temperature. Trap 19 gains the
  vLLM parser-pair face. Hall of fame gains an upstream-reports table.
- New trap [20](traps/reasoning/20-reasoning-write-field-name-diverges.md):
  the reasoning write field is runtime-specific. Found by @Defilan while
  replicating trap 04 on llama.cpp: only `reasoning_content` reaches the
  llama.cpp template, `reasoning` is silently dropped and renders
  byte-identical to the stripped arm, while vLLM passes `reasoning` through.
  Trap 04's fix section now names the correct field per runtime, and its
  stacks section carries the llama.cpp rendering replication.
- Contribution overhaul: "I hit a trap" issue form (four plain questions,
  maintainer writes the entry), [MAINTAINING.md](MAINTAINING.md) promotion
  workflow and status conventions, per-model index at
  [models/README.md](models/README.md), finder named at the top of every
  entry, README reframed around the reader who just lost an evening.
- Expanded beyond the founding stacks: twelve new traps (08 through 19)
  covering runtime toolchains, container images, quantization kernel paths,
  unified memory, speculative decoding, eval harnesses, versioning, and
  tool calling. Category directories, per-entry statuses,
  [HALL_OF_FAME.md](HALL_OF_FAME.md).
- Date normalization: found-dates re-anchored to shipping commits.
- Launched with seven traps (reasoning fields, templates, thinking control,
  scorer normalization) and `checks/preflight_template.py`.

## 2026-10-15 - older notes moved from the README

The README's "Recently added" list, July to October 2026, moved here unchanged.

- 2026-10-15: **traps [165](traps/reasoning/165-thinking-off-for-agent-speed-costs-reasoning.md) and [166](traps/reasoning/166-per-call-thinking-switch-splits-prefix-cache.md)** - thinking off as an agent speed fix keeps tool steps (14/15) and loses in-agent reasoning (8/24 vs 24/24), while thinking every step made a real stretch 258 s against 53 s for thinking only after the user speaks (**measured here, raw not published**); each thinking setting or effort level is its own prefix-cache entry, cold on first use even at identical `prompt_tokens` (**reproduced here**). Registry 164→166.
- 2026-10-15: **trap [164](traps/reasoning/164-thinking-budget-cut-hides-the-answer.md)** - a thinking-token budget that actually cuts the reasoning hides the answer and runs to `max_tokens` (0/6 answers capped vs 3/3 uncapped on a DeepSeek-V4.1 vLLM lane; **reproduced here**). Registry 163→164.
- 2026-09-02: **traps [136](traps/evaluation/136-pipeline-reports-consumer-status-not-producer-failure.md) and [137](traps/evaluation/137-kernel-selector-return-is-not-process-exit-status.md)** - preserve the producer's pipeline status and distinguish native-extension dispatch selectors from process exit codes (**contributor-measured, conditions as reported**); the agentic research playbook gains implementation-path proof gates. Registry 135→137.
- 2026-08-25: **trap [135](traps/evaluation/135-concurrent-http-clients-are-not-concurrent-model-execution.md) + Trap [134](traps/evaluation/134-link-up-is-not-path-proof-for-the-interface-under-test.md) controlled TRANSPORT addendum** - concurrent HTTP clients are not concurrent model execution (**measured here, raw not published**); Trap 134 gains the positive holds+path-proof TRANSPORT corroboration; offline `concurrency_execution_proof_preflight`. Registry 134→135. Mining note *(private evidence archived)*.
- 2026-07-28: **first published SGLang evidence surfaces**, contributor-measured by [@newageinvestments25-byte](https://github.com/newageinvestments25-byte) on a DGX Spark. A pinned Nemotron NVFP4 control generated first; Laguna S 2.1 loaded its compressed-tensors NVFP4 MoE path and generated a correct first token, refuting Q7 under its pre-registered generation criterion without claiming healthy long-form output. Two 14-request doctor runs confirmed Q8 portability and reproduced SGLang instances inside traps [02](traps/template/02-orphaned-think-close-tag.md), [12](traps/evaluation/12-empty-content-at-token-ceiling.md) and [77](traps/reasoning/77-only-one-request-field-is-validated.md). The same run found and regression-tested a doctor fix: SGLang identifies itself in `/v1/models`, not `/version`. Conditions and bounded disposition *(private evidence archived)*.
- 2026-07-28: **traps [91](traps/runtime/91-concurrency-nondeterminism-has-a-prompt-length-floor.md) through [97](traps/runtime/97-partial-offload-is-invisible-in-log-and-props.md): the determinism axis, and the registry's first cross-architecture and co-tenancy coverage**, on the same llama.cpp lane as 82 to 88. The one to read is [91](traps/runtime/91-concurrency-nondeterminism-has-a-prompt-length-floor.md), because its failure mode is a **false negative**: temperature-0 divergence under concurrency needs a prompt above roughly 220 tokens, and the natural minimal reproduction is shorter than that, so the check passes and the lane is not deterministic. [93](traps/template/93-clock-in-system-prompt-is-inert-and-the-mitigation-is-inverted.md) is the one that corrects widely repeated advice: on a template that relocates the system block, a clock at the head of the system prompt is inert (136 cached tokens against 135), and moving it into the first user message, which is the usual remedy, is the single change that takes reuse from 77% to 0.6%. [94](traps/runtime/94-temp0-reproducibility-is-architecture-dependent.md) is a regime and not a ranking: `sm_86` and `sm_120` both diverge at 220 tokens, and only `sm_120` still diverges at 444. [95](traps/runtime/95-two-gpu-co-tenancy-does-not-perturb-either-lane.md) is a **negative** that removes a standing caveat, and it states the case it does not cover. [92](traps/runtime/92-prompt-cache-is-a-second-divergence-source.md) is a self-caught error: prompt-cache state survived across separate invocations against one process and inverted one of our own results before we found it.
- 2026-07-28: **traps [82](traps/template/82-system-prompt-relocates-to-last-user-turn.md) through [88](traps/runtime/88-cache-prompt-false-does-isolate-here.md): a fourth serving stack**, llama.cpp with `--jinja` against a Mistral-family Q8_0 GGUF of unstated provenance supplied by **Exile**. The checkpoint is deliberately not characterised and nothing here generalises to any named model. Headline: an agent loop of user, tool call, tool result, user is **unrenderable** and the 400 blames the template rather than your message list; and the template carries a hard-coded default system prompt injected whenever you omit one, so a no-system-prompt control arm **is not a control**. Also a negative worth as much as the positives: [88](traps/runtime/88-cache-prompt-false-does-isolate-here.md) finds `cache_prompt: false` DOES isolate on this build, a third data point that does not reproduce two prior stacks, and it lands with its build qualifier attached.
- 2026-07-28: traps [89](traps/evaluation/89-hardlink-shard-pollution-invalidates-a-ladder.md) and [90](traps/versioning/90-kernel-library-ships-cubins-for-one-arch-only.md), from [@drowzeys](https://github.com/drowzeys) (Keys), shared from his public notes. An in-place weight edit that mutates the stock copy through a shared inode, so every comparison against it is quietly wrong; and a kernel library shipping cubins for one architecture only, behind six errors that each look like a fixable config bug. Two further findings of his landed inside traps [62](traps/runtime/62-spec-decode-garble-under-wrong-drafter-config.md) and [79](traps/memory/79-out-of-range-context-request-accepted.md) rather than taking numbers.
- 2026-07-28: trap [33](traps/routing/33-moe-inference-topk-expansion-tax.md) **promoted to reported by others + reproduced here.** The top-k expansion tax was landed from a research log whose every number is bf16 under HF transformers; it reproduces on our own **NVFP4** build, where under this registry's own rule a different quantisation is a different unit under test and the question was genuinely open. Monotone across four values of k, in two scoring protocols, on two independent passes each: k=8 to k=32 is **-4.50 points** at n=600 paired, discordant 37 against 10, exact McNemar **p = 9.8e-05**, with the independent replicate at -4.00 and p = 0.000936. Method, both protocols and the runnable scripts *(private evidence archived)*. **This is the second time a first-party run has confirmed an external contributor's finding here**, and as with the first, [@Hikari_07_jp](https://github.com/hikarioyama/qwen36-a6b) keeps the **Found by** line.
- 2026-07-28: **traps [75](traps/versioning/75-release-asset-renamed-pinned-url-404.md) through [81](traps/memory/81-stopped-container-has-not-released-memory.md): first Ollama coverage**, which [CONTRIBUTING](CONTRIBUTING.md#where-coverage-is-thin) had listed as a stack with no entries at all. The one with the highest operator cost is [77](traps/reasoning/77-only-one-request-field-is-validated.md): exactly one request field is validated, so a harness ported from another server sends `enable_thinking: false`, gets HTTP 200, and measures its entire thinking-off arm on a thinking lane. Also [78](traps/tools/78-tool-choice-accepted-and-ignored.md), where `tool_choice` is inert in both directions and therefore **fails open** on the standard way an agent framework gates a turn. Two further findings landed inside existing entries: a third reasoning field name split by route ([01](traps/reasoning/01-reasoning-field-two-names.md)) and the injection mirror of the in-text toggle ([66](traps/template/66-in-text-thinking-toggle-mutates-user-text.md#the-mirror-case-injection-on-ollama)). The same pass settled R2-39 on the stack it was scoped to, and established that SGLang is not infeasible *(private evidence archived)* on this hardware class.
- 2026-07-28: **traps [63](traps/reasoning/63-reasoning-round-trip-one-correct-shape.md) through [74](traps/evaluation/74-non-speech-audio-fabricated-captions.md): the NVIDIA Nemotron 3 family**, three checkpoints including this registry's first multimodal lane, characterised across three sessions and merged. Headline: the reasoning round trip has exactly **one correct shape out of four**, because the preservation gate is named `truncate_history_thinking` and **true means discard**, the opposite polarity to the name this registry already documents, so a pipeline standardised on the other one silently no-ops. Also: a template that scans user text for `/think` and `/no_think`, obeys them over the documented keyword, and deletes them from the prompt, so any path or URL containing those characters is silently rewritten. Eight more findings landed as **additions to existing entries** rather than new numbers, including a measured empty-content floor and the proof that no single floor is safe to copy.
- 2026-07-28: **traps [56](traps/template/56-checkpoint-ships-no-chat-template.md) through [62](traps/runtime/62-spec-decode-garble-under-wrong-drafter-config.md): first coverage of a DeepSeek-V4-Flash serving path**, measured at request level against a live two-node lane. The checkpoint ships no chat template at all, only Python; the thinking kwarg is evaluated for truthiness so the string `"false"` turns thinking on; `reasoning_effort` is an undocumented thinking switch that also injects a hidden preamble, and only at the top level; prior-turn reasoning is discarded by every field name and the model confabulates it back on request; a cold prefill and a prefix-cache hit answer the same prompt differently; and the advertised million-token window rests on a 64K trained base with nothing anywhere reporting the difference. Full serving path and the traps in one place on the [model page](models/deepseek-v4-flash.md). A pre-registered experiment that would separate the cache result's two candidate mechanisms is written but NOT RUN *(private evidence archived)*, because it needs a serve change and the lane is production.
- 2026-07-28: **traps [43](traps/template/43-tool-args-string-not-mapping.md) through [55](traps/evaluation/55-supported-context-is-not-trained-context.md): the registry's first large external contribution**, thirteen entries from [@TheTom](https://github.com/TheTom), who maintains the offlabel operator guide. All land at **contributor-measured, conditions as reported**: he measured every one on his own hardware and stated the conditions, and we have not reproduced them here. Headline classes: a chat template that renders replayed tool arguments empty when they arrive as a JSON string, an FP4 dequant that reads its scales in the wrong layout so the damage is distributed rather than obvious, KV-quant pairs with no compiled flash-attention kernel, a binary that predates its own arch-native kernel, prefix caching silently auto-disabled on hybrid architectures, and a run of measurement traps that each produced a clean reproducible number that was not real. **Numbering is provisional**; see [MAINTAINING.md](MAINTAINING.md#numbering-in-this-merge).
- 2026-07-28: trap [42](traps/evaluation/42-single-turn-harness-scores-tool-calls-as-wrong.md): a single-turn eval harness scores `finish_reason=tool_calls` as a wrong answer, so attaching an agent prompt and tool schemas costs measured score without costing capability. Found and measured at n=492 by [@apollo-mg](https://github.com/TheTom/offlabel/pull/10#issuecomment-5093534067) with raw published: pooled pass@1 fell 18.9 points while wrong answers moved by one and accuracy conditional on attempting held at 91.71%. Carries the two detection fingerprints (conditional against pooled; bucket by exit path, not by score) and a pre-registered open question, with both predictions on record, about whether the termination benefit survives tool output being fed back.
- 2026-07-28: nine traps ([33](traps/routing/33-moe-inference-topk-expansion-tax.md) through [41](traps/runtime/41-static-batching-buys-power-not-throughput.md)) mined from [@Hikari_07_jp](https://github.com/hikarioyama/qwen36-a6b)'s public research log on expanding a pretrained MoE's inference top-k, offered by him for this purpose. Headline: raising a MoE's active-expert count from 8 to 32 costs accuracy before any training, silently, because renormalization dilutes the original top-8 rather than adding to it. New [routing/](traps/routing/) category for MoE activation config. The rest are measurement traps that made real numbers wrong: a baseline you degraded yourself, identical weights not scoring identically, token caps binding unequally per arm, all-arms-zero as a harness verdict, the opening think tag the template owns, `device_map="auto"` spilling silently, contamination screens firing on boilerplate, and static batching buying power instead of throughput.
- 2026-07-27: trap [32](traps/runtime/32-mlx-server-max-tokens-is-a-default-not-a-cap.md): mlx_lm's server `--max-tokens` flag is a per-request default, not a cap; a client can quietly run past it. Same pass landed MLX-scoped sections in six existing entries (mlx_lm now has real coverage in the [per-stack index](models/README.md)) and the new private evidence archive *(private evidence archived)* verification-notes area for candidates that did not or could not promote.
- 2026-07-27: trap [31](traps/evaluation/31-leftover-oracle-reranker.md): a leftover oracle re-ranker (a debugging script that boosts candidates by expected id or looks them up by the answer's file name stem) turns a failing retrieval eval into a passing one, and the inflated number outlives the script; with the two detection fingerprints (top-1 equals top-3 exactly; saturation at exactly 1.0) and a copyable no-oracle negative control.
- 2026-07-27: trap [30](traps/template/30-default-system-message-silently-replaced.md): the template's default system message vanishes the moment you send your own, so every with-system-prompt condition also toggles default-identity-absent, and "no system message" versus "empty system message" are different baselines.
- 2026-07-27: [minefield-doctor](doctor/) shipped: one stdlib file that diagnoses any OpenAI-compatible endpoint against the registry, tested on five lanes across llama.cpp, vLLM, and MLX. Trap [29](traps/reasoning/29-server-reasoning-off-is-not-an-off-switch.md) landed measured: the server's reasoning-off flag is a default, not a gate.
- 2026-07-27: traps [21](traps/versioning/21-no-generation-config-server-defaults-win.md) and [22](traps/evaluation/22-family-card-budget-floors-differ-by-size.md), both measured on our fleet: a checkpoint with no generation_config.json silently runs your server's built-in sampling, and thinking budget floors differ by size within one model family.
- 2026-07-27: six new reported-by-others traps ([23](traps/reasoning/23-streaming-answer-lands-in-reasoning-channel.md) through [28](traps/runtime/28-mtp-fails-only-under-concurrency-or-temperature.md)) mined from upstream issue trackers and community template work, every source read and verified before writing: streaming answer routing, C++ Jinja portability, empty think-block cache poisoning, tool-call-inside-think, NVFP4 accuracy cliffs, MTP concurrency failures. First Qwen-upstream and DeepSeek-runtime coverage.
- 2026-07-27: trap [20](traps/reasoning/20-reasoning-write-field-name-diverges.md), the reasoning write field is runtime-specific (found by @Defilan while replicating trap 04 on llama.cpp); trap 04's fix section now names the correct field per runtime.
- 2026-07-27: contribution overhaul: easy-door issue form, per-model index, maintainer workflow, finder named at the top of every entry.
- 2026-07-27: twelve new traps ([08](traps/runtime/08-image-toolchain-newer-than-driver.md) through [19](traps/tools/19-missing-jinja-breaks-tool-parsing.md)) covering runtime, quantization, memory, evaluation, versioning, and tools; category structure; hall of fame.
- 2026-07-27: launched with seven traps and [checks/preflight_template.py](checks/preflight_template.py).
