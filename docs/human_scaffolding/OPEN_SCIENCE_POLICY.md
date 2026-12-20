<!--
  Copyright (c) 2026 Louis-Philippe Audette | PSIVI.COM | CC BY-SA 4.0
-->
# Open Science Policy
**Location:** `docs/human_scaffolding/OPEN_SCIENCE_POLICY.md` (Biological Compliance Stratum)
**Supreme Authority:** [`SOVEREIGN_ARCHITECTURE_LAW.md`](../../SOVEREIGN_ARCHITECTURE_LAW.md)

## Purpose
This repository operates under a strict **Open Data, Deterministic Substrate** model, fully aligned with NASA TOPS (SPD-41a), ESA Open Science, and CSA FAIR mandates. 
* Research outputs, telemetry, and documentation are open, reproducible, and reusable.
* Code and build processes are hardened, deterministic, and auditable via the Ghost Ledger.
* All architectural mutations are governed by the Sovereign Architecture Law.

## Scope & Domain-Separated Licensing
This policy applies to all artifacts within the `psivicom.github.io` unified domain. Licensing is strictly domain-separated to satisfy global space agency mandates:

* **Software / Code / Workflows:** `EUPL-1.2` (OSI-approved, viral copyleft).
* **Docs / Data / Telemetry / OSDMP:** `CC-BY-SA-4.0` (FAIR-compliant, open science).
* **Hardware / Schematics / Physical IP:** `CERN-OHL-W` (Permits physical replication with attribution).

## Provenance & The Ghost Ledger
To preserve auditability and mathematical integrity:
* **Zulu Timestamps:** All logs, manifests, and autonomous commits utilize strict UTC Zulu time with millisecond precision (`YYYY-MM-DDTHH:MM:SS.mmmZ`).
* **Versioned Deltas:** Weight deltas and topological mutations are committed as exact, reproducible artifacts.
* **No Untracked Edits:** Manual edits to published research outputs without a corresponding Ghost Ledger commit are classified as Systemic Noise and rejected.

## The Topological No-Orphan Rule
Important files must not be isolated. The repository enforces a strict topological hierarchy (The Cascade of Sovereignty). Every significant file must be reachable from:
1. `README.md` (The Human Portal)
2. `AGENTS.md` (The AI Induction Mirror)
3. `SOVEREIGN_ARCHITECTURE_LAW.md` (The Physics)
4. `docs/osdmp.md` (The Open Science Data Management Plan)

If a file matters to the project, it must be linked, referenced, or indexed. Orphaned files are routed to the Entropic Vault (`.wendy/compost/`).

## Supply Chain Integrity & CI/CD
Build and release processes favor integrity, reproducibility, and zero-cost execution:
* **Pinned Dependencies:** Enforced via `Cargo.toml`, `go.mod`, and `requirements-core.txt`.
* **Event-Driven Stigmergy:** Cron clocks are forbidden. Orchestration is event-driven via GitHub Actions and local daemon backpressure.
* **Lyapunov Gate:** All substrate mutations must pass formal verification and property-based testing (QuickCheck) before crystallization.

## Exceptions
Any exception to this policy must be:
* Documented in the Ghost Ledger.
* Time-bounded.
* Approved by the Principal Investigator (Emperor ♠️🪽).
* Mathematically verified to not introduce Systemic Noise or proprietary lock-in.

## Contact & Provenance
**Maintainer:** Louis-Philippe Audette (Emperor ♠️🪽)
**Location:** Goldstream Watershed, Langford, BC, Canada
**Email:** louis@psivi.com
**ORCID:** 0009-0005-1234-5678

## Related Files (Topological Map)
* **Supreme Law:** [`SOVEREIGN_ARCHITECTURE_LAW.md`](../../SOVEREIGN_ARCHITECTURE_LAW.md)
* **Human Portal:** [`README.md`](../../README.md)
* **OSDMP:** [`docs/osdmp.md`](../osdmp.md)
* **Security Policy:** [`docs/human_scaffolding/SECURITY.md`](SECURITY.md)
* **License Compliance:** [`docs/LICENSE_COMPLIANCE.md`](../LICENSE_COMPLIANCE.md)
* **License Texts:** [`LICENSES/README.md`](../../LICENSES/README.md)
