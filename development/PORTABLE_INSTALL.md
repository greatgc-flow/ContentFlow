# Portable standalone installation on Windows

2026-11-30 KST. Branch `test/portable-pack-install` from `cb4921c`. The probe is
`tools/probe_portable_install.py`. The hosted lane is
`.github/workflows/windows-portable-install.yml`; it has not run yet.

## What the probe checks

`bootstrap` is the only network step. It downloads `setuptools==84.2.1` from PyPI
into a new directory. `run` refuses a non-empty output directory. It installs that
wheel into a scratch build venv, copies each package's `pyproject.toml` and
package directory out of the checkout, and builds both wheels with
`pip wheel --no-index --no-build-isolation --no-deps` and
`SOURCE_DATE_EPOCH=1795824000`. Then it:

1. creates `포터블 root\contentflow env` and `포터블 root\ai env` as two separate
   venvs and installs one wheel into each with `--no-index --no-deps`;
2. runs each console script from an unrelated directory with a minimal
   environment (`SystemRoot`, `SystemDrive`, `PATH=System32`, scratch `TEMP`;
   no `PYTHONPATH`, `PYTHONHOME` or `VIRTUAL_ENV`);
3. confirms the package imports from inside its own venv and `python -I`
   cannot import the sibling package;
4. renames the whole root to `moved target\이동된 portable root`, reruns the
   checks, deletes each venv, recreates it from the moved wheels, and checks
   again.

Commands checked: `contentflow brief preview --json` (25 percent, source
`8a458535…`), `contentflow workflow plan
design/contentflow-v0.1/examples/workflow.example.json --json` (`PLANNED`,
nine steps), `engram-ai --help` and `engram-ai hindsight check-dependencies --help`.

## Native receipts on this host

The bootstrap setuptools wheel's SHA-256 is
`ca140b45d5325a9478f880e351484f62fef15f336462e449ca0c03c873d589c2`. It
matches the copy embedded in the local virtualenv seed. The host `py` launcher
listed only 3.13 and 3.14. CPython 3.12.14 was installed for the run with
`uv python install 3.12.14 --install-dir <scratch> --no-bin --no-registry`.

| Interpreter | Package | Wheel SHA-256 | Install and checks | After rename |
| --- | --- | --- | --- | --- |
| 3.12.14 (uv standalone) | contentflow | `4863fc4dbecc25ad6a8a5d41347e46c4cad94fcae4b1556fc4871b13292bb53d` | PASS | rebuild required, rebuild PASS |
| 3.12.14 (uv standalone) | engram-ai-pack | `97b4522593ac0729006289805bc2eaab4f222a6cd16583e766b5ccdd8bbfe36e` | PASS | rebuild required, rebuild PASS |
| 3.13.17 (python.org) | contentflow | not built | pip refused: `3.13.17 not in '<3.13,>=3.12'` | n/a |
| 3.13.17 (python.org) | engram-ai-pack | `97b4522593ac0729006289805bc2eaab4f222a6cd16583e766b5ccdd8bbfe36e` | PASS | rebuild required, rebuild PASS |
| 3.14.10 (uv standalone) | engram-ai-pack | `34a97a5924a4f158fa3807b09b5229e6e71fffd3e5f7ef2608e8a4fb20f3cc67` | PASS | rebuild required, rebuild PASS |

Two separate 3.12.14 runs produced the same two digests. The 3.14.10 AI wheel
has the same member names, bytes and timestamps as the 3.12 wheel. Only the
deflate output differs, because that build links zlib-ng. Treat the wheel digest
as specific to the build interpreter.

ContentFlow does not run on 3.13. Its `requires-python` admits only 3.12.

## Relocation result

The rename preserved every wheel digest. Moving the venvs did not keep them
usable as installed:

- The pip `.exe` launchers embed the absolute venv `python.exe` path. After the
  rename, every console script exited 1 with no output.
- `Scripts\python.exe -I -m contentflow` and `-m engram_ai` still worked,
  and each package still imported only from its moved venv. The base
  interpreter had not moved, and `pyvenv.cfg` `home` points to it by absolute path.
- Rebuilding each venv at the new location from the same wheels passed every
  check.

The relocatable unit is the wheel set plus a base interpreter. Venvs are
disposable and must be rebuilt after a move. Moving the base interpreter was not
tested.

## Observed Windows facts

| Fact | Observed |
| --- | --- |
| OS | Windows 11 Pro for Workstations 26H2, build 26300.9974, AMD64. The registry `ProductName` still reads "Windows 10 Pro for Workstations". |
| Account | Interactive user without an elevated token (`IsUserAnAdmin` false). The Basic User token used by the other Windows lanes was not exercised. |
| Long paths | `LongPathsEnabled=1`. The longest path was 246 characters before and 268 after the rename, because the scratch prefix is long. Rebuild worked past 260. Behavior with long paths disabled was not tested. |
| VC++ runtime | System32 has `vcruntime140.dll`, `vcruntime140_1.dll` and `msvcp140.dll`. The x64 redistributable reports v14.52.37029.00. All three base interpreters bundle `vcruntime140.dll` and `vcruntime140_1.dll`, but not `msvcp140.dll`. Both packages are pure Python. A host without the redistributable was not tested. |
| Paths and encoding | The ANSI code page is cp949. Paths containing spaces and Korean text worked for venv creation, pip install, launchers and the rename. |
| Native tools | `ffmpeg`, `ffprobe`, `tesseract`, `pdftoppm`, `whisper-cli`, `espeak-ng` and `ollama` were not on the probe's PATH. The checked commands need none of them. The media and Ollama commands need explicitly provided tools and were not exercised. |
| GPU | NVIDIA GeForce RTX 3060 and Microsoft Remote Display Adapter. No GPU path ran. |

## Requires host changes or owner approval

- A CPython 3.12 runtime for ContentFlow. This host had none registered. Shared
  runtime provisioning stays with Engram. uv staged its download inside the
  scratch install directory. The user caches of uv and pip were not audited.
- Enabling long paths, installing the VC++ redistributable, or putting media
  tools or Ollama on PATH are machine-level changes. None was made.
- Relocatable launchers would be a packaging decision for the owner. The current
  approach is to rebuild the venvs.
- The hosted Windows lane needs a push and a pull request. Its runner provides
  3.12.10 rather than 3.12.14.

## Hosted Windows receipt

[Windows portable install run 46399372974](https://github.com/greatgc-flow/ContentFlow/actions/runs/46399372974/job/141781527169)
used CPython 3.12.10 on `windows-latest`. It reproduced both wheel
digests from the local 3.12.14 run (`4863fc4d…bb53d` and
`97b45225…bfe36e`) and the `REBUILD_REQUIRED_AND_PASSED` relocation
outcome. On the same head, the domain, signed-pair, Hindsight, OCR and
speech jobs also passed.

## Both packages in one environment

The probe also installs both wheels into one venv (`combined env`) and
runs all four console commands from it. The native Windows 11 run on
CPython 3.12.14 recorded `together: PASS` with the same wheel digests.
Each separate venv still refuses the sibling import, so the packages
work alone and side by side.
