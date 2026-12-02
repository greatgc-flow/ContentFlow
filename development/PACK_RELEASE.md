# Cut a pack release

1. Bump the selected package version in `pyproject.toml` (ContentFlow) or
   `packs/ai/pyproject.toml` (AI). Merge the reviewed version change through the
   normal review process before tagging it.
2. Tag the reviewed commit `contentflow-vX.Y.Z` or `ai-vX.Y.Z` and push that
   tag. The Pack release workflow builds and verifies the Windows x64 Lite
   archive, uploads the artifacts and opens a draft release. A manual run on
   a branch builds rehearsal artifacts. Run manually on a matching tag to
   request a draft if one does not exist yet.
3. Review the draft, its workflow verification result and all five attached
   files. Check `SHA256SUMS` against the ZIP, manifest, CycloneDX SBOM and MIT
   license evidence. The first AI archive contains the dependency-free
   `engram-ai-pack` wheel with the Ollama provider and an empty `runtime.lock`.
   The Hindsight dependency closure is outside this release.
4. Hand Engram the manifest and archive SHA-256 digests from `SHA256SUMS`,
   along with the tag and publisher label (`greatgc-flow-contentflow` or
   `greatgc-flow-ai`). Engram core signs the catalog that pins these digests.
   Publication requires a separate owner action after review.

To reproduce locally with CPython 3.12, use a fresh output directory and the
same checkout. The default build epoch is the checkout commit time. Pass
`--source-date-epoch` to set it explicitly. `--bootstrap` downloads the pinned
setuptools wheel in place of `--setuptools-wheel`.

```powershell
python -B tools/build_pack_release.py --package contentflow --out dist/contentflow --publisher-label greatgc-flow-contentflow --setuptools-wheel PATH_TO_WHEEL
python -B tools/verify_pack_release.py dist/contentflow
```
