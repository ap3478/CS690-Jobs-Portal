# CI scan results

One entry per CI run on `main` (after each merge), added automatically by the `record` job in
`.github/workflows/ci.yml`. Pull-request runs show the same summary on the PR's checks page.

Each entry lists every check's result (lint, tests, security), the Trivy vulnerability counts
by severity for the repository and the Docker image, secrets and misconfigurations found, and
any blocking findings. A finding blocks when it is a secret, or a HIGH or CRITICAL
vulnerability or misconfiguration that has a fix. Vulnerabilities with no fix available are
reported but do not block; they are listed, with reasons and approval, in `acceptedrisk.md`.
A fixable finding the team decides to accept goes in `.trivyignore` with its reason. Secret
values are never written here, only the rule, file and line.

## 2026-11-15 21:39 UTC · `d8cad0e` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43764742726 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-15 22:12 UTC · `787f755` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43767842118 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-15 23:18 UTC · `b60ccec` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43773983399 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-15 23:23 UTC · `a980e1f` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43774425795 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-15 23:45 UTC · `2c5cae5` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43776350907 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-15 23:56 UTC · `f7d4828` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43777307714 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 00:41 UTC · `2a1f81f` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43781690999 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 01:00 UTC · `29942ba` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43783531313 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 01:19 UTC · `7cf2727` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43785440317 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 01:32 UTC · `cd0f92f` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43786699127 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 01:47 UTC · `13d7ca5` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43788149738 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 02:51 UTC · `22bbc08` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43794490441 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 13:42 UTC · `39408bc` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43878015626 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 14:49 UTC · `ada6f56` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43889534169 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 14:57 UTC · `8d49e69` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43890966703 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 16:24 UTC · `e9bfcb5` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43906756281 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 16:41 UTC · `bf538be` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43909954598 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 16:49 UTC · `5e22601` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43911361920 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 17:08 UTC · `fc913c7` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43914857238 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 17:28 UTC · `65bfb54` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43918310501 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 17:51 UTC · `754f2d2` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43922357653 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 18:09 UTC · `e3787be` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43925475210 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 18:21 UTC · `a92f6a0` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43927635866 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 89 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 20:02 UTC · `68f0f34` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43945247781 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 92 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 21:06 UTC · `b6028bb` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43956250066 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 92 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 21:22 UTC · `ed5746a` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43959140991 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 92 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 22:54 UTC · `f3d409b` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43973984431 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 92 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 23:15 UTC · `4ec9808` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43977375218 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 92 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-16 23:48 UTC · `8f18af9` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43982135389 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 92 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-17 00:12 UTC · `a403d8a` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43985410226 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 0 | 47 | 92 | 65 | 5 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 47):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 27 more (see the run's scan-reports artifact).


## 2026-11-17 00:40 UTC · `2e36237` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43989101273 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 1 | 133 | 171 | 165 | 8 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 134):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-12064 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-8458 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-113351 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-115506 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-117610 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-118370 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-107364 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112315 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112316 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112317 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112318 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 114 more (see the run's scan-reports artifact).


## 2026-11-17 00:59 UTC · `4e8e110` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43991752831 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 1 | 133 | 171 | 165 | 8 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 134):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-12064 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-8458 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-113351 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-115506 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-117610 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-118370 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-107364 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112315 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112316 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112317 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112318 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 114 more (see the run's scan-reports artifact).


## 2026-11-17 01:12 UTC · `1bf93bc` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43993378307 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 1 | 133 | 171 | 165 | 8 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 134):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-12064 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-8458 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-113351 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-115506 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-117610 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-118370 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-107364 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112315 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112316 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112317 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112318 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 114 more (see the run's scan-reports artifact).


## 2026-11-17 01:38 UTC · `a4fa39e` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/43996663114 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 1 | 133 | 171 | 165 | 8 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 134):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-12064 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-8458 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-113351 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-115506 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-117610 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-118370 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-107364 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112315 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112316 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112317 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112318 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 114 more (see the run's scan-reports artifact).


## 2026-11-17 02:07 UTC · `30444ec` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/44000243307 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 1 | 133 | 171 | 165 | 8 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 134):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-12064 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-8458 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-113351 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-115506 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-117610 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-118370 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-107364 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112315 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112316 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112317 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112318 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 114 more (see the run's scan-reports artifact).


## 2026-11-18 00:06 UTC · `5221210` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/44204435993 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 1 | 133 | 171 | 165 | 17 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 134):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-12064 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-8458 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-113351 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-115506 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-117610 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-118370 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-107364 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112315 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112316 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112317 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112318 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 114 more (see the run's scan-reports artifact).


## 2026-11-18 00:30 UTC · `a8bedfe` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/44207815666 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 1 | 133 | 171 | 165 | 17 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 134):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-12064 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-8458 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-113351 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-115506 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-117610 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-118370 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-107364 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112315 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112316 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112317 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112318 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 114 more (see the run's scan-reports artifact).


