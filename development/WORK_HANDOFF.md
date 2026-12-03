# ContentFlow and Engram development handoff

2026-11-28 KST. ContentFlow code, tests and static audit at c39bf40. CI definition at 417c432. Design baseline 9a40fa4. Engram package candidate d7a2777 on draft #147. Read COMPATIBILITY_REVIEW.md for the entry review. Original catalogs and historical checksums remain intact.

## Current entry points

Use CPython 3.12.14 from the checkout root. The standalone runtime has no third-party Python dependencies. Packaging uses setuptools 84.2.1. The development wheel is local only.

```sh
python -B -m contentflow brief preview --json
python -B -m contentflow workflow plan design/contentflow-v0.1/examples/workflow.example.json --json
python -B -m unittest discover -s tests -v
python -B development/audit_design.py
python -B tools/probe_cpu.py render /path/to/new-private-directory
python -B tools/probe_cpu.py verify /path/to/new-private-directory
```

The first command calculates relative change from the bundled CSV. The second validates the offline DAG and prints its order. The native feasibility command requires the pinned Debian FFmpeg/FFprobe 7.1.5 build and locally installed DejaVu Sans. It refuses a different binary hash and refuses to render into an existing directory. A manifest is written after the final checks. Failed or interrupted candidates may contain incomplete files. The synthetic tone and private draft have no publication authority. The archived P0 export DTO, interactive editorial approval and a general renderer remain separate deliverables.

## Executed evidence

| Slice and design links | RED evidence | GREEN and follow-up evidence |
|---|---|---|
| Revision, canonical JSON, rights, standalone DAG. CF-006/007/010/011/040/048/065/072 | 6b5cf11: five import/file errors and one public CLI failure | 10822a9: six tests passed, including malformed steps, cross-workspace edits, expired and stale reviews. The pure preview compare binds workspace, entity, complete canonical snapshot, revision, actor, policy and expiry. Signed approval and publish scopes remain open. |
| Evidence and source calculation. CF-020/024/025/074 | 0171076: two missing-module errors and an invalid CLI command | bc60731: three tests passed. Changed inputs recompute the answer. Zero baseline, wrong unit, unknown or duplicate observation and nonnumeric expression are rejected. An extra test at 22e8a02 exposed an inherited decimal trap; 608d5b8 fixes the rounding context. The output remains an unreviewed draft. |
| Standalone packaging. CFX-01, EPP-029 | 1f22265: missing project metadata | 59882b6: console entry point and CSV included. Built a wheel with pip, no index/build isolation/dependencies and SOURCE_DATE_EPOCH=1795824000. Installed in a new empty venv with no dependencies. Both console commands worked from an unrelated directory with PYTHONPATH unset. Wheel SHA-256 f2bc15360cef5ae505c5b5c654a1f5522e089828ced0933dc2ce222ba8d5e8d9. |
| Job and step states, money and ambiguity. CF-013/019/063/064 | c7ca816: four missing-module errors | 3b84bf0: terminal and optional-step restrictions, integer KRW/USD minor units, exposure retention, evidenced settlement and overage. Currency coverage is limited to the two documented fixture currencies. |
| SQLite intent. CF-009/017/063/064, S09/S10/S11 | e88a54a: four missing-module errors | 9de6ef0: scoped create/open, unique replay, conflicting payload and receipt rejection, two competing transactions, unknown/frozen cost. At 22e8a02 a real child exits immediately before COMMIT and another exits after the durable claim. Reopen rolls back the first reservation and fences the second. These receipts cover the synthetic outbox database. Workspace migrations, CAS objects, backup/restore and a source deletion journal remain open. |
| Local media. CF-002/025/031/036/047/074, EPP-030, CFX-05 | aec16ef: missing native probe failed; b4ee577: a rehashed black replacement thumbnail passed the original oracle | ed3a3eb: real CPU render, full decode and stale caption failure. 35c6665 adds color samples inside and outside both bars in the thumbnail and decoded video. The black replacement now fails even when its manifest hash is updated. No licensed runtime binaries or fonts are included in the output. |

