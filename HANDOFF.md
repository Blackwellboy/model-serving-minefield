# Handoff for Aaron's agent

Written 9 Dec 2026, 10:47pm AEDT, when Aaron's Claude usage ran out. The master handoff (private) is Blackwellboy/qwen4-dense-weight-quant, branch `findings`, HANDOFF.md.

## What this repo is
Model Serving Minefield: a public registry of serving and config bugs that produce confidently wrong measurements, with Doctor checks and a match-symptom tool. The Hermes plugin lives in Blackwellboy/hermes-minefield.

## Current state
- main `cf319ff` is published. Release 0.2.3 is prepared but not on PyPI yet.

## Open PRs
- **#243** `fix/neon-review-2026-12-08`: bug fixes from the December code review (sanitizer CLEAN). Merge first.
- **#244** `hermes/catalog-readiness`: one Hermes install path, lists every network call. Stacked on #243; merge second.
- #242, #241 (0.2.3 prep), #239, #238, #212 (draft): older; check overlap with #243/#244 before merging.

## What's running
Nothing.

## Next steps (Aaron's own steps after merging)
1. Merge #243, then #244.
2. **Publish 0.2.3 to PyPI** from Aaron's account.
3. Then in hermes-minefield: merge #24, tag v0.2.1, open the Hermes catalog PR (see that repo's HANDOFF.md).

## Rules
- Nothing new goes public (merges to main, releases, PyPI, posts) without Aaron's explicit yes.
- No secrets, private hostnames, IPs or home paths in this repo. Run the secret scan / sanitizer before any push.
- Quote measured numbers only, and say how they were measured.
