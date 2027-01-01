# U42: after a cold start of Docker Desktop on Windows, containers can start with empty mounted folders and report healthy

**Reported by @sliva-name.**

**Status: upstream-reported.** Nobody here has reproduced this.

**Maintainer engagement: none.**

**Issue state: open.**

**Primary source.** [docker/desktop-feedback issue #731](https://github.com/docker/desktop-feedback/issues/731), read on 2027-01-01 in a copy saved on 2026-10-08.

**Symptom.** After `wsl --shutdown` or a reboot, containers with
`restart: unless-stopped` start by themselves. One that mounts a single file exits with
code 127 and a "not a directory" error. One that mounts a folder starts and reports
healthy, but the folder is empty. A model server in that state has no model.

**Mechanism, by the report.** Docker starts the containers before the part that connects
Linux folders to Docker Desktop is ready. On a warm start it is already running.

**Reported on.** Docker Desktop 4.94.0 (Engine 29.8.2), WSL 3.0.1.0, Windows
10.0.26300, Ubuntu 26.04.1.

**What we have not done.** We have not repeated the cold starts.

## If you have this stack

Run `wsl --shutdown`, start Docker Desktop, wait, and list the mounted folder inside
each container. Then run `docker restart` on them and list it again.

**CONFIRM.** The folder is empty after the cold start and full after the restart.

**REFUTE.** The folder is full after several cold starts on the same versions.

Until it is fixed, let the health check test for a file in the mounted folder.

## Attribution

@sliva-name, docker/desktop-feedback issue #731. Related measured entries:
[trap 142](../traps/versioning/142-docker-volume-missing-bind-source-becomes-directory.md) and
[trap 171](../traps/runtime/171-single-file-bind-into-read-only-bind.md).
