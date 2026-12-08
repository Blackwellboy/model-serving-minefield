# Hermes setup

Three ways to use Minefield from Hermes Agent, best first. All of them are
read-only toward your models: nothing restarts, edits or uploads anything, and
every live check says how many requests it will send before it sends them.

## 1. The plugin: a `/minefield` menu inside Hermes (recommended)

[`hermes-minefield`](https://github.com/Blackwellboy/hermes-minefield) adds one
slash command. Type `/minefield` on its own for a numbered menu, then
`/minefield <number>` to run an item:

```
/minefield            show the menu
/minefield 1          quick check of the model you are using (at most 5 requests)
/minefield 3 empty content after a tool call
                      look up a symptom (offline)
/minefield doctor     full Doctor: shows the plan first, runs only with --yes
```

Install (opt-in; the plugin declares Hermes `>=0.21,<0.24`):

```bash
# The plugin, pinned to a release commit. Hermes asks before installing its
# declared dependency, model-serving-minefield>=0.2.1,<0.3, from PyPI.
hermes plugins install Blackwellboy/hermes-minefield --ref <release-sha> --enable

# Once it is listed in the Hermes plugin catalog:
#   hermes plugins install hermes-minefield
```

`<release-sha>` is the full 40-character commit of a tagged `hermes-minefield`
release. These are the same steps as the plugin's
[README](https://github.com/Blackwellboy/hermes-minefield#install), which also
covers a development install (a symlinked checkout).

Then `hermes minefield status` from a shell, or `/minefield status` in a chat,
should name the endpoint your Hermes config points at. If it says
`target unresolved`, the message after it says why (no model base URL, or the
config could not be read). If it says the core is not importable, install it
into the Python that runs Hermes, then run `hermes pm repair` where Hermes has it:

```bash
pip install "model-serving-minefield>=0.2.1,<0.3"
```

Update with `hermes plugins update hermes-minefield`; the plugin never updates
itself.

**Modern TUI and desktop app:** on Hermes 0.22 and later these chats run on
Hermes's shared gateway, which refuses plugin slash commands, so `/minefield`
is unavailable there. Use `hermes minefield <command>` in a terminal, or the MCP
server below.

## 2. MCP: the same catalogue for any MCP-capable harness

```bash
hermes mcp add minefield --command minefield-mcp
```

The server is stdio-only and read-only. Its `list_menu` tool returns the same
numbered menu as the CLI, with each item's inputs, what it touches and the exact
command that runs it, so a harness can offer the menu without hard-coding it.
See [MCP setup](MCP_SETUP.md) for allowed roots.

## 3. The skill: guidance only, no commands

```bash
hermes skills install https://raw.githubusercontent.com/Blackwellboy/model-serving-minefield/8df9b80231821f8135a3f7955406513632894753/skills/model-serving-minefield/SKILL.md --yes
hermes skills list
hermes --skills model-serving-minefield
```

The URL is commit-pinned. Hermes direct-URL installation copies only
`SKILL.md`; that file's direct-install fallback is itself pinned to the
reviewed lite bundle commit. Clone the same commit when you also want the
sibling `references/` and `scripts/` helpers. Do not substitute a mutable
`main` URL.

Update and removal:

```bash
hermes skills check
hermes skills update
hermes skills uninstall model-serving-minefield
```

## Any other harness

`minefield` on its own (or `minefield menu`) is the same menu in a terminal.
`minefield menu --json` prints the catalogue (schema `minefield.menu.v1`) for a
harness or plugin to render: every item has a stable `id`, the `argv` to pass
to `minefield`, its `inputs`, what it `touches`, and whether it must `confirm`
before running, plus `slash`, the matching chat command where a plugin provides one.
