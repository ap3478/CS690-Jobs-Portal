# Accepted risks: vulnerabilities with no fix available

These are the vulnerabilities Trivy reports in the Docker image for which **no fixed version exists yet**. Every finding that had a fix has been fixed (FastAPI and Starlette upgraded, Debian security updates installed during the build, pip removed from the image). What remains cannot be fixed by us today, so the risk is accepted below, with the reasons and the approval.

| | |
| --- | --- |
| Image | `jobsboard` built from `Dockerfile` (base `python:3.12.15-slim`, Debian 13.7) |
| Scanner | Trivy 0.76.1, `trivy image --scanners vuln,secret` |
| Scanned | 2026-11-15 21:30 UTC |
| Findings with no fix | 206 (92 distinct CVEs): 47 HIGH, 89 MEDIUM, 65 LOW, 5 UNKNOWN |
| Findings with a fix | 0 |
| Secrets | 0 |

## Why the risk is accepted

1. **No fix exists.** Debian marks each one as `affected` (no patched package yet) or `fix_deferred` (Debian decided to fix it later). There is no version we can upgrade to.
2. **They are in operating-system packages from the base image that the app does not use.** The app is a Python web service and worker. It uses PostgreSQL (not SQLite), never mounts file systems, never runs login, nsenter, perl or terminal programs, and has no interactive shell.
3. **The container limits what an attacker could do.** It runs as a non-root user (uid 10001), pip is removed, and Docker Compose publishes ports on 127.0.0.1 only.
4. **Fixes are picked up automatically.** Each image build installs Debian's security updates (`apt-get upgrade`). As soon as Debian ships a fix, CI's Trivy check sees a HIGH or CRITICAL finding *with* a fix and fails the pull request, so it cannot be missed.

## HIGH findings, one by one

| CVE | Debian status | Packages | Issue | Why it does not affect this app |
| --- | --- | --- | --- | --- |
| CVE-2025-69720 | affected | libncursesw6, libtinfo6, ncurses-base, ncurses-bin | Buffer overflow vulnerability may lead to arbitrary code execution. | ncurses is a terminal-screen library. The app has no interactive terminal; nothing it serves reaches ncurses. |
| CVE-2026-119373 | affected | libsqlite3-0 | Denial of service via heap-based buffer overflow in FTS5 | SQLite is only in the image as part of Python. The app uses PostgreSQL, never opens a SQLite database and never uses the FTS5 full-text feature. |
| CVE-2026-119374 | affected | libsqlite3-0 | Arbitrary code execution via corrupted FTS5 index | Same as above: needs a crafted SQLite FTS5 index; the app opens no SQLite files. |
| CVE-2026-119379 | affected | libsqlite3-0 | Arbitrary code execution via crafted session changesets | Same as above: needs SQLite session changesets, which the app never uses. |
| CVE-2026-16742 | affected | libsystemd0, libudev1 | Local privilege escalation via missing home-record signature verification | Affects systemd-homed. Only the libsystemd/libudev libraries are present; no systemd or homed runs in the container. |
| CVE-2026-54369 | affected | libacl1 | Symlink traversal privilege escalation via libacl functions | Needs a local user running file tools (cp, ls) over attacker-made symlinks. The app does not run these tools; the container has one non-root user and no shell access from outside. |
| CVE-2026-76642 | affected | bsdutils, libblkid1, liblastlog2-2, libmount1, libsmartcols1, libuuid1, login, mount, util-linux | failed external mount helper still runs privileged X-mount post-hooks | util-linux mount helpers. The app never mounts anything, and an unprivileged container cannot mount. |
| CVE-2026-78408 | affected | bsdutils, libblkid1, liblastlog2-2, libmount1, libsmartcols1, libuuid1, login, mount, util-linux | nsenter --join-cgroup leaks root cgroup migration authority | util-linux nsenter. Never run by the app; needs root inside the container, which the app does not have. |
| CVE-2026-78409 | affected | bsdutils, libblkid1, liblastlog2-2, libmount1, libsmartcols1, libuuid1, login, mount, util-linux | X-mount.subdir detached-tree resolution can escape via intermediate symlinks | util-linux mount (X-mount.subdir). Never run; the container cannot mount. |
| CVE-2026-78410 | affected | bsdutils, libblkid1, liblastlog2-2, libmount1, libsmartcols1, libuuid1, login, mount, util-linux | restricted bind mounts do not pin the source, allowing X-mount.owner/group/mode redirection | util-linux restricted bind mounts. Never run; the container cannot mount. |
| CVE-2026-9538 | fix_deferred | perl-base | Denial of Service via crafted tar header with large entry size | perl Archive::Tar. Perl is there only for Debian's own tools; the app never reads tar files. Debian has deferred the fix. |

