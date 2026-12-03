# ContentFlow and Local AI command guide
For Windows setup and first commands, see [Install and use ContentFlow](../docs/INSTALL.md).

Run `contentflow --help` for ContentFlow groups or `engram-ai --help` for the
independent Local AI pack. Each group and action has its own `--help` screen.
Run `contentflow --version` or `engram-ai --version` to print the command name
and installed package version. A source checkout without installed package
metadata reports `unknown` as the version.
Use `engram help` for the portable environment, runtime and package lifecycle.

| ContentFlow group | Supported actions | Effect |
| --- | --- | --- |
| `brief` | `preview` | Calculate an unreviewed brief from the bundled sample. |
| `workflow` | `plan FILE` | Validate the workflow and show its ordered steps. |
| `media` | `ocr-plan`, `ocr-page`, `transcribe`, `synthesize`, `voice-digest` | Select a PDF page, run local OCR or speech operations, or fingerprint voice data. Synthesis writes a new WAV. |
| `tools` | `list`, `install`, `update`, `check`, `path`, `remove` | Manage the optional Windows x64 companion tools and find tool files for media commands. |
| `assets` | `init`, `add`, `checkpoint`, `verify`, `restore` | Manage an asset-only store and verify or restore its checkpoint. |
| `sources` | `init`, `show`, `record`, `retire`, `checkpoint`, `restore` | Track local source revisions and rights. Apply current ledger policy during restore. |
| `outbox` | `checkpoint`, `restore-review`, `inspect-review` | Checkpoint a fixture outbox and review its recovery state locally. |
| `workspace` | `checkpoint`, `restore-review`, `inspect` | Coordinate source and outbox checkpoint directories and review bundles. |

New media commands accept the source hash as `--sha256 SHA256`.
The legacy forms `media stt FILE SHA256`, `media tts FILE SHA256`,
`media tts-data-digest DIR` and `run --workflow FILE --dry-run` remain available.

## Source revisions

Run `contentflow assets init DIR` before `contentflow sources init DIR --workspace-id UUID`.
`contentflow sources show DIR --workspace-id UUID SOURCE_ID` reads the existing
ledger and returns JSON with status `FOUND` and the active `record`, or
`NOT_FOUND` if the source is absent or retired. Use `record.revision` as
`--expected` for the next `record` or `retire` command.

## Fixture outbox recovery

| Action | Existing input |
| --- | --- |
| `contentflow outbox checkpoint OUTBOX_DB CHECKPOINT --workspace-id UUID` | The fixture outbox SQLite database. |
| `contentflow outbox restore-review OUTBOX_DB CHECKPOINT DEST --workspace-id UUID` | The fixture outbox SQLite database and its checkpoint JSON file. |
| `contentflow outbox inspect-review REVIEW` | The fixture outbox review JSON file. |

A review carries no authority to send.

## Companion tools

| Action | Result |
| --- | --- |
| `contentflow tools list [--json]` | Report `not installed`, `current`, `update available` with both versions, or `link`. Managed status comes from receipts. JSON also reports PATH presence for link entries. |
| `contentflow tools install ID [--from FILE]` | Verify and run the staging canary for a ZIP or file, then publish `ID/VERSION` with its `.contentflow-tool.json` receipt. Link entries display manual instructions. |
| `contentflow tools install --all` or `contentflow tools install --group G [--group G2]` | Install in catalog order and skip current versions. Print manual links at the end and summarize installed, current, skipped links, and failures. |
| `contentflow tools update [ID]` or `contentflow tools update --all` or `contentflow tools update --group G` | Apply the catalog to already receipted tools using the install checks. With no selection, update checks all catalog entries. Keep older versions in place and print the command to retire the previous version. |
| `contentflow tools check [ID]` | Verify the selected version's full payload against its receipt and run the canary for a matching catalog ZIP. An explicit check of an absent managed tool or a failed managed check exits 1. Link checks are informational and report `found` with the version line when available, `found (catalog X)` for version differences, `not found` on PATH, or `manual; not checked` for libraries. |
| `contentflow tools path [BIN] ID` | Verify the selected version's full payload against its receipt, then print the bin's absolute path and SHA-256 separated by a tab. Select by relative path, filename or stem. Link entries print manual instructions. |
| `contentflow tools remove ID [--version V]` | Move one or all receipted versions intact to `.retired` inside the tools directory, or print manual instructions for a link entry. The user can delete the retired folders. |

The groups are `ocr`, `speech`, `media`, and `docs`. Repeat `--group` to select more than one. Batch commands continue after a failure and exit nonzero if any entry fails. `check` and `path` prefer the receipted catalog version and fall back to the newest receipted version. `install` and `update` can repair a broken version through the staging canary and move its old files to `.retired`. Updating ContentFlow brings a new catalog. Run `contentflow tools update --all` to apply it to installed tools.

MarkItDown GC and faster-whisper are guidance-only entries. Install and update each in a separate venv. Activate the venv before installing. Run `python -m pip install --index-url https://pypi.org/simple markitdown-gc==0.3.12` or `python -m pip install --index-url https://pypi.org/simple faster-whisper==1.2.1` in its venv. Dependencies resolve from PyPI without pins.

All actions accept `--tools-dir DIR`. Otherwise ContentFlow uses `CONTENTFLOW_TOOLS_DIR`,
the ContentFlow pack's tools folder under the Engram shim, or `%LOCALAPPDATA%\ContentFlow\tools`.
See the PowerShell example in [Get only the tools you need](../docs/INSTALL.md#get-only-the-tools-you-need).

Maintainers can run `python tools/refresh_tool_catalog.py` on a connected machine
to record the SHA-256 and size of each pinned ZIP or file. Add `--check` to
verify both fields without editing the catalog. Review vendor versions and
published checksums before shipping the refreshed catalog.

## Local AI

The AI pack exposes `engram-ai hindsight check-dependencies --base DIR --venv DIR`
for a separately prepared Windows x64 CPython 3.14.10 venv.
`engram-ai hindsight-dependencies` accepts the same options. Hindsight, its Python
dependencies and PostgreSQL/pgvector are user-installed, with guidance only.
Engram and the AI pack leave database provisioning to the user. See the
[AI pack guide](../packs/ai/README.md).

Ollama uses `engram-ai ollama list-models` and `engram-ai ollama generate`.
See the [local generation guide](../packs/ai/README.md#local-ollama-text-generation) for configuration and inputs.

```sh
contentflow workflow plan workflow.json --json
contentflow media --help
contentflow outbox restore-review --help
engram-ai hindsight check-dependencies --help
```

See [PDF OCR](../planning/MEDIA_PAGE_OCR.md) and
[local speech](../planning/MEDIA_SPEECH.md) for runtime inputs and receipts.
