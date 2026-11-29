# Package ownership and shared updates

ContentFlow owns local content production. General-purpose Local AI remains an independent Engram-managed package. Either package can be installed without the other. Engram coordinates installation, approved updates, recovery and exact shared runtime binding for both.

## Source repository and release units

Keep both source projects in this repository for now. The ContentFlow application keeps its existing build root. Use `packs/ai/` as the separate build root for the Local AI package when its implementation is added. Build and version the two packages independently. Each release resolves to one package ID, exact artifact digest, dependency lock and compatible host protocol.

| Package ID | Source build root | Installed slot |
| --- | --- | --- |
| `contentflow` | Repository root | `SYSTEM/ContentFlow` |
| `ai` | `packs/ai/` | `SYSTEM/AI` |

The catalog resolves releases by package ID and trusted publisher identity. Repository and build path are source provenance. They do not establish placement or installation ownership. A future package may live beside these build roots or in a different repository. Moving sources between repositories preserves the installed package ID and slot. Changing publisher authority requires its own trust migration. Existing program data, credentials and project state stay scoped to their owning installation.

| Component | Owner | Boundary |
| --- | --- | --- |
| OCR, STT and TTS in content workflows | ContentFlow | ContentFlow selects the local adapter, the artifact or voice, language coverage and evidence requirements. Operations are opt-in and depend on the installed local capabilities. |
| Document extraction, charts, shapes, images, audio and video | ContentFlow | Own project state, input rights, render and review results, output provenance and workflow-specific configuration. MarkItDown remains an independently usable extraction adapter. |
| General-purpose LLM, agent, memory, vector storage and local RAG | Local AI package | Preserve the existing AI installation and project data. Expose an optional capability to consumers through an approved interface. |
| Shared Python, proven immutable media binaries, resource observations and leases | Engram host | Own compatible runtime identities, package lifecycle, recovery journal and release admission. Keep package environments, mutable assets and credentials isolated. |
| GPU-backed execution | Workload package and Engram host | The workload package selects compatible devices and backends by evidence. Engram coordinates shared admission. Keep verified CPU paths available when the selected operation supports them. |

Existing Engram media entry points and the `AI` slot are compatibility surfaces. Move a workflow implementation only after its standalone ContentFlow path and matching evidence are verified. Leave shared capability detection and runtime installation in Engram. The existing AI data keeps its installation identity. The separation does not require renaming or moving a user's current AI root.

## Update path

The target UX is one unscoped `engram update` that includes installed managed apps by default, with a separate displayed outcome per scope. `--without-pack` excludes app packs on that invocation. Keep `engram update --only packages` as the existing Python-library selector. An app patch proceeds through the host after exact signed release admission and a compatible workspace schema. Incompatible updates require their own migration and rollback evidence. New packages, optional providers, voices and models require an explicit install decision.

The signed pairing exercises one exact ContentFlow patch through Engram's generic offline update preview and journal. It confirms the patched wheel still runs and the retained workspace inventory matches. The same host fixture covers Local AI and a third package. The public production dispatch requires the approved catalog, signer and runtime composition. The current fixture grants no production install or update authority.

## Integration order

1. Keep the standalone CPU and managed signed recovery proofs green while adding host lifecycle composition.
2. Introduce one opt-in media adapter at a time with local resource, language and output receipts. Domain selection and results belong to ContentFlow.
3. Test the existing AI command and directory against the composed runtime and optional-package branches before moving any shared CLI routing.
4. Qualify production signing, recovery and update approval on the composed branch. Keep each branch's existing exact CI receipt when recording the joint result.