## MEDIUM, LOW and UNKNOWN findings, by package

Accepted for the general reasons above. Two of these libraries **are** used by the running app: the C library (`libc6`, used by every program including Python) and OpenSSL (`libssl3t64`, `openssl`; Python's TLS, for example the PostgreSQL client). Their findings are MEDIUM, LOW or UNKNOWN only, none has a fix yet, and the `apt-get upgrade` step installs the fix in the next image build as soon as Debian releases one.

| Package | CVEs |
| --- | --- |
| apt | CVE-2011-3374 (low) |
| bash | TEMP-0841856-B18BAF (low) |
| bsdutils | CVE-2022-0563 (low), CVE-2026-3184 (medium) |
| coreutils | CVE-2017-18018 (low), CVE-2025-5278 (low), CVE-2026-56391 (low), CVE-2026-56392 (low) |
| dash | CVE-2026-102473 (low), CVE-2026-102474 (low) |
| diffutils | CVE-2026-53910 (low) |
| dpkg | CVE-2026-91094 (unknown) |
| gcc-14-base | CVE-2026-102010 (medium), CVE-2026-114690 (medium), CVE-2026-114691 (medium), CVE-2026-115455 (medium), CVE-2026-115456 (low), CVE-2026-95619 (medium) |
| libacl1 | CVE-2026-54370 (medium) |
| libapt-pkg7.0 | CVE-2011-3374 (low) |
| libattr1 | CVE-2026-54371 (medium) |
| libblkid1 | CVE-2022-0563 (low), CVE-2026-3184 (medium) |
| libbz2-1.0 | CVE-2026-42250 (medium) |
| libc-bin | CVE-2010-4756 (low), CVE-2018-20796 (low), CVE-2019-1010022 (low), CVE-2019-1010023 (low), CVE-2019-1010024 (low), CVE-2019-1010025 (low), CVE-2019-9192 (low), CVE-2026-100290 (unknown), CVE-2026-115819 (unknown), CVE-2026-18374 (medium), CVE-2026-19499 (medium), CVE-2026-19542 (medium), CVE-2026-5435 (medium), CVE-2026-6238 (medium), CVE-2026-6368 (medium), CVE-2026-6791 (medium), CVE-2026-77117 (medium), CVE-2026-80489 (medium), CVE-2026-84243 (medium), CVE-2026-8674 (medium), CVE-2026-86805 (medium), CVE-2026-89092 (medium), CVE-2026-95818 (medium), CVE-2026-97399 (low) |
| libc6 | CVE-2010-4756 (low), CVE-2018-20796 (low), CVE-2019-1010022 (low), CVE-2019-1010023 (low), CVE-2019-1010024 (low), CVE-2019-1010025 (low), CVE-2019-9192 (low), CVE-2026-100290 (unknown), CVE-2026-115819 (unknown), CVE-2026-18374 (medium), CVE-2026-19499 (medium), CVE-2026-19542 (medium), CVE-2026-5435 (medium), CVE-2026-6238 (medium), CVE-2026-6368 (medium), CVE-2026-6791 (medium), CVE-2026-77117 (medium), CVE-2026-80489 (medium), CVE-2026-84243 (medium), CVE-2026-8674 (medium), CVE-2026-86805 (medium), CVE-2026-89092 (medium), CVE-2026-95818 (medium), CVE-2026-97399 (low) |
| libgcc-s1 | CVE-2026-102010 (medium), CVE-2026-114690 (medium), CVE-2026-114691 (medium), CVE-2026-115455 (medium), CVE-2026-115456 (low), CVE-2026-95619 (medium) |
| liblastlog2-2 | CVE-2022-0563 (low), CVE-2026-3184 (medium) |
| libmount1 | CVE-2022-0563 (low), CVE-2026-3184 (medium) |
| libncursesw6 | CVE-2025-6141 (low) |
| libpam-modules | CVE-2026-54411 (medium) |
| libpam-modules-bin | CVE-2026-54411 (medium) |
| libpam-runtime | CVE-2026-54411 (medium) |
| libpam0g | CVE-2026-54411 (medium) |
| libsmartcols1 | CVE-2022-0563 (low), CVE-2026-3184 (medium) |
| libsqlite3-0 | CVE-2021-45346 (low), CVE-2025-70873 (low), CVE-2026-119371 (medium), CVE-2026-119372 (medium), CVE-2026-119375 (medium), CVE-2026-119376 (medium), CVE-2026-119377 (low), CVE-2026-119378 (medium), CVE-2026-119591 (medium), CVE-2026-50812 (medium), CVE-2026-50813 (medium) |
| libssl3t64 | CVE-2026-107496 (medium), CVE-2026-88822 (medium), CVE-2026-88823 (medium), CVE-2026-95691 (medium), CVE-2026-95692 (medium) |
| libstdc++6 | CVE-2026-102010 (medium), CVE-2026-114690 (medium), CVE-2026-114691 (medium), CVE-2026-115455 (medium), CVE-2026-115456 (low), CVE-2026-95619 (medium) |
| libsystemd0 | CVE-2013-4392 (low), CVE-2023-31437 (low), CVE-2023-31438 (low), CVE-2023-31439 (low), CVE-2026-15059 (medium), CVE-2026-40228 (low) |
| libtinfo6 | CVE-2025-6141 (low) |
| libudev1 | CVE-2013-4392 (low), CVE-2023-31437 (low), CVE-2023-31438 (low), CVE-2023-31439 (low), CVE-2026-15059 (medium), CVE-2026-40228 (low) |
| libuuid1 | CVE-2022-0563 (low), CVE-2026-3184 (medium) |
| login | CVE-2022-0563 (low), CVE-2026-3184 (medium) |
| login.defs | CVE-2007-5686 (low), CVE-2024-56433 (low), TEMP-0628843-DBAD28 (low) |
| mount | CVE-2022-0563 (low), CVE-2026-3184 (medium) |
| ncurses-base | CVE-2025-6141 (low) |
| ncurses-bin | CVE-2025-6141 (low) |
| openssl | CVE-2026-107496 (medium), CVE-2026-88822 (medium), CVE-2026-88823 (medium), CVE-2026-95691 (medium), CVE-2026-95692 (medium) |
| openssl-provider-legacy | CVE-2026-107496 (medium), CVE-2026-88822 (medium), CVE-2026-88823 (medium), CVE-2026-95691 (medium), CVE-2026-95692 (medium) |
| passwd | CVE-2007-5686 (low), CVE-2024-56433 (low), TEMP-0628843-DBAD28 (low) |
| perl-base | CVE-2011-4116 (low), CVE-2026-15534 (medium), CVE-2026-82560 (medium) |
| sysvinit-utils | TEMP-0517018-A83CE6 (low) |
| tar | CVE-2005-2541 (low), CVE-2026-18477 (medium), CVE-2026-18508 (medium), CVE-2026-5704 (medium), TEMP-0290435-0B57B5 (low) |
| util-linux | CVE-2022-0563 (low), CVE-2026-3184 (medium) |

## Review

- Re-check by **2026-12-15**, or sooner if CI reports a new HIGH or CRITICAL finding with a fix.
- Rebuild the image and rerun Trivy (README: CI and security checks); update this file and its approval when the list changes.

## Approval

| Approved by | Date and time | Scope |
| --- | --- | --- |
| Aditya Pothuri | 2026-11-15 21:32 UTC | All 206 findings above (92 CVEs), image as scanned on 2026-11-15 21:30 UTC. Approved in the project session with the words "I approve the risks". |
