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
