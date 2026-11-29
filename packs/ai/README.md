# Engram Local AI pack

Package ID `ai` has a separate build root and version. Engram manages the
`SYSTEM/AI` installation slot. The wheel in this directory provides AI
provider qualification and can run independently of ContentFlow and Engram.

- The AI pack owns local LLM inference, agent integration, memory, knowledge
  retrieval, embeddings and their provider-specific storage bindings.
- The host owns shared interpreter installation, update and recovery. ContentFlow
  owns OCR, transcription, speech synthesis and media production workflows.
- The included Hindsight check is a qualification tool. Other AI providers and
  server startup require their own implementation and qualification.

## Hindsight dependency qualification

`validation/windows-hindsight-cp314.lock.txt` imports the 186-wheel, hash-pinned
closure from Engram's
[WP0 dependency proof](https://github.com/greatgc-flow/Engram/blob/f1d01571de2855901f799ca05873395f96094ca3/docs/development/local-ai/WP0-hindsight.md).
The original [Windows receipt](https://github.com/greatgc-flow/Engram/actions/runs/46133472729/job/140943537909)
applies to the original probe and lock. Use a reviewed local wheelhouse,
CPython 3.14.10 x64, a dedicated disposable venv and a restricted Windows token.
Run from this directory after building the local AI wheel.

```powershell
& $venvPython -m pip install --no-index --find-links $wheelhouse --only-binary ':all:' --no-deps --require-hashes -r validation/windows-hindsight-cp314.lock.txt
& $venvPython -m pip install --no-index --no-deps $aiWheel
& $venvPython -m pip check
& $venvPython -I -m engram_ai hindsight check-dependencies --base $baseDirectory --venv $venvDirectory
```

The command checks runtime and environment identity, the installed distribution,
native module locations and the Hindsight help path under a Python audit hook.
Service startup, local generation and Memory/Knowledge Bank round-trips are
separate checks. The wheel excludes provider wheels, locks, model data and
workspace data.
