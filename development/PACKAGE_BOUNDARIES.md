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

## Working component map

| Capability | Canonical working owner | Implementation or next gate |
| --- | --- | --- |
| Native document extraction and inspection | MarkItDown GC | ContentFlow consumes the versioned PDF inspection and chooses pages for OCR. |
| OCR, STT and TTS execution and review evidence | ContentFlow | `contentflow media`. OCR uses a selected PDF page. STT and TTS use explicit CPU tools and local verified inputs. |
| Document, image, audio and video production, QC, approvals, project data and export | ContentFlow | The domain uses scoped SQLite, asset receipts and a CPU media feasibility probe. Advanced converters, GPU rendering and publication each require their own qualification. |
| LLM endpoints and models, agent adapters, embeddings and reranking, Memory Bank, Knowledge Bank and local RAG | Local AI pack | `packs/ai/`. The first independent wheel qualifies the Hindsight dependency closure. Implement vendor and storage bindings here as their acceptance cases are met. |
| Database service provision and shared interpreter or immutable tool provision | Engram | The host owns installation and exact runtime binding. The AI pack owns its database schema and domain configuration. ContentFlow owns its own workspace SQLite. |
| Host resources, device identity, shared capacity and lifecycle | Engram | Device observation and shared admission are host contracts. Each workload pack owns its backend, model sizing and functional evidence. |
| Existing `engram media` reports | Engram compatibility | The desktop command continues to render the existing inventory and exception report. It does no OCR, transcription or speech synthesis. |
| Application activation, trusted catalog, updates, rollback and movement | Engram | Keep generic routing by package ID with exact artifacts and separate data inventories. ContentFlow and the AI pack use independent releases. |

The boundary follows the operation's output and data ownership. A model used
to turn audio into reviewable text is a ContentFlow adapter. A model used for
general inference or knowledge retrieval belongs to the AI pack. Each package
can run without the sibling package. Engine, model and voice checks remain
independent of the user-facing workflow.

See [standalone speech](../planning/MEDIA_SPEECH.md) and the
[AI pack build and qualification](../packs/ai/README.md).