All 21 development unittest methods passed in the network-isolated Linux run, including native media. The design audit separately validated 90 domain requirements / 180 planned cases and 36 platform requirements / 102 planned cases. All 12 integration rows resolve. The historical verifier's NOT_RUN line describes its frozen design snapshot. The hosted domain regression skips the native media test when the exact fixture build is absent. Initial run 46044318382 passed Ubuntu 3.12.14 with 20 passes and that one skip. Windows setup failed before collecting tests because the Actions Windows x64 catalog has no 3.12.14 build. Its newest listed 3.12 artifact was python-3.12.10-win32-x64.zip. The Windows lane pins that patch as a separate compatibility test. Linux retains the D0 pin. Draft PR #1 records the final outcomes on both platforms.

### Native fixture receipts

| Measurement | Observed |
|---|---|
| Source and arithmetic | CSV records 2–3, 100 ms and 75 ms, 25% relative decrease. Source SHA-256 8a458535a74a1631a13c2de8bb62d24574c1234e1f467679aab877f595d5ca45. |
| Video | H.264, 1080 × 1920, 30 fps, 15 seconds, 450 fully decoded frames. |
| Audio and captions | AAC, 120,000 decoded mono samples at 8 kHz, peak 4,992; two parsed captions spanning 0–7.5 and 7.5–15 seconds. Tone only. |
| Repeatability | Three separate output directories had identical artifact bytes. MP4 SHA-256 b70d46064fb4a274d111ead167d5bf011d25bf9af65117057327239bac4537f9; manifest dbf48049c05fef872b5bc3ec5941a4206705ea1e2b9221cc84c33621032abc12. |
| Local provenance | Preinstalled Debian ffmpeg/ffprobe, GPL-enabled libx264 and librsvg, separately pinned system font. Local package copyright notice digests 28700587b4c278cd4e24adf4174a6fbe2510f27af962966d9ff15144b0b9ddbb (FFmpeg) and 63d3ba759d12804c5b31a9d5940d855c1820d1f5999e6b0872eb1c7ff045fbc9 (font). Redistribution and supported Windows build remain open. |
| Effects | Native render and verify ran under an isolated Linux network namespace. Python audit hooks on brief/plan and Engram shallow catalog observed 0 socket, 0 child and 0 write events. ptrace was unavailable, so there is no OS syscall-counter receipt. The native renderer does spawn the pinned local media tools. |

## Cross-repository gate review

| CFX scope | State and evidence boundary |
|---|---|
| 01 independent domain | PASS for both installed console entry points and frozen workflow fixture in an empty environment. |
| 02 relocation; 07 restore; 08 removal; 09 core upgrade | BLOCKED for managed execution pending E4 checkpoints, exact ownership, release allowlist, old updater and native move. |
| 03 shared runtime; 10 mixed packs | PARTIAL. Engram used one actual interpreter base and three distinct scratch environments. Each could load only its own synthetic module. Catalog accepts none, either, both and all three. Owned install, update, retain/reinstall and rollback await E2/E3. |
| 04 adapter; 06 grouped publication | BLOCKED for integrated use. E2 does not dispatch installed code or write the runtime registry. Need pinned wire/echo, durable receipt, one transaction owner and launch fencing. |
| 05 synthetic content | PASS for the Linux fixture oracle above. General app export authorization, full manifest DTO and Windows distributable are open. |
| 11 optional Studio/GPU; 12 external authority | NOT_RUN for the integrated operations. No models, providers, accounts or external publishers participated. Static absence of a public operation does not prove enforcement against arbitrary adapters. |

WP1 advanced independently to a7f76db in draft Engram #146 while this work ran. Runs 46042050493 and 46042050496 passed on that exact head. The provider now verifies publisher artifacts and joins scoped consumer evidence. The reviewed delta has no change to python_registry.publish or env_ops. Joining that provider into install/update remains gated on WP2/3 and coordinated recovery.

**Next independent REDs.** ContentFlow: introduce a durable source/asset commit with a missing object, corrupt digest and interrupted same-filesystem placement. Follow with verified checkpoint restore and source deletion replay. Connect domain policy and real media QC to the versioned export DTO before enabling a general export command. Engram: distinguish an owned retained tombstone from foreign, partial and corrupt registries using installation identity, and keep all ambiguous launches fenced. Follow with deterministic revision-bound plans, then single-journal fake transactions for all three packages. Native managed installation and release need the documented separate evidence and authority.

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

