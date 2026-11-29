# Offline signed Engram pairing

The local adapter serves the frozen v1 TEST_ONLY health, checkpoint and restore operations. It binds the request to the host-supplied installation, generation, plan and workspace identities, verifies the requested effect scope and deadline, and stays inside the fixed ContentFlow slot. Health reads directory state. Checkpoint and restore require explicit fixture authority. Existing targets return UNKNOWN / RECONCILE. Restore projects current content and pending-effect evidence without acquiring execution authority.

## Reproduce

From this repository, build the dependency-free wheel using reviewed local build tools with package-index access disabled. From the same checkout, run:

```sh
python -B -m pip wheel --no-index --no-build-isolation --no-deps --wheel-dir build-wheel .
python -B tools/probe_signed_engram.py --engram /path/to/engram-checkout \
  --wheel /path/to/built-wheel.whl --wheel-sha256 REVIEWED_WHEEL_SHA256 \
  --openssl /absolute/path/to/openssl
```

The two product trees remain independent. The command uses Engram's development fixture APIs only during pairing. In scratch it creates an ephemeral Ed25519 signer, verifies the staged release and runs the installed wheel as a child with an exact local interpreter. It verifies a health receipt, writes and reopens a signed checkpoint, tests duplicate reconciliation, retires one source in the live ledger, restores a review, interrupts a signed update, rolls it back, and repeats the brief after renaming the system root. The Linux run occurred in an isolated network namespace. The bundle is transient. The probe requires a local trusted OpenSSL installation and a caller-reviewed wheel hash.

## TDD and limits

Adapter RED tests initially failed at the missing module. GREEN accepted exact health, checkpoint and restore exchanges, rejected changed identity and duplicate JSON keys, and returned reconciliation for a repeated effect. The paired command initially failed at the missing probe. The successful paired run used wheel SHA-256 `3326b071b5ef832692face9739be34a55dd770550344873f291502a3a61e0a1d`. It calculated 25% from the installed wheel, excluded the retired source, preserved UNKNOWN in the local review, and executed the previous verified release after rollback and rename. The independent CPU media and workspace recovery receipts remain applicable to their individual scopes.

The retained reinstall check initially failed against Engram `42e328d`, which had no signed remove operation. The updated host unbinds the signed package, refuses to launch while it is retained, and reinstalls the exact release only with explicit retained reuse. The local paired run compared 14 workspace, checkpoint and recovery file digests across both operations and ran the same wheel again to obtain 25 percent.

This proof uses a disposable fixture signer and a same-volume move. Physical removal and recovery export, production key approval and revocation, redistribution SBOM and licenses, and the complete migration acceptance remain separate gates. The frozen v0.3 requirement catalogs retain their original bytes.

## Native Windows cross-volume managed rebuild

`tools/probe_managed_move.py` runs the signed wheel with a registered Windows x64 CPython 3.12.10 environment. The CI job composes the package and WP3 draft trees at exact pins in scratch. It copies the reviewed runner interpreter's program files into a disposable runtime root, binds the runtime listing and exact wheel to the lock, and registers the build and separate ContentFlow venv. The fixture uses the WP3 repair and relocate handlers and the same signed launch contract as the basic pairing. It does not require releasing a runtime provider artifact.

The first native run failed cleanly and rolled its venv back while attempting to install the Python 3.12-only wheel in Python 3.14. The corrected run uses ContentFlow's existing Python 3.12 range. The [native paired job](https://github.com/greatgc-flow/ContentFlow/actions/runs/46228858722/job/141239924667) used two distinct Windows devices with spaces and Korean text on both paths. It made the original absolute path unavailable, identified a stale venv, refused reconstruction with a missing cached wheel and then rebuilt from the exact wheel. The signed application imported the wheel installed in the reconstructed venv and calculated 25 percent. The registry, stale `pyvenv.cfg`, signed program and workspace inventory remained exact, with seven preserved package files. This is CFX-02 evidence at native fixture scope. Production provider artifacts and the removal/export gates remain separate.

The standard-user CI check launches the same native fixture with the Windows Basic User token. The probe refuses an effective administrator token before creating its fixture. The signed application measures its effective administrator status inside the reconstructed environment and returns the observation over its normal result channel. CI requires explicit `false` values from both processes and successful relocation across two devices. This covers an unelevated token on the hosted runner, with the exact pinned inputs and the controlled fixture. Production installer and recovery-export qualification remain separate.

## Clean fixture recovery

After signed retirement, the pair exports the closed fixture data to a sibling archive and temporarily moves the original installation out of its original path. A separately initialized root restores from the archive and the recorded SHA-256. Its source, checkpoint and recovery inventory must match the original file paths and digests. An independent install of the exact admitted wheel runs the brief again. The restored live source ledger must preserve the retirement, and the restored outbox must preserve the `UNKNOWN` effect and 70 minor-unit reservation. The fixture export covers selected data. The production uninstaller retains its refusal while optional package recovery state exists.

The recovery probe uses the Engram recovery revision. The cross-volume probe keeps its separately reviewed Engram and WP3 tree pair. Changing the recovery pin initially exposed a merge conflict between the newer Engram CLI wiring and the older WP3 branch. CI now composes only the previously reviewed native move inputs for that step.

## Separate Windows standard user

The pairing creates one disposable local Windows account in the built-in Users group. It verifies that the account is absent from Administrators. The parent probe and the signed application during initial install and after recovery each verify the independently provisioned SID and lack of effective administrator privileges. The account can read the staged inputs and write only the designated output area of the fixture. The workflow launches the probe directly with that account and removes the account after the probe. The first Task Scheduler attempt never launched the process (result 267011). Direct process launch passed in [the Windows paired job](https://github.com/greatgc-flow/ContentFlow/actions/runs/46256055627/job/141324789561), which checked 14 equal file hashes, the retired source and the UNKNOWN reservation. This qualifies the signed fixture path on hosted Windows. Production trust and packaging retain their own gates.
