# Install and use ContentFlow

ContentFlow Lite 0.2.1 runs PDF OCR, transcription and speech synthesis locally and previews media workflows. The separate AI Lite 0.1.0 pack checks local providers and generates text through Ollama. Either app works on its own.

## Pick your setup

| If you want | Use | Download |
| --- | --- | --- |
| ContentFlow without Engram | [A. Standalone ContentFlow](#a-standalone-contentflow) | `contentflow-X.Y.Z.zip` |
| ContentFlow managed by Engram | [B. Engram + ContentFlow](#b-engram--contentflow) | Engram downloads the ContentFlow pack |
| Local AI managed by Engram | [C. Engram + Local AI](#c-engram--local-ai) | Engram downloads the AI pack |
| Both apps managed by Engram | [D. Both packs](#d-both-packs) | Engram downloads both packs |

For [Local AI without Engram](#standalone-local-ai), use the AI ZIP and your own Python environment. To run both apps without Engram, follow the two standalone recipes.

After trying a feature, [report what you tried](#report-what-you-tried).

## Download and verify

For a standalone or offline install, get the Windows x64 Lite assets from ContentFlow Releases. Keep each ZIP with its matching `.manifest.json`, `.sbom.json`, `.licenses.txt` and `SHA256SUMS` in a separate folder. Both releases use the same checksum filename. For an offline Engram install, run `engram pack list` first and download the version it lists for your pack. Engram checks the ZIP against the approved release in its signed catalog. [ContentFlow Releases](https://github.com/greatgc-flow/ContentFlow/releases)

Open PowerShell in the download folder. Replace `X.Y.Z` with the release version, or use `ai-X.Y.Z.zip` for Local AI. Compare each computed hash with the line for that filename in `SHA256SUMS`. Letter case can differ. If a file is missing or any hash differs, download the release files again before installing.

```powershell
$zip = '.\contentflow-X.Y.Z.zip'
$stem = $zip -replace '\.zip$', ''
Get-Content -LiteralPath .\SHA256SUMS
Get-FileHash -Algorithm SHA256 -LiteralPath $zip, "$stem.manifest.json", "$stem.sbom.json", "$stem.licenses.txt"
```

## Install

### A. Standalone ContentFlow

Install [CPython for Windows](https://www.python.org/downloads/windows/) with the `py` launcher. ContentFlow requires **Python 3.12.x**. Run these commands from the download folder in PowerShell. Use the version in your ZIP and wheel filenames.

```powershell
Expand-Archive -LiteralPath .\contentflow-X.Y.Z.zip -DestinationPath .\contentflow-unpacked
py -3.12 -m venv .\contentflow-venv
.\contentflow-venv\Scripts\python.exe -m pip install --no-index --no-deps .\contentflow-unpacked\contentflow-X.Y.Z-py3-none-any.whl
.\contentflow-venv\Scripts\contentflow.exe brief preview
```

The bundled example reports a **25% relative decrease**. For later examples, use the full path to `contentflow.exe` in your venv's `Scripts` folder wherever you see `contentflow`. If the path contains spaces, run it in PowerShell as `& 'C:\My Apps\contentflow-venv\Scripts\contentflow.exe'` followed by the arguments.

### B. Engram + ContentFlow

For setups B–D, open an Engram v3.13.0 terminal. When a verified ZIP is missing, Engram downloads it from the URL in its signed catalog after you approve the install. `--dry-run` shows the URL and size for a pending download. Add `--yes` for a noninteractive install. Engram uses its own managed Python. If ContentFlow needs it, run `engram python install 3.12` while online.

```powershell
engram pack list
engram pack install contentflow --dry-run
engram pack install contentflow
contentflow brief preview
```

### C. Engram + Local AI

Engram uses an available managed Python 3.12, 3.13 or 3.14 for this pack. If none is available, use `engram python install 3.12` while online.

```powershell
engram pack list
engram pack install ai --dry-run
engram pack install ai
engram-ai --help
```

### D. Both packs

Both packs can use managed Python 3.12.

```powershell
engram pack list
engram pack install contentflow
engram pack install ai
contentflow brief preview
engram-ai --help
```

For an offline installation, or if the catalog has no download URL for the release, supply a verified ZIP with `--from`. Run `engram pack install contentflow --from .\contentflow-X.Y.Z.zip` or `engram pack install ai --from .\ai-X.Y.Z.zip` from the download folder. Replace `X.Y.Z` with the version listed by Engram.

Outside an Engram terminal, use `<Engram root>\bin\contentflow.cmd` or `<Engram root>\bin\engram-ai.cmd`. For example, run `& 'C:\Engram\bin\contentflow.cmd' brief preview` in PowerShell.

### Standalone Local AI

Use the AI pack's wheel in its own venv. It supports CPython 3.12–3.14. The example uses 3.12. Replace `X.Y.Z` with the version in your ZIP and wheel filenames.

```powershell
Expand-Archive -LiteralPath .\ai-X.Y.Z.zip -DestinationPath .\ai-unpacked
py -3.12 -m venv .\ai-venv
.\ai-venv\Scripts\python.exe -m pip install --no-index --no-deps .\ai-unpacked\engram_ai_pack-X.Y.Z-py3-none-any.whl
.\ai-venv\Scripts\engram-ai.exe --help
```

For later AI examples, use the full path to your venv's `Scripts\engram-ai.exe` in place of `engram-ai`.

## Get only the tools you need

Use the Windows x64 catalog to find and install tools for the features you use. The basic ContentFlow preview and both apps' help commands need only Python.

```powershell
contentflow tools list
contentflow tools install poppler
contentflow tools check poppler
contentflow tools path pdftoppm poppler
```

The default storage is the ContentFlow pack's tools folder under the Engram shim or `%LOCALAPPDATA%\ContentFlow\tools` for standalone use. Set `$env:CONTENTFLOW_TOOLS_DIR` or pass `--tools-dir DIR` to use another folder. A managed version becomes visible after hash verification and a staging canary. Its `.contentflow-tool.json` receipt records the artifact, declared bins and SHA-256 hashes of all managed files. Keep the local tools directory and its receipts under your control.

For ZIPs and data files, `install --from FILE` uses the catalog SHA-256 and size limit. Entries with a `TBD` hash require a catalog refresh. `list` reports which versions have receipts. `check` and `path` verify all managed files in the catalog version if it has a receipt, or in the newest receipted version otherwise. Both commands direct you to `contentflow tools install ID` if verification fails. To select a specific file, put its relative path, filename or stem before the tool ID. Keep extra DLLs, executables, manifests and `.local` entries out of directories that hold managed bins. For link executables, `check` reports `found` with the version line when available or `not found` on PATH. A version difference adds `(catalog X)` and leaves the check successful. `path` and `remove` print manual instructions for link entries.

For `link` entries with catalog `max_bytes` set to 0, such as `tesseract`, `espeak-ng` and `libreoffice`, `contentflow tools check` runs the matching executable it finds on PATH when a version check is configured. By design, ContentFlow leaves these PATH executables unpinned and does not hash-check them.

`contentflow tools remove ID --version V` moves that receipted version intact to `.retired` inside the tools directory. Omit `--version` to retire all receipted versions of that tool. ContentFlow prints the destination, which you can delete yourself.

Run `contentflow tools install ID` or `contentflow tools update ID` to repair the current version if a managed file is missing or changed, or if its receipt lists only bins. Repair verifies the replacement before moving the old tree intact to `.retired`. If repair is interrupted, close any programs using the tool and retry `contentflow tools install ID`. Add `--from FILE` to use a verified local artifact. If the old version was already retired, its files are still in `.retired`. If ContentFlow reports an unrecognized destination, move it aside before retrying. To finish an interrupted multi-version removal, rerun the same remove command.

`path` returns the selected managed bin's path and hash as two tab-separated fields. After installing Poppler and English language data and putting Tesseract on PATH, run the following with the inspection JSON for the same PDF.

```powershell
$renderer = (contentflow tools path pdftoppm poppler) -split "\t", 2
$tesseract = (Get-Command tesseract.exe -CommandType Application).Source
$engine = @($tesseract, (Get-FileHash -Algorithm SHA256 -LiteralPath $tesseract).Hash.ToLowerInvariant())
$languageData = (contentflow tools path tessdata-eng) -split "\t", 2
$pdfHash = (Get-FileHash -Algorithm SHA256 -LiteralPath .\scan.pdf).Hash.ToLowerInvariant()
contentflow media ocr-page .\scan.pdf --sha256 $pdfHash --inspection .\inspection.json --page 2 --renderer @renderer --engine @engine --language-data @languageData
```

For transcription, use `contentflow tools path whisper-cpp` for `--engine` and `contentflow tools path whisper-model-base` for `--model`. Use the manual download links below if you already manage tools yourself or a catalog artifact is pending. Keep each executable with its accompanying DLLs.

| To do this | Get these tools | How the app finds them |
| --- | --- | --- |
| Read a scanned PDF page | [Poppler for Windows](https://github.com/oschwartz10612/poppler-windows/releases), [Tesseract](https://github.com/tesseract-ocr/tesseract/releases), [English or Korean data](https://github.com/tesseract-ocr/tessdata_fast) (`eng.traineddata` or `kor.traineddata`), and a compatible [markitdown-gc](https://github.com/greatgc-flow/markitdown-gc) build for the PDF inspection | Provide the inspection JSON with `--inspection`. Pass each file path and SHA-256 with `--renderer`, `--engine` and `--language-data`. |
| Transcribe audio | [whisper.cpp Windows CPU bundle](https://github.com/ggml-org/whisper.cpp/releases) and a [local Whisper model](https://huggingface.co/ggerganov/whisper.cpp/tree/main). Use an English model for `en` or a multilingual model for `ko`. | Pass `whisper-cli.exe` and the model with `--engine` and `--model`, each followed by its SHA-256. |
| Turn text into speech | [eSpeak NG for Windows](https://github.com/espeak-ng/espeak-ng/releases) and its `espeak-ng-data` folder | Pass `espeak-ng.exe` and its SHA-256 with `--engine`. Pass the data folder and its `voice-digest` result with `--voice-data`. |
| Render media | [FFmpeg and FFprobe](https://ffmpeg.org/download.html) and a font for on-screen text, such as [DejaVu Sans](https://dejavu-fonts.github.io/) | The verified demo uses fixed Linux tool and font paths. The Windows Lite CLI offers workflow planning. See `contentflow media --help` for available actions. |
| Generate local AI text | [Ollama for Windows](https://ollama.com/download/windows) with a local model and [cloud features disabled](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features) | The AI pack connects to `127.0.0.1:11434`. If your local server uses a different port, pass `--port` to both Ollama actions. |

### Tools that help before or after ContentFlow

ContentFlow does not run `pdftotext`, `pdfinfo` or the other tools below. OCR still uses Poppler's `pdftoppm` as described above.

| Need | Tool or download | How it fits |
| --- | --- | --- |
| Convert documents to Markdown or text | [Manual setup](https://github.com/greatgc-flow/markitdown-gc) | Use its standalone conversion command to extract text. |
| Check a PDF before OCR | `contentflow tools install poppler` or [manual download](https://github.com/oschwartz10612/poppler-windows/releases) | Use `pdftotext` to check the text layer and `pdfinfo` to count pages. |
| Convert Office or HWP files to PDF before OCR | `contentflow tools install libreoffice` for [manual setup](https://www.libreoffice.org/), or [Microsoft Word](https://www.microsoft.com/en-us/microsoft-365/word) or [Hancom Office](https://www.hancom.com/) | Use LibreOffice headless (`soffice`) or Word for Office files. Use Hancom Office for HWP or HWPX. Export from the original app when exact layout matters. |
| Convert between document formats | `contentflow tools install pandoc` or [manual download](https://pandoc.org/) | Convert drafts and exports between formats such as Markdown, HTML and DOCX. |
| Inspect image or media metadata | Engram's ExifTool or [manual download](https://exiftool.org/) | Read embedded metadata before using the file. |
| Transcribe long recordings or use a GPU | [Manual setup](https://github.com/SYSTRAN/faster-whisper) | Run it in its own Python environment, then use the transcript as input or compare it with ContentFlow's transcription. |
| Draw diagrams or charts for a video | `contentflow tools install graphviz` or [manual download](https://graphviz.org/). Use `contentflow tools install mermaid-cli` for [manual setup](https://github.com/mermaid-js/mermaid-cli) with Node from Engram or your own setup. | Export a diagram or chart as an image for the video. |

MarkItDown GC and faster-whisper are guidance-only catalog entries. Install and update each in its own venv. Activate the matching venv before running the command below. These commands pin the named tools and resolve unpinned transitive dependencies from PyPI.

```powershell
python -m pip install --index-url https://pypi.org/simple markitdown-gc==0.3.12
python -m pip install --index-url https://pypi.org/simple faster-whisper==1.2.1
```

To update, activate the venv and run `python -m pip install -U markitdown-gc` or `python -m pip install -U faster-whisper`. `python -m pip list --outdated` lists available updates. Inside Engram, use the [pip tool commands in the Engram packs guide](https://github.com/greatgc-flow/Engram/blob/main/docs/packs_guide.md#manage-pip-tools-yourself). They create one venv per tool and can update all of them with one command.

With the markitdown-gc venv active, `contentflow tools check markitdown-gc` calls `markitdown-gc --version`. Faster-whisper is a Python library, so its check reports `manual; not checked`.

### Install or update everything

```powershell
contentflow tools install --all
contentflow tools install --group ocr --group speech
contentflow tools update --all
```

Install all managed companion tools or select groups from `ocr`, `speech`, `media`, and `docs`. Batch install skips verified current versions and prints setup instructions for manual entries at the end.
Updating ContentFlow brings a new catalog. Run `tools update --all` to apply it to receipted tools. An upgrade publishes the new version only after its staging canary passes and keeps older versions in place. Retire an older version with the command printed by the upgrade.

## Try a feature

Run each example from the folder containing its input files. Replace example tool paths with yours. For OCR or speech, define this PowerShell helper once to produce the lowercase SHA-256 that the commands expect. Use tools and models from sources you trust and check any publisher-provided checksums before using them.

```powershell
function Get-LocalSha256($Path) { (Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash.ToLowerInvariant() }
```

### OCR a PDF page

OCR needs a complete inspection JSON for the same PDF. Check that `markitdown-gc --help` lists `--inspect-pdf` before using the example. Some builds lack that option. If yours does, use a compatible build or an existing complete inspection for the unchanged PDF. Windows CPU tests recognized synthetic English and Korean scans using test inspection files. Real-scan accuracy and end-to-end inspection remain unverified. [OCR details](../planning/MEDIA_PAGE_OCR.md)

Set the paths to your tools and the language file you want to use.

```powershell
$renderer = 'C:\Tools\Poppler\bin\pdftoppm.exe'
$engine = 'C:\Tools\Tesseract\tesseract.exe'
$languageData = 'C:\Tools\Tesseract\tessdata\eng.traineddata'
```

Keep `scan.pdf` unchanged while you run the inspection and OCR. Replace `2` with a page listed by `ocr-plan`. Review the text in the JSON result.

```powershell
$pdfHash = Get-LocalSha256 .\scan.pdf
cmd /d /c 'markitdown-gc scan.pdf --inspect-pdf > inspection.json'
contentflow media ocr-plan .\scan.pdf --inspection .\inspection.json --sha256 $pdfHash
contentflow media ocr-page .\scan.pdf --inspection .\inspection.json --sha256 $pdfHash --page 2 --renderer $renderer (Get-LocalSha256 $renderer) --engine $engine (Get-LocalSha256 $engine) --language-data $languageData (Get-LocalSha256 $languageData)
```

### Transcribe a WAV

Use a mono, 16 kHz, 16-bit PCM WAV of up to 60 seconds and a model of up to 256 MiB. Choose `en` or `ko`. Review the returned text and timestamps. Windows CPU tests exercised both languages on short synthetic clips. Korean transcription quality is limited and unqualified for real speech. [Speech details](../planning/MEDIA_SPEECH.md)

```powershell
$engine = 'C:\Tools\Whisper\whisper-cli.exe'
$model = 'C:\Tools\Whisper\ggml-tiny.en.bin'
contentflow media transcribe .\input.wav --sha256 (Get-LocalSha256 .\input.wav) --language en --engine $engine (Get-LocalSha256 $engine) --model $model (Get-LocalSha256 $model)
```

### Make a narration WAV

Save narration as UTF-8 text in `narration.txt`. Choose `en` or `ko`. Both ran on synthetic text in Windows CPU tests. Listen to the preview before using it. Choose a fresh output filename each time.

```powershell
$engine = 'C:\Tools\eSpeak NG\espeak-ng.exe'
$voice = 'C:\Tools\eSpeak NG\espeak-ng-data'
$voiceHash = (contentflow media voice-digest $voice | ConvertFrom-Json).voice_data_sha256
contentflow media synthesize .\narration.txt --sha256 (Get-LocalSha256 .\narration.txt) --language en --engine $engine (Get-LocalSha256 $engine) --voice-data $voice $voiceHash --output .\narration.wav
```

### Preview a media workflow

Save the linked [sample workflow](../design/contentflow-v0.1/examples/workflow.example.json) as `workflow.json`. Run these commands to see the step order and available media actions. The plan is a preview. Rendering has been verified for one synthetic CPU demo on Linux. A general Windows renderer is pending. [Render evidence](../development/WORK_HANDOFF.md)

```powershell
contentflow workflow plan .\workflow.json --json
contentflow media --help
```

### Generate text with Ollama

Start Ollama locally with cloud features disabled and a model already downloaded. Save your prompt as UTF-8 in `prompt.txt`. Copy the exact model name (including its tag) and digest from the first command into the second.

```powershell
engram-ai ollama list-models
engram-ai ollama generate --model 'NAME:TAG' --model-digest 'SHA256' --prompt-file .\prompt.txt
engram-ai hindsight check-dependencies --help
```

The AI pack checks cloud status and the model digest before sending the prompt. Actual generation was verified on Linux with one CPU model. Windows inference and GPU use are unqualified. Hindsight, its Python dependencies and PostgreSQL/pgvector are user-installed, with guidance only. Engram and the AI pack leave database provisioning to the user. The dependency check needs a separately prepared Windows x64 CPython 3.14.10 venv. [Local AI and provider check details](../packs/ai/README.md)

## Update, remove or install offline

| Task | What to do |
| --- | --- |
| Update an Engram-managed pack | Update Engram first with `engram update --without-pack` and reopen its terminal. For a compatible patch, close the app and approve the patch in `engram update`. Engram downloads a missing archive if the catalog supplies a URL. To apply a patch from the cache, place the verified ZIP there first and run `engram update --offline`. This skips pack downloads. Engram can still check core and tools online. [PowerShell copy commands](https://github.com/greatgc-flow/Engram/blob/main/docs/packs_guide.md#update-a-pack)<br><br>For the ContentFlow 0.1.0 to 0.2.0 upgrade, `engram update --check` or `engram pack install contentflow` reports `MIGRATION_REQUIRED` with the signed catalog URL, expected size and SHA-256.<br>1. Download the ZIP from that URL. While 0.1.0 is still installed, run `engram pack install contentflow --verify-only --from PATH`, replacing `PATH` with the downloaded ZIP path.<br>2. After verification succeeds, close ContentFlow and run `engram pack remove contentflow`. This retains workspace data.<br>3. Run `engram pack install contentflow --from PATH` with the same ZIP. [Recovery after removal](https://github.com/greatgc-flow/Engram/blob/main/docs/packs_guide.md#remove-a-pack-and-keep-its-data) |
| Remove an Engram-managed pack | Close the app. Preview with `engram pack remove contentflow --dry-run`, then run `engram pack remove contentflow`. Use `ai` for Local AI. This keeps pack data for reinstall. Use an Engram version that includes `pack remove`. |
| Update or remove a standalone app | For an update, repeat the standalone steps with the new wheel and a fresh venv. To remove the app, delete its venv after closing it. Keep your projects, inputs, outputs and models in separate folders. |
| Install offline | Download and verify the ZIPs, Python if needed, and any feature tools and data on a connected computer. Copy them locally. The standalone pip commands use only the wheel. For a managed ContentFlow tool, run `contentflow tools install ID --from FILE` with the matching local ZIP or data file. Engram needs the matching approved pack ZIP and compatible managed Python. If Python is missing, put the exact archive Engram requests in `<Engram root>\_sys\data\setup-files\python-archives`. Stage Ollama and its chosen model before going offline. |

## Report what you tried

Field reports show how ContentFlow works with real files on real computers. Real-scan OCR, Korean speech quality and Ollama generation on Windows are still unverified. Fixture tests covered narration, installation and update rollback. [Open a field report](https://github.com/greatgc-flow/ContentFlow/issues/new?template=field-report.yml)

Run this in the PowerShell session you used for the feature. For a standalone CLI outside your PATH, run `--version` using its full path in the venv.

```powershell
if (Get-Command contentflow -ErrorAction SilentlyContinue) { contentflow --version }
if (Get-Command engram-ai -ErrorAction SilentlyContinue) { engram-ai --version }
if (Get-Command engram -ErrorAction SilentlyContinue) { engram --version; engram pack list }
(Get-CimInstance Win32_OperatingSystem).Version
```

- Cover one feature per report.
- Paste the exact command, with private paths and values redacted.
- Include the tool versions and any model filename.
- Use synthetic or redacted inputs. Never attach private documents.
- Share the result or error, how long it took and any quality notes.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| Python version error | Run `py -0p` to see standalone versions. Recreate the ContentFlow venv with Python 3.12.x, or the AI venv with 3.12–3.14. If the launcher cannot select your Python, replace `py -3.12` with its full path, for example `& 'C:\Python312\python.exe'`. For Engram use `engram python list` and, if needed, `engram python install 3.12`. |
| A folder was moved or renamed | Recreate standalone venvs from their wheels at the new location. For Engram, run `engram relocate --offline` to preview the repair. Follow the preview with `engram relocate --offline --apply`. |
| A media tool is missing or fails to start | Check the explicit `.exe` paths and accompanying DLLs. Check that the language, model or voice data exists and that its hash matches. Run `contentflow media --help` for the actions supported by your version. |
| Ollama refuses to generate | Check that Ollama is running locally, reports cloud features disabled and lists your model. Use the current digest from `engram-ai ollama list-models`. |
| A ContentFlow tools install or update was force-stopped | A hard-killed `contentflow tools install` or `contentflow tools update` can leave a `.staging-*` folder next to the version folder under `<tools directory>\<tool ID>`. For ZIP tools it can contain up to about 8 times the tool's `max_bytes` in extracted files, plus the downloaded or copied ZIP. ContentFlow never automatically removes a folder left this way, so you can delete it when no ContentFlow tools command is running. |
| Engram install was interrupted | Run `engram repair --resume` to clear the interruption, then retry the install with the same verified ZIP if the pack is absent or only its data remains. |