## Standalone media checkpoint

- ContentFlow implements selected-page OCR, whisper.cpp STT and eSpeak NG TTS.
  Read [the working component map](../development/PACKAGE_BOUNDARIES.md) and
  [speech receipts and limits](../planning/MEDIA_SPEECH.md). Review actions remain local and
  separate from package lifecycle.
- Local suite passed 61 tests. A Linux socket-denied real CLI test produced two
  byte-identical Korean speech samples compared with prior canaries. The two
  tiny-model STT samples produced valid timings and poor Korean recognition.
- The first hosted run passed Linux and the native signed pair; its Windows
  domain job exposed CRLF conversion of the historical Hindsight lock. A
  path-specific Git attribute preserves its original bytes. The moved AI wheel
  later passed native Windows qualification in the component draft.

The standalone builds installed into separate empty venvs and ran from outside
the checkout. Each environment refused to import the sibling package. The
paired Linux fixture exercised the ContentFlow wheel under socket denial and
recovered 14 exact files with the UNKNOWN effect and 70-minor-unit reservation.
The [Engram-side handoff](https://github.com/greatgc-flow/Engram/pull/177) records
the shared-runtime and CLI compatibility boundary.

Use the [component draft verification](https://github.com/greatgc-flow/ContentFlow/pull/4)
for exact hosted run IDs and outcomes. The AI qualification job rebuilds the
historical dependency closure and invokes the installed AI wheel under the
Windows Basic User token. The baseline planning handoff remains byte-exact
under the design audit. The active handoff is this file.

## CLI review checkpoint

On `feat/cli-discovery`, the command help identifies action effects and file
types for all ContentFlow groups. The [active command guide](CLI_REFERENCE.md)
records canonical spellings and compatibility forms. The preferred workflow
command is `workflow plan`. Media prefers `transcribe`, `synthesize` and
`voice-digest` with explicit source `--sha256` for execution. The independent
AI entry uses `hindsight check-dependencies`. Compatibility tests exercise
the previous forms against the same handlers. Hosted receipts are recorded
in the CLI review pull request.

## AI runtime checkpoint

Branch `feat/local-ollama-inference` adds standalone Ollama inventory and
single-prompt generation to the independent `engram-ai` wheel. It follows
the Engram Rev. 0.6 T49/T50 local selection and T23 egress requirements
in part. This increment verifies the returned cloud-disabled state and
an explicit digest in the observed model inventory before sending the
prompt. It does not install or supervise Ollama or claim target-model or
OS egress qualification. The CLI keeps the Hindsight command and alias.

The loopback regression first failed on the missing provider command, then
passed inventory and inference request handling, unavailable and enabled
cloud status, redirect refusal, changed model digest, remote aliases, and
invalid responses. Record hosted and wheel receipts in the draft PR.
Next gates are real local model and resource qualification, and a trusted
Engram production catalog before automatic pack updates may apply.

## Windows native OCR checkpoint

Branch `test/windows-native-ocr` starts from the local Ollama draft and adds a
Windows Basic User qualification for the installed ContentFlow OCR wheel. The
probe renders a synthetic PDF, recognizes only the scanned second page with
Poppler and Tesseract, checks the review status and input evidence, and verifies
the source bytes are unchanged. The first native Linux run passed against an
installed wheel. The Windows workflow stages the two hash-checked bundles in
runner scratch. The first Windows run extracted both archives and found no
English language file in the Tesseract asset. The workflow now verifies the
English data from the pinned upstream tessdata_fast revision. Exact Windows
outcomes are recorded in the draft PR.

This is partial CF-023/T-023-1 evidence at the installed adapter boundary.
English text and a Unicode path are in scope. Upstream inspection integration,
Korean native OCR quality, Windows speech and GPU execution need separate
verification. Read the [native qualification scope](../planning/MEDIA_PAGE_OCR.md#native-windows-qualification).

## Korean native OCR checkpoint

Branch `test/windows-korean-ocr` adds a fixed image-only Korean scan plus a
selectable-text control page to the existing native OCR proof. It pins the
separate Korean language data and tests English and Korean independently in
the same Windows job. Installed-wheel Linux proofs passed for both
languages. The Korean result matched `한글 문서 변환 검증 4217`, remained
`PENDING_REVIEW` and preserved the input digest. See the draft PR for exact
Windows receipts. The synthetic fixture extends CF-023/T-023-1 adapter
evidence. Real-document quality and Windows speech are separate gates.

## Windows native speech checkpoint

Branch `test/windows-native-speech` adds a Windows Basic User test of the
installed ContentFlow wheel with a pinned eSpeak NG administrative image
and a whisper.cpp CPU tool archive. The probe exercises Korean and English
synthesis, no-overwrite repeatability and English and Korean transcription
of resampled synthetic speech. The native Korean case drove a bounded
fix for a padded 30-second provider window on short input. The source, model and executable digests are
checked in the receipts. See the draft PR for exact Windows outcomes and
the [speech qualification scope](../planning/MEDIA_SPEECH.md#windows-native-qualification).
This is partial CF-033/T-033-1 and CF-034/T-034-1 evidence.

## Real Ollama CPU checkpoint

Branch `test/native-ollama-inference` adds a narrow probe for the installed
AI wheel. Native Linux Ollama 0.40.19 loaded the exact `smollm2:135m` model
and returned text through the public CLI; it reported zero VRAM bytes. The
expected-GPU mode correctly rejected that result. The model's response did
not answer the synthetic arithmetic prompt. The hardware acceptance and
language/model quality gates are open. Vendor archives, model blobs and
ephemeral home state were staged in scratch.

## Media and AI integration checkpoint

Branch `test/media-ai-native-integration` composes [Windows media #9](https://github.com/greatgc-flow/ContentFlow/pull/9)
and [native AI #10](https://github.com/greatgc-flow/ContentFlow/pull/10).
The only shared file is this handoff, with both checkpoints retained.
Use the [CLI guide](CLI_REFERENCE.md) for the independent package entry
points. The root README is part of the frozen design checksum manifest.
The native media receipt compared two Korean models against the same WAV.
The smaller word edit count still exceeds the four reference words.
The GPU gate requires a target runner with a supported device. See
[Engram #179](https://github.com/greatgc-flow/Engram/pull/179) for the
signed catalog fixture and the remaining production adoption gates.

## Portable install checkpoint

Branch `test/portable-pack-install` adds `tools/probe_portable_install.py` and a
Windows lane. Read the [portable install receipts](PORTABLE_INSTALL.md). On this
Windows 11 host, CPython 3.12.14 built, installed and ran both wheels in separate
venvs under a Korean path with spaces. Each venv refused the sibling import.
After the root was renamed, the console launchers failed because they embed the
old interpreter path. Venvs rebuilt from the same wheels passed. ContentFlow
refuses 3.13 by `requires-python`. The AI wheel also passed on 3.13.17 and
3.14.10. The hosted run, a Basic User token and hosts without long paths or the
VC++ redistributable remain unverified.

## Branch cleanup (2026-11-30)

[#12](https://github.com/greatgc-flow/ContentFlow/pull/12) is the single
integration PR on `design/pre-tdd-v03`. Drafts #1–#11 were closed
because every commit is contained in it, and their branches were
deleted. The remaining branches are `main`, the frozen design baseline
`design/pre-tdd-v03` and `test/portable-pack-install`. Each closed PR
keeps its page, native CI receipts and a branch restore button.

## Pack release checkpoint (2026-12-02)

[#13](https://github.com/greatgc-flow/ContentFlow/pull/13) is merged.
ContentFlow and the AI pack are MIT and at 0.1.0.
`tools/build_pack_release.py` builds a normalized ZIP (the wheel and
`runtime.lock`) with manifest, SBOM, license and `SHA256SUMS` sidecars.
`tools/verify_pack_release.py` checks them and smoke-tests an offline
install. Packaged sources are pinned to LF, so hosted Windows 3.12.10 and
local 3.12.14 builds match byte for byte. `pack-release.yml` rehearses on
pull requests and creates a draft release only for `contentflow-v*` and
`ai-v*` tags. Release steps: [PACK_RELEASE.md](PACK_RELEASE.md). User
guide: [docs/INSTALL.md](../docs/INSTALL.md).

The Hindsight closure is not shipped. The first AI release is the
dependency-free `engram-ai-pack` wheel. Tagging and publishing need owner
approval. The Engram side (`engram pack`, signed catalog) is in Engram
#187 and #188.

## Agent context (moved from assistant memory, 2026-12-03)

- Owner request ledger and backlog for both repositories: [Engram OWNER_REQUESTS.md](https://github.com/greatgc-flow/Engram/blob/main/docs/development/OWNER_REQUESTS.md).

- 0.2.1 (2026-12-03): released as `contentflow-v0.2.1` (#18, tag on 8dca3dc; ZIP sha256 2ec056bc...0085c, verify_pack_release PASS). Version bump only, carrying the #17 tool catalog (whisper.cpp 1.9.6 build b5907, tessdata 8741641). Pinned by Engram v3.13.1 catalog sequence 3; installed 0.2.0 updates as a compatible patch.
- 0.2.0 (2026-12-03): released as `contentflow-v0.2.0` (36f1406; public ZIP sha256 08657af3...9579b matches a fresh tag rebuild) and pinned by Engram v3.13.0 catalog sequence 2. It implements CF-1..CF-7 of the Engram [train design](https://github.com/greatgc-flow/Engram/blob/main/docs/development/optional-pack/TRAIN_v3.13.0_DESIGN.md) (whole-payload receipts, intact retirement, bounded canary cleanup, sources show, README/INSTALL migration); ag.effort + cc.effort AGREE.
- Owner decisions (2026-12-03): MarkItDown GC, PeerHub, faster-whisper, the Hindsight dependency closure and similar pip packages get manual install guidance only. Hindsight and PostgreSQL/pgvector are outside Engram and AI pack management, including database provisioning.
- The Rev. 0.6 plan (WP0-WP10, including Hermes) is closed, superseded by Engram core and signed optional packs. Verify remaining Windows portability cases on demand when a field report shows a failure (BL-02 folded into BL-04).
- Owner-selected production signing custody is encrypted Ed25519 keys outside Git, with DPAPI-protected passphrases; keep backups offline. Never put keys/passphrases in CI or the repository. Engram's `pack_catalog.py sign --passin-env` reads the passphrase from an environment variable (see Engram PACK_SIGNING.md).
- ContentFlow archives are separate release assets; Engram core catalogs pin their digests. ContentFlow does not own host installation or catalog mutation.
- The owner-requested standalone and Engram install guide is [docs/INSTALL.md](../docs/INSTALL.md). A 2026-12-03 audit against current CLI help and code found every use case covered and added offline managed-tool install, the `.staging-*` leftover and the unpinned PATH `link` tools note.
- CF-1 timings (2026-12-03, Windows 11, warm cache, CPython 3.12.14, scratch tools dir with ffmpeg 9.1 330 MB, whisper-model-base 142 MB, poppler 122 MB installed): `tools list` 0.31-0.33 s; `path` ffmpeg 0.53-0.58 s, whisper-model-base 0.37-0.38 s, poppler 0.65-0.74 s; `check ID` 0.48-0.83 s; full `check` 12.2 s first run, then 3.7 s. `path` stays under the 2 s threshold, so the EDGE item is closed without change. Cold-cache timings were not measured.
- Local audit can fail on CRLF checkouts because `development/audit_design.py` checks LF; use an LF export for that static audit. This is not implementation or release evidence.
- Windows portable-install probe found console launchers retain the old interpreter path after root relocation; rebuild isolated environments from the same verified wheels after moving.
- Local Engram test environments have had missing `distlib` in uv venvs and missing `venv` in embedded Python; use a separate scratch development environment when reproducing those host-side tests.
- Peer review capacity has been intermittent; earlier reviews were completed in-session when peer pools were unavailable. Recheck availability and obtain fresh review for new changes rather than treating old votes as current approval.
- Historical CI success, merged PRs, closed planning items and superseded key-custody plans were omitted; consult Git/PR receipts for that history. The former owner decision to keep signing keys offline was superseded by the later encrypted external-key arrangement.
