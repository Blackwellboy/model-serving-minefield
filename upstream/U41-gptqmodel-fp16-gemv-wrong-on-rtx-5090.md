# U41: GPTQModel's fast FP16 decode kernel returned wrong blocks on an RTX 5090

**Reported by @Qubitium.**

**Status: upstream-reported.** Nobody here has reproduced this.

**Maintainer engagement: maintainer confirmed.**

**Issue state: closed, fixed.**

**Primary source.** [GPTQModel issue #5873](https://github.com/ModelCloud/GPTQModel/issues/5873), read on 2027-01-01 in a copy saved on 2026-12-17. Closed as completed in commit `4261cf6`, with [PR #5939](https://github.com/ModelCloud/GPTQModel/pull/5939).

**Symptom.** On an RTX 5090 (SM120) the FP16 version of a kernel that multiplies an EXL3
matrix by a vector returned wrong results in whole blocks of 128 columns, with relative
errors of 0.16 to 0.82.

**Mechanism.** Not confirmed in the issue. The main suspicion is that the last stage
reads data that other blocks have just written through a read-only cache that still
holds the old values, because the pointers are marked `const __restrict__`.

**Reported on.** torch 2.15.0+cu132, CUDA 13.2, Python 3.13, Linux. The kernel was
switched off for Blackwell cards until the fix.

**What we have not done.** We have not run the kernel before or after the fix, and we
make no claim about other projects that use a kernel of the same name.

## If you have this stack

Compare the fast kernel with the plain path on fixed inputs, per block of 128 columns,
for 1 to 8 rows.

**CONFIRM.** Before `4261cf6`, whole blocks are wrong on SM120; after it they agree.

**REFUTE.** The blocks agree before the fix, or still differ after it.

## Attribution

@Qubitium, GPTQModel issue #5873. This registry has not reproduced it.
