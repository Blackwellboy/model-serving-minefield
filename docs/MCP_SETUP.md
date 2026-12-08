# MCP setup

Install the Python package first:

```bash
pip install "model-serving-minefield>=0.2.1,<0.3"     # or, from a clone: python -m pip install .
```

The server is stdio-only and read-only. Configure one or more filesystem roots
before starting it if you want the explicit-file inspection tools:

```bash
export MINEFIELD_ALLOWED_ROOTS=/path/to/review
minefield-mcp
```

On Windows, separate multiple roots with `;`; on POSIX systems, use `:`.
Without this variable, `inspect_config`, `inspect_logs` and `scan_files` fail closed. A tool
caller cannot override or widen the server-configured roots.

## Hermes

Validated command shape since Hermes v0.19 (also current v0.23.x):

```bash
hermes mcp add minefield --command minefield-mcp
```

## Codex

Current Codex hosts share MCP configuration between the desktop app, CLI, and
IDE extension:

```bash
codex mcp add minefield -- minefield-mcp
```

Equivalent TOML:

```toml
[mcp_servers.minefield]
command = "minefield-mcp"
default_tools_approval_mode = "prompt"
```

## Cursor

Place this in `.cursor/mcp.json` for project scope:

```json
{
  "mcpServers": {
    "minefield": {
      "command": "minefield-mcp",
      "args": []
    }
  }
}
```

## Claude Code and Claude Desktop

Claude Code:

```bash
claude mcp add minefield -- minefield-mcp
```

Claude Desktop uses the same `mcpServers` JSON shape shown for Cursor in its
desktop configuration file.

## Safety

The server exposes search, trap retrieval, coverage, doctor interpretation,
reproduction planning, issue drafting, explicit-file inspection, and one tool
that can reach the network: `diagnose_environment`. It has no shell,
process-management, restart, write, or unrestricted filesystem tool.

### Network: `diagnose_environment(base_url=..., hf_repo=...)`

Every tool except `diagnose_environment` is offline. `diagnose_environment`
contacts the network only when its caller passes these arguments:

- `base_url`: the model endpoint the **caller** names. The server does not
  restrict which host or scheme that is, so the agent driving the MCP server
  decides where requests go; only connect it to agents you would let probe your
  network. It first sends GET probes (`/v1/models`, then `/api/version`,
  `/props`, `/version` on the server root) to identify the stack, then live
  checks: GETs such as `/props`, `/slots` and `/metrics`, `POST /v1/chat/completions`,
  and on some stacks `/v1/chat/completions/render`, `/detokenize`, `/tokenize`
  and `/apply-template`. `mode="lite"` (the default) sends at most 5 chat
  completions unless `max_requests` says otherwise; `mode="doctor"` has no
  implicit cap (the Doctor's own ceiling is 48 completions), so pass
  `max_requests`. GET, render and tokenize calls are not counted against the
  budget. The MCP server holds no API key, so these requests carry none.
- `hf_repo` (with optional `hf_revision`): `https://huggingface.co` for that
  public repository's revision metadata (`/api/models/<repo>/revision/<rev>`)
  and its config files (`/<repo>/resolve/<sha>/<file>`). No key or endpoint
  detail is sent there.

Redirects are followed (Python's `urllib`), so a redirecting endpoint can send
the probes to another host. Nothing else leaves the machine: no telemetry, no
update checks, no registry downloads (the registry ships in the package).

### Files
`inspect_config`, `inspect_logs`, `scan_files` and `diagnose_environment(paths=...)` accept explicit paths only
within the server-configured roots, reject symlinks and non-UTF-8/binary inputs,
and bound input size. `scan_files` is the same offline scan as `minefield scan`:
it walks a named folder a few levels deep without following symlinks, and the
only thing it executes is a chat template, inside Jinja's sandbox. Requests and issue-report text are also size-bounded.
