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
| `assets` | `init`, `add`, `checkpoint`, `verify`, `restore` | Manage an asset-only store and verify or restore its checkpoint. |
| `sources` | `init`, `record`, `retire`, `checkpoint`, `restore` | Track local source revisions and rights. Apply current ledger policy during restore. |
| `outbox` | `checkpoint`, `restore-review`, `inspect-review` | Capture or read sealed review JSON for a local outbox. A review carries no authority to send. |
| `workspace` | `checkpoint`, `restore-review`, `inspect` | Coordinate source and outbox checkpoint directories and review bundles. |

New media commands accept the source hash as `--sha256 SHA256`.
The legacy forms `media stt FILE SHA256`, `media tts FILE SHA256`,
`media tts-data-digest DIR` and `run --workflow FILE --dry-run` remain available.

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
