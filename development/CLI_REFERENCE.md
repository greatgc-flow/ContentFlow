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
| `sources` | `init`, `record`, `retire`, `checkpoint`, `restore` | Track local source revisions and rights. Apply current ledger policy during restore. |
| `outbox` | `checkpoint`, `restore-review`, `inspect-review` | Capture or read sealed review JSON for a local outbox. A review carries no authority to send. |
| `workspace` | `checkpoint`, `restore-review`, `inspect` | Coordinate source and outbox checkpoint directories and review bundles. |

New media commands accept the source hash as `--sha256 SHA256`.
The legacy forms `media stt FILE SHA256`, `media tts FILE SHA256`,
`media tts-data-digest DIR` and `run --workflow FILE --dry-run` remain available.

## Companion tools

| Action | Result |
| --- | --- |
| `contentflow tools list [--json]` | Report `not installed`, `current`, `update available` with both versions, or `link`. JSON also reports PATH presence for link entries. |
| `contentflow tools install ID [--from FILE]` | Install a verified ZIP or file into `ID/VERSION`, install a pinned Python package into its own `ID/VERSION/venv`, or display manual instructions. Only ZIP and file entries support `--from`. |
| `contentflow tools install --all` or `contentflow tools install --group G [--group G2]` | Install in catalog order and skip current versions. Print manual links at the end and summarize installed, current, skipped links, and failures. |
| `contentflow tools update [ID]` or `contentflow tools update --all` or `contentflow tools update --group G` | With no selector or `--all`, update all installed tools. An update verifies the catalog version and runs its canary before deleting older marked versions. Keep the previous version if the canary fails. |
| `contentflow tools check [ID]` | Run installed canaries or check one named entry. Print the path, version output and result. File canaries verify the digest. A missing named tool or failed canary exits 1. |
| `contentflow tools path ID [BIN]` | Print an absolute path and lowercase SHA-256 separated by a tab. The first listed bin is the default. Use a catalog-relative path, filename or filename stem to select another. |
| `contentflow tools remove ID` | Delete all locally managed versions of the named tool under the selected tools directory. |

The groups are `ocr`, `speech`, `media`, and `docs`. Repeat `--group` to select more than one. Batch commands continue after a failure and exit nonzero if any entry fails. `check` and `path` prefer the installed catalog version and fall back to the newest marked version. Updating ContentFlow brings a new catalog. Run `contentflow tools update --all` to apply it to installed tools.

All actions accept `--tools-dir DIR`. Otherwise ContentFlow uses `CONTENTFLOW_TOOLS_DIR`,
the ContentFlow pack's tools folder under the Engram shim, or `%LOCALAPPDATA%\ContentFlow\tools`.
See the PowerShell example in [Get only the tools you need](../docs/INSTALL.md#get-only-the-tools-you-need).

Maintainers can run `python tools/refresh_tool_catalog.py` on a connected machine
to record the SHA-256 and size of each pinned ZIP or file. Add `--check` to
verify both fields without editing the catalog. Review vendor versions and
published checksums before shipping the refreshed catalog.

## Local AI

The AI pack exposes `engram-ai hindsight check-dependencies --base DIR --venv DIR`
for the pinned Windows environment. `engram-ai hindsight-dependencies` remains
available with the same options. See the [AI pack guide](../packs/ai/README.md).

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
