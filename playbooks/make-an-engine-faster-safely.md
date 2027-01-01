# Playbook: make an engine faster without changing its answers

For people who change engine code, kernels or serving settings. Every step comes from a
change of ours that looked good and was not. The numbers are in the linked entries.

## 1. Price the idea before you build it

Work out which bytes or waits the change removes from one step. On a machine limited by
memory bandwidth, a change that reads the same bytes cannot gain much. Compare with how
much of your past predictions came true ([trap 177](../traps/evaluation/177-kernel-saving-does-not-reach-the-step.md)).

## 2. If it approximates, replay it on real inputs first

Record each layer's real inputs in the running engine. Check that the replay picks the
same experts as the engine, over all layers, before you believe a predicted gain
([trap 173](../traps/evaluation/173-offline-replay-chose-different-experts.md)).

## 3. Write the limits down before the run

Decide which speed gain is enough, which quality loss is too much, and after how many
runs you stop. Count one engine start as one sample: four runs from one start are not
four independent results.

## 4. Time the whole path

Run old, new, new, old on the same prompts, through the server, as a client. An engine
benchmark without a server misses time spent there ([trap 175](../traps/runtime/175-server-sleeps-between-streamed-tokens.md)). Keep the clock limit and
the temperature the same for both arms ([trap 54](../traps/evaluation/54-run-order-and-warm-cache-artifacts.md)), and record the length that was really
written ([trap 188](../traps/evaluation/188-output-length-label-not-reached.md)).

## 5. Check that the answers are the same where you claim it

For a change that should be exact, compare tokens at temperature 0 for:

1. short prompts alone,
2. long prompts alone,
3. many prompts at once,
4. one prompt alone and beside seven others.

Run old against old as the control. Short prompts alone are not enough ([trap 180](../traps/evaluation/180-short-single-prompt-gate-misses-batched-drift.md)), and a
rule that looks at neighbouring rows fails the fourth test ([trap 178](../traps/runtime/178-approximation-reads-other-rows-in-the-batch.md)). In your own
kernels, check every return value ([trap 174](../traps/runtime/174-unchecked-cuda-launch-leaves-old-numbers.md)).

## 6. If the answers change, measure what users notice

Count correct answers on enough questions to see a loss that matters. Also compare how
long the model thinks and how many replies never finish. A change can keep the scores
and still lose its speed gain by making replies longer.

## 7. Test it with everything else switched on

Changes that pass alone can fail together. Run the exact build, settings and mounted
files that you will ship ([trap 183](../traps/versioning/183-config-hash-ignores-mounted-files.md)), fill every slot with long chats ([trap 182](../traps/memory/182-slot-count-is-not-capacity.md)), and let it
run for hours ([Reading a soak](reading-a-soak.md)).

## 8. Keep the way back

Put the change behind a switch and write down the old version's digest. Record ideas
that failed as well, with the number that ended them, so nobody builds them twice.

## Done when

The speed gain is measured at the client with the limits you set beforehand, and you can
say either "the same tokens in all four tests" or "different tokens, and this is the
measured cost".
