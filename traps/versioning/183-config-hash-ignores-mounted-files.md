# Trap 183: two deployments with the same config hash run different code, because the hash does not cover mounted files

**Found by Blackwellboy.**

**Status: measured here, raw not published.** Found by comparing one release image with the live setup it was made from.

**Symptom.** You publish an image, or start a second server, from the configuration you
benchmarked. The resolved configuration has the same hash. The speed or the behaviour
is different, or clients get HTTP 401 while `/health` still returns 200.

**Mechanism.** The hash covered the configuration text: 18 files layered on each other. It did not
cover the contents of the files that the configuration mounts over the image. In our
case five mounted files differed from the live ones and two were missing. The release
also lacked an option that was on in the live setup, and it required an API key on
every path except `/health`.

**Stacks and builds bitten.** Docker Compose with files mounted over an engine image. `docker compose config`
resolves paths, not file contents.

**The check.** Hash the contents too, on both sides:

```bash
docker compose config --format json \
  | python3 -c 'import json,sys
for s in json.load(sys.stdin)["services"].values():
    for v in s.get("volumes", []):
        if v.get("type") == "bind": print(v["source"])' \
  | sort -u | while read -r p; do [ -f "$p" ] && sha256sum "$p"; done
```

You are bitten if the configuration hashes match and these lists do not.

**The fix.** Put the digest of every mounted file into the run's identity. Measure the image you
release, not the setup it came from. Send one real request with the client's own
credentials as the health check.

**Related.** [Trap 127](127-bind-mount-shadow-drift-crash-loop.md) is a mounted file that is out
of date; [trap 53](../runtime/53-config-edit-never-took-effect.md) is an edit that
never took effect.

**Found.** 2026-12-20.

**Attribution.** Blackwellboy.
