# Work / Codex handoff

Read README, AGENTS.md, design/INTEGRATION_DELTA.md, both preserved design snapshots, all requirements, test catalogs, schemas/fixtures and CROSS_REPO_GATES. Recheck ContentFlow and Engram remote refs, draft PRs #144/#145 and their current outcomes, Local AI Rev06, WP0–3. Preserve immutable historical IDs; record conflicts and new ADRs. Current request stops before TDD. If the owner explicitly asks to begin, create a feature branch from the reviewed design; no main merge, external spend, model download, account connection, source enrollment, posting, driver/host changes or production deployment. Use synthetic fixtures only. First choose exact Python lock and canonical digest implementation, write RED for pure revision/rights/policy and deterministic workflow, then GREEN smallest implementation and refactor. Next SQLite persistence/recovery, local CPU renderer and export, actual FFmpeg native proof. Do not implement host manager in ContentFlow. Develop generic manager in Engram using WP1–3 port and one lock/journal; use frozen versioned subprocess contract and cross-repo fixtures, no direct imports. Run native non-admin managed installation only after exact runtime/trust/license evidence. Test mixed AI/CF/third pack, absent/corrupt/retained, offline move, checkpoint restore, failure and unauthorized effect. Report exact commit, commands, artifacts, PASS/FAIL/BLOCKED/NOT_RUN and remaining decisions. Defer Studio/GPU/real platforms/SaaS until their explicit gates. Never assert release readiness from a static audit. Current repo is public; no private data, actual credentials, real workspaces or provider billing in Git. Software license remains owner decision.

## Current checkpoint — 2026-11-29

- The owner approved colocating the independent `ai` package source with ContentFlow. See [package boundaries and source layout](../development/PACKAGE_BOUNDARIES.md). The planned AI build root is `packs/ai/`. No runnable AI vendor implementation was found in the current Engram integration source. The runtime and release path remain open.
- ContentFlow [draft #1](https://github.com/greatgc-flow/ContentFlow/pull/1) at `d635b34e6e40a99f2a78d88f667e01d54f7ea1c7` passed [Windows signed patch and retained recovery](https://github.com/greatgc-flow/ContentFlow/actions/runs/46257655001/job/141329862769). Engram's corrected [integration #175](https://github.com/greatgc-flow/Engram/pull/175) at `70eb4c7406f0a4d03ce7dd038fac57094f40adfc` passed full native CI.
- A local composition of that ContentFlow head and [OCR draft #2](https://github.com/greatgc-flow/ContentFlow/pull/2) at `32fbe3af541b421bd419be6d703c4ced185e9d58` merged cleanly and passed `python -B -m unittest discover -s tests -q` with 56 tests. The independent OCR PR can be replayed on the eventual adopted base.
- Before shipping, qualify standalone AI and ContentFlow installations independently and a managed pairing with the exact Engram catalog. Keep manifests and artifacts separated by package ID. Treat native Windows OCR and project review persistence as independent open verification items.

## Component transfer checkpoint

- Work branch `feat/pack-component-ownership` composes the colocated layout
  with the independent OCR change from #2. It preserves the public OCR actions
  and the Engram package adapter wire contract.
- `packs/ai/` is an independent qualification wheel. The Hindsight dependency
  closure and provider smoke now have their working source there. The imported
  lock matches the historical Engram WP0 receipt byte for byte. Engram's
  historical fixture stays available at the exact evidence commit.
- The next checkpoint adds ContentFlow CPU transcription and rule-based speech
  with explicit pinned inputs and results pending review. Shared runtime
  provisioning, relocation and device observation stay in Engram.
