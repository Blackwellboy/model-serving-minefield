msmf
====

This is a tiny alias package that depends on `model-serving-minefield` and exposes the same console scripts:

- `msmf` → `minefield.cli:main` (so `uvx msmf ...` and `pipx run msmf ...` work with no install step)
- `minefield` → `minefield.cli:main`
- `minefield-mcp` → `minefield.mcp_server:main`

No code or registry data is bundled here; install `msmf` to get the `minefield` tools via the dependency on `model-serving-minefield`.

