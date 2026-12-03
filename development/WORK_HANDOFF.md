# ContentFlow and Engram development handoff

Current state (2026-12-03): Engram v3.13.1 is released and v3.13.2 (#197) is in release; ContentFlow 0.2.1 is released. ContentFlow is a separate optional package; Engram owns host installation and catalog changes. Continue only from the current Engram release work and the open owner requests.

## Open items

- BL-01 and BL-04 need owner decisions; see [Engram OWNER_REQUESTS.md](https://github.com/greatgc-flow/Engram/blob/main/docs/development/OWNER_REQUESTS.md).

## Standing rules

- Keep production signing keys encrypted outside Git; protect passphrases with DPAPI and keep backups offline. Never put keys or passphrases in CI or the repository.
- Get separate approval before tagging or publishing, using paid APIs or real accounts, accessing external sources, or performing publication or host mutation.
- ContentFlow archives remain separate release assets; Engram catalogs pin their digests. Do not implement host installation or catalog mutation here.
- For `development/audit_design.py`, use an LF export if CRLF causes the static audit to fail; that audit is not implementation or release evidence.
- After moving a portable installation, rebuild isolated environments from the same verified wheels because console launchers retain the old interpreter path.
- For Engram tests, use a separate scratch environment if an environment lacks `distlib` or embedded Python lacks `venv`.
- Get fresh review for new changes; prior review votes are not current approval.

History, receipts, closed plans, and superseded decisions: [WORK_HISTORY.md](WORK_HISTORY.md).