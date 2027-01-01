# Playbook: the server will not start

Use this when the container exits, hangs before it is ready, or fails on the first
request. Save the first error in the log: later ones are often consequences.

## 1. Did the container start at all?

- `docker run` seems to hang: it may be pulling the image ([trap 145](../traps/runtime/145-docker-run-implicit-pull-inside-launch-timeout.md)).
- Exit code 127, or an error about a file that is a directory: a missing path was
  turned into a folder ([trap 142](../traps/versioning/142-docker-volume-missing-bind-source-becomes-directory.md)), or a single file is mounted into a read-only folder
  that lacks it ([trap 171](../traps/runtime/171-single-file-bind-into-read-only-bind.md)).
- Every container with a GPU fails before its first line: look for a mount at `/run`
  ([trap 147](../traps/runtime/147-run-bind-mount-breaks-nvidia-container-hook.md)).

## 2. Does the image fit this machine?

Compare the CUDA version of the image with the driver. An image that is too new dies
when it first compiles a kernel ([trap 8](../traps/runtime/08-image-toolchain-newer-than-driver.md)). Different images give different results with the
same weights ([trap 9](../traps/runtime/09-image-choice-changes-outcome.md)). On a card with a new architecture, check that the kernel library
has code for it ([trap 90](../traps/versioning/90-kernel-library-ships-cubins-for-one-arch-only.md)).

## 3. Are the files what you think?

Hash the files you mount, not only the configuration ([trap 183](../traps/versioning/183-config-hash-ignores-mounted-files.md), [trap 127](../traps/versioning/127-bind-mount-shadow-drift-crash-loop.md)). An offline start
that cannot find the revision can be caused by one stray byte in the cache ([trap 131](../traps/versioning/131-hf-refs-file-breaks-offline-resolution.md)). A
quantized copy can name processor files that it does not contain ([trap 163](../traps/versioning/163-quantized-sibling-repo-ships-stale-processor-metadata.md)).

## 4. Does memory run out during the load?

- On unified memory: [trap 13](../traps/memory/13-utilization-fraction-on-unified-memory.md), then old weight files in the page cache ([trap 176](../traps/memory/176-page-cache-of-last-engine-starves-the-next.md)), then
  kernel compilation at the same time as the weights ([trap 152](../traps/memory/152-cold-jit-compile-overlaps-weight-load.md)), then warm-up ([trap 169](../traps/memory/169-flashinfer-autotune-warmup-host-memory.md)).
- Right after a crash, wait for the memory to come back first ([trap 81](../traps/memory/81-stopped-container-has-not-released-memory.md)).
- Exit code 137 does not prove that memory ran out ([trap 115](../traps/evaluation/115-exit-137-is-not-oom-killer-proof.md)).
- Speculative decoding with default limits can need much more than the model ([trap 98](../traps/runtime/98-speculative-decode-default-max-seqs-oom-uma.md)).

## 5. Several machines

A healthy start can look stuck because the other machines' logs are hidden ([trap 118](../traps/runtime/118-ray-log-monitor-off-hides-worker-progress.md)). If
it does stop, check which network port each side uses ([trap 139](../traps/runtime/139-stock-nccl-round-robins-hcas-to-the-ring-successor.md), [trap 114](../traps/runtime/114-hardcoded-rdma-gid-index-is-not-portable.md)). A command that
says it acts on all groups may act on the first one only ([trap 168](../traps/runtime/168-bulk-down-all-acts-on-the-first-group-only.md)).

## 6. The load is done and the first request fails

"Loaded" does not prove that the first forward pass works ([trap 116](../traps/runtime/116-successful-load-does-not-prove-first-forward-dtype-path.md)). Send a real request
as part of the start, as in
[The server hangs](server-hangs-or-replies-empty.md).

## Done when

A start from cold, with the command you will really use, ends in a correct answer
twice in a row.
