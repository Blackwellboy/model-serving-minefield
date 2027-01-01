# Trap 176: on unified memory, the last engine's weight files in the page cache can starve the next engine

**Found by Blackwellboy.**

**Status: measured here, raw not published.** Seen on two machines on the same day, and the accounting half on two other engines.

**Symptom.** You stop one engine and start another on a unified-memory machine. The second one
runs out of GPU memory late in its load, in our case at the vision part, although
the memory looked free. A related sign: a feature that switches on only when enough
memory is free never switches on.

**Mechanism.** The first engine's weight files are still in the Linux page cache. On unified
memory that cache sits in the same pool the GPU allocates from. The GPU's "free"
figure does not count cached files as free, while `MemAvailable` does, so two tools
give two answers. Why the kernel did not give the cache back in time was not
measured.

**Stacks and builds bitten.** DGX Spark (GB10), 128 GB unified memory, a Qwen4 build started after another
engine. The wrong free-memory figure was also met on Hy4.1 and Ling 3.3 builds.

**The check.** Before the start, compare:

```bash
grep -E 'MemFree|MemAvailable|^Cached' /proc/meminfo
```

You are at risk if `Cached` is tens of GiB and `MemFree` is less than the new
engine needs, even when `MemAvailable` is enough. To confirm, release the old
files and start again: the load should then pass.

**The fix.** Release the old weight files before each start. This needs no root:

```python
import os, sys
for path in sys.argv[1:]:
    fd = os.open(path, os.O_RDONLY)
    os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
    os.close(fd)
```

In your own admission code, base the decision on `MemAvailable`, not on the GPU's
free figure.

**Related.** [Trap 13](13-utilization-fraction-on-unified-memory.md) and
[trap 81](81-stopped-container-has-not-released-memory.md).

**Found.** 2026-12-29.

**Attribution.** Blackwellboy.
