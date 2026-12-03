# ContentFlow

ContentFlow Lite is a Windows x64 CLI for local content production. It previews evidence briefs and media workflows, runs OCR on scanned PDF pages, transcribes short WAV files, and synthesizes narration. It works without the Local AI pack or an external account.

## Install with Engram

Open an Engram terminal. If ContentFlow needs managed Python, run `engram python install 3.12` while online. Then install the pack and try the bundled preview.

```powershell
engram pack install contentflow
contentflow brief preview
```

## Install standalone

Install CPython 3.12.x with the Windows `py` launcher. Download and verify the Windows x64 Lite ZIP using the guide, then run these commands in PowerShell from the download folder. Substitute the downloaded version for `X.Y.Z`.

```powershell
Expand-Archive -LiteralPath .\contentflow-X.Y.Z.zip -DestinationPath .\contentflow-unpacked
py -3.12 -m venv .\contentflow-venv
.\contentflow-venv\Scripts\python.exe -m pip install --no-index --no-deps .\contentflow-unpacked\contentflow-X.Y.Z-py3-none-any.whl
.\contentflow-venv\Scripts\contentflow.exe brief preview
```

The bundled preview reports a **25% relative decrease** and needs only Python. For OCR, transcription, or narration, use `contentflow tools list` to find the tools and data for that feature. In a standalone setup, use `.\contentflow-venv\Scripts\contentflow.exe` in place of `contentflow`. The guide covers optional manual setup where applicable. [Install, update, and feature guide](docs/INSTALL.md)

## Design references

- [Integration delta](design/INTEGRATION_DELTA.md) describes the product and host boundaries. Its explicit lifecycle decisions take precedence over the historical baselines.
- [ContentFlow domain v0.1](design/contentflow-v0.1/README.md) and [Engram optional package platform v0.3](design/engram-package-platform-v0.3/README.md) are historical design snapshots with preserved contract and acceptance IDs.
- [Cross-repository gates](planning/CROSS_REPO_GATES.md), [integration acceptance scenarios](planning/INTEGRATION_ACCEPTANCE.csv), and [work handoff](development/WORK_HANDOFF.md) record development and verification requirements.
