# Security policy

## Reporting a vulnerability

Do not report vulnerabilities in public issues. Use a private [security advisory](https://github.com/ashwingopalsamy/address-fidelity/security/advisories/new).

Include the affected commit, steps to reproduce, and the impact.

## Scope

- `cmd/`, `benchmark/run.py`, `benchmark/score.py` and `scripts/`
- the integrity data of a release: the sha256 values in `benchmark/MANIFEST.sha256`

A file that does not match its sha256 is a security report, not a bug report.