## 2026-11-18 00:49 UTC · `c916f9f` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/44210548139 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 1 | 133 | 171 | 165 | 17 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 134):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-12064 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-8458 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-113351 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-115506 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-117610 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-118370 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-107364 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112315 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112316 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112317 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112318 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 114 more (see the run's scan-reports artifact).


## 2026-11-18 00:58 UTC · `d579ab0` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/44211696143 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 1 | 133 | 171 | 165 | 17 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 134):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-12064 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-8458 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-113351 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-115506 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-117610 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-118370 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-107364 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112315 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112316 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112317 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112318 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 114 more (see the run's scan-reports artifact).


## 2026-11-18 01:16 UTC · `f7e4a1e` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/44214145190 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 1 | 133 | 171 | 165 | 17 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 134):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-12064 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-8458 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-113351 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-115506 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-117610 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-118370 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-107364 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112315 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112316 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112317 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112318 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 114 more (see the run's scan-reports artifact).


## 2026-11-18 01:29 UTC · `7110309` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/44215843351 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 1 | 133 | 171 | 165 | 17 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 134):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-12064 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-8458 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-113351 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-115506 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-117610 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-118370 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-107364 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112315 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112316 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112317 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
| HIGH | CVE-2026-112318 | libgssapi-krb5-2 | 1.21.3-5+deb13u1 | none | jobsboard:ci (debian 13.7) |
... and 114 more (see the run's scan-reports artifact).


## 2026-11-29 00:23 UTC · `dd48c7f` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/46205755326 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 1 | 83 | 147 | 177 | 27 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 84):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-12064 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-8458 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-113351 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-115506 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-117610 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-118370 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
... and 64 more (see the run's scan-reports artifact).


## 2026-12-04 23:27 UTC · `f84fffc` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/47446194107 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 1 | 76 | 141 | 168 | 20 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 77):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-12064 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-8458 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-113351 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-115506 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-117610 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-118370 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-137992 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
... and 57 more (see the run's scan-reports artifact).


## 2026-12-06 23:55 UTC · `74c289d` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/47713276680 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 1 | 76 | 147 | 168 | 16 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 77):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-12064 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-8458 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-113351 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-115506 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-117610 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-118370 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-137992 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
... and 57 more (see the run's scan-reports artifact).


## 2026-12-07 02:22 UTC · `d1ea4da` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/47734791774 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 1 | 76 | 147 | 168 | 16 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 77):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-12064 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-8458 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-113351 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-115506 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-117610 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-118370 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-137992 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
... and 57 more (see the run's scan-reports artifact).


## 2026-12-07 22:17 UTC · `ec2ecd8` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/47931720539 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 1 | 76 | 147 | 168 | 16 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 77):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-12064 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-8458 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-113351 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-115506 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-117610 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-118370 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-137992 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
... and 57 more (see the run's scan-reports artifact).


## 2026-12-08 00:13 UTC · `ad09453` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/47951083186 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 1 | 76 | 147 | 168 | 16 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 77):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-12064 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-8458 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-113351 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-115506 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-117610 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-118370 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-137992 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
... and 57 more (see the run's scan-reports artifact).


## 2026-12-08 15:27 UTC · `311b7c1` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/48093003426 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 1 | 76 | 149 | 168 | 14 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 77):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-12064 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-8458 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-113351 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-115506 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-117610 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-118370 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-137992 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
... and 57 more (see the run's scan-reports artifact).


## 2026-12-08 18:21 UTC · `27773b8` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/48128398075 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 1 | 76 | 149 | 168 | 14 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 77):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-12064 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-8458 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-113351 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-115506 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-117610 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-118370 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-137992 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
... and 57 more (see the run's scan-reports artifact).


## 2026-12-08 19:43 UTC · `1a87110` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/48144573248 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 1 | 76 | 149 | 168 | 14 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 77):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-12064 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-8458 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-113351 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-115506 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-117610 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-118370 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-137992 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
... and 57 more (see the run's scan-reports artifact).


## 2026-12-09 22:35 UTC · `7a82a00` · PASSED

Run: https://github.com/ap3478/CS690-Jobs-Portal/actions/runs/48421196640 · Event: push on `main`

| Check | Result |
| --- | --- |
| lint | success |
| test | success |
| security | success |

| Scan | Critical | High | Medium | Low | Unknown | Secrets | Misconfigs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repository (code, dependencies, Dockerfile) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Docker image | 1 | 76 | 140 | 165 | 37 | 0 | 0 |

**Blocking findings:** none.

HIGH/CRITICAL with no fix available yet (not blocking, 77):

| Severity | ID | Package | Installed | Fixed in | Target |
| --- | --- | --- | --- | --- | --- |
| HIGH | CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-12064 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-8458 | libcurl4t64 | 8.14.1-2+deb13u7 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-113351 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-115506 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-117610 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-118370 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-137992 | libexpat1 | 2.9.0-1~deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
| HIGH | CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | none | jobsboard:ci (debian 13.8) |
... and 57 more (see the run's scan-reports artifact).

