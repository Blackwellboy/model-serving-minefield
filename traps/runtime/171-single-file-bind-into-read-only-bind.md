# Trap 171: a container will not start when Docker mounts a single file, such as `chat_template.jinja`, into a read-only model folder that lacks it

**Found by @scottleimroth.**

**Status: contributor-measured, conditions as reported.** Seen once. The exact
Docker error was not kept.

**Symptom.** The serve container does not start, or does not pick up its chat
template, although both host paths exist and the template file is fine. The same
command works with another checkpoint.

**Mechanism.** The launch mounts a file inside a folder that is itself mounted
read-only:

```
-v $MODEL_DIR:/model:ro -v $TEMPLATE:/model/chat_template.jinja:ro
```

If the model folder already has a `chat_template.jinja`, the second mount sits on
top of it. If it does not, Docker has to create a file to mount onto, and
`/model` is already read-only.

**Stacks and builds bitten.** Docker with the NVIDIA runtime. Our own retired `deploy/blackfold-native` recipe,
which used this mount line, with DeepSeek-V4.1-Flash-1017 on two DGX Sparks.
`deepseek-ai/DeepSeek-V4.1-Flash-1017` at `1bae0e10` ships no
`chat_template.jinja`, so a folder made from it has nothing to mount onto.

**The check.** On every node, before starting the container, check that the read-only
model folder already holds the file you mount into it:

```bash
ls "$MODEL_DIR/chat_template.jinja"
```

**The fix.** Copy the template into the model folder on every node first. This is
what the reporter did. Mounting the template outside the read-only folder and
pointing the server at it should also work; that was not tested.

**Found.** 2026-10-22, on a first setup of the recipe. Reported 2026-10-21.

**Attribution.** @scottleimroth,
[issue #225](https://github.com/Blackwellboy/model-serving-minefield/issues/225).
