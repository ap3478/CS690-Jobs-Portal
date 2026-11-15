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
