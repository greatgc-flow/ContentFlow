# Engram Local AI pack

Package ID `ai` has a separate build root and version. Engram manages the
`SYSTEM/AI` installation slot. The wheel in this directory provides AI
local text generation and provider qualification. It runs independently of
ContentFlow and Engram.

- The AI pack owns local LLM inference, agent integration, memory, knowledge
  retrieval, embeddings and their provider-specific storage bindings.
- The host owns shared interpreter installation, update and recovery. ContentFlow
  owns OCR, transcription, speech synthesis and media production workflows.
- The included Hindsight check is a qualification tool. Ollama text generation uses an existing local service.
  Service provisioning and further provider qualification are separate work.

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

## Local Ollama text generation

Use an existing loopback Ollama server with cloud features disabled. The
default port is 11434. Ollama's [local configuration guide](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features)
explains how the server disables cloud services. The pack checks the running
server's cloud status before sending any prompt. An older server without a
usable status response is refused.

```text
engram-ai ollama list-models
engram-ai ollama generate --model NAME:TAG --model-digest SHA256 --prompt-file prompt.txt
engram-ai ollama generate --help
```

Choose the exact name and digest from the local inventory. Separate
`--stdin` and `--prompt-file` inputs avoid passing prompt text as process
arguments. The input is limited to 32 KiB of UTF-8. Generation defaults to
256 output tokens, accepts a maximum of 4,096, and returns one JSON response.
The client connects directly to 127.0.0.1, ignores proxy settings and does
not follow redirects. It excludes models advertised as remote and never
requests model downloads, authentication, agent tools or attachments.

The digest identifies the inventory observed immediately before generation.
The Ollama text endpoint takes a model name, and cannot bind a tag change
atomically to this request. Use a trusted, locally managed server. The cloud
status describes server configuration and does not attest OS-level egress.
Client socket timeout and response-byte limits do not supervise server-side
work after a disconnect.

The wire paths follow [model inventory](https://docs.ollama.com/api/tags),
[text generation](https://docs.ollama.com/api/generate) and the
[server's cloud status response](https://github.com/ollama/ollama/blob/d0e848237e61ea0b4c2a66f825752103abb12b63/server/routes.go).
The fixture uses loopback HTTP. A real model and target GPU require separate evidence.
