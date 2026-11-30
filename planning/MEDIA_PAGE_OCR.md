# Standalone PDF page OCR

ContentFlow owns the OCR action and its review receipt. markitdown-gc provides native PDF inspection. Engram can manage compatible tools and resource admission for a later managed launch. This slice uses local CPU tools through explicit paths and works with the standalone ContentFlow CLI.

## Select and inspect a page

Calculate the source SHA-256 while producing the inspection of the same unchanged file. The native markitdown-gc v1 inspection has no embedded source hash. ContentFlow checks the supplied source digest and records the exact inspection digest. The caller is responsible for pairing the inspection with the source it describes.

```sh
markitdown-gc source.pdf --inspect-pdf > inspection.json
contentflow media ocr-plan source.pdf --inspection inspection.json --sha256 PDF_SHA256
contentflow media ocr-page source.pdf --inspection inspection.json --sha256 PDF_SHA256 \
  --page 2 --renderer /path/to/pdftoppm RENDERER_SHA256 \
  --engine /path/to/tesseract ENGINE_SHA256 \
  --language-data /path/to/kor.traineddata MODEL_SHA256
```

The plan lists pages marked `ocr` or `mixed` by the complete inspection. The command renders one selected page at a maximum side of 1800 pixels and runs Tesseract with the supplied language data. OCR covers the full selected page. A mixed page may repeat text from its native text layer. The command emits a versioned JSON receipt with the source, inspection, raster, renderer, engine and language data hashes. Text remains `PENDING_REVIEW` until separately reviewed. A blank result is `NO_TEXT_DETECTED`. The source stays intact. Scratch files are temporary. Both child processes have a 30-second limit.

Use inspected local PDF input and reviewed binaries with their dependencies and language data. This preview fingerprints the named executable files and model. It leaves operating-system sandboxing, dependency admission, workspace persistence, approval and export to their respective later work. It provides a partial implementation of CF-023 and the T-023-1 page-coverage behavior. Claim verification in T-023-2 remains separate.

## Integration boundary

This branch adds a standalone media command. The Engram host-adapter wire fixtures stay at their existing versions. Integrate after the base domain and package work converges, then test both standalone CPU and exact paired Engram builds. Managed launch should bind approved binary identities and use the host's resource admission. Keep even the offline CPU profile installable without the Engram AI pack.

## Native Windows qualification

The native probe generates a two-page PDF with a selectable-text control page
and an image-only scan. The input path contains spaces and Hangul. It calls the
installed ContentFlow module from a venv outside the source checkout. The probe
checks the selected page, recognized English text, review status, binary and
language data digests, refusal of the selectable-text page, and unchanged
source bytes.

The workflow pins the [Windows Poppler bundle](https://github.com/oschwartz10612/poppler-windows/releases/tag/v26.09.0-0)
and the [Tesseract 5.5.3 release asset](https://github.com/tesseract-ocr/tesseract/releases/tag/5.5.3).
It verifies archive digests before extraction. It extracts the Tesseract
bundle without running the installer and verifies the separate [English language data](https://github.com/tesseract-ocr/tessdata_fast/blob/65727574dfcd264acbb0c3e07860e4e9e9b22185/eng.traineddata). The
Basic User probe runs Poppler and Tesseract by absolute path with PATH scoped
to the Windows system folders. Outputs and tool bundles stay in runner
scratch space.

This qualifies the English CPU OCR path against those inputs. It uses a
synthetic inspection receipt to isolate the standalone OCR boundary. Production
MarkItDown inspection integration, Korean quality, managed dependency admission,
OS egress enforcement and GPU workloads have separate evidence.

### Korean scan

The same Windows job runs a separate receipt for Korean. Page one is the
selectable control. Page two contains a raster of the synthetic line
`한글 문서 변환 검증 4217`. The proof compares that entire line after NFC and
whitespace normalization, verifies the per-language data digest, preserves
the source hash, and requires `PENDING_REVIEW`.

The Korean fixture is `tools/fixtures/native-ocr-korean.pdf`, SHA-256
`fd6b7ec7cda38a0f367e883695ffe824de7a9419f86eec0263efb8d423e74545`.
It has no embedded font. To recreate its raster, draw the line at `(60, 140)`
on a white 1080 by 440 RGB canvas with Pillow 13.0.0. Use Noto Sans CJK KR
Regular (face 1 of `NotoSansCJK-Regular.ttc`, size 62, Pillow BASIC layout).
The observed font collection SHA-256 was
`b76b0433203017ca80401b2ee0dd69350349871c4b19d504c34dbdd80541690a`.
Pass the canvas dimensions and bytes to `scanned_pdf` in the probe.
The tracker pins the committed raster PDF across platforms.

The Windows workflow verifies the separate
[Korean language data](https://github.com/tesseract-ocr/tessdata_fast/blob/65727574dfcd264acbb0c3e07860e4e9e9b22185/kor.traineddata)
from the same revision as the English data. This sample exercises native
execution and Unicode evidence. It does not measure quality on real scans.
