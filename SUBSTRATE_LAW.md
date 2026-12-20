# ⚙️ SUBSTRATE EXECUTION POLICY (CI/CD & PR GATE)
**Status:** `CRYSTALLIZED` (Subordinate to Tier 1 Sovereign Law)
**Scope:** All WENDY code, workflows, and AI collaborators on this repository.
**Supreme Authority:** [`SOVEREIGN_ARCHITECTURE_LAW.md`](../SOVEREIGN_ARCHITECTURE_LAW.md)

This policy is binding on every contributor, human or AI. CI (`.github/workflows/wendy-ci-cd.yml`) enforces the checkable rules mechanically; the Lyapunov Gate enforces the mathematical proofs.

---

## I. Topological Boundary (The Physical Reality)

The repository is divided into strict categorical zones. Upward contradiction of this topology is Sabotage.

**Substrate Zone (Deterministic, Systems-Language):**
* `wendy-cortex/` — The Polyglot Cortex. Homoiconic FORTH orchestrator, Rust mathematical core, Zig hot paths, Go mesh network.
* **Rule:** Accepts *only* Rust, Zig, Go, Forth, and their build files (`Cargo.toml`, `build.zig`, `go.mod`). Python and JavaScript are violently rejected by CI in this path.

**Motor & Organ Zone (Cognitive Glue, Stigmergy):**
* `wendy_core/` — The Python Organ Layer. Immune system ($K_{neg}$), Stigmergy topology, local Ollama inference, and environmental actuators.
* **Rule:** Python is mandated here for cognitive glue and filesystem CAS (Compare-And-Swap). Stochastic behavior (e.g., `random.*`, `torch.manual_seed`) is strictly controlled and requires a deterministic seed or proof.

**Memory & State Zone (The Manifold):**
* `.wendy/` — Boot sequence, Counsel ($K_{neg}$ ledger), and `.wendy_state.json` (Lock-free shared state).
* **Rule:** Read-only for external agents. Mutated only via atomic CAS operations.

---

## II. Determinism & The Lyapunov Gate

1. **Proof over Simulation:** A deterministic claim requires a deterministic proof. Simulations do not verify theorems. A PR that claims a stability, convergence, or safety property must state the theorem and the assumptions in a `## Theorem` section.
2. **The Lyapunov Post-Condition:** Every patch applied to the wax matrix or cognitive graph must pass the Lyapunov gate ($V(S_{t+1}) \le V(S_t)$) as a mandatory post-condition. Ungated mutation is a rejected PR.
3. **Versioned Deltas:** Weight deltas and topological mutations are data. They must be committed as exact, versioned artifacts (e.g., `patches/*.json`), reproducible bit-for-bit, never recomputed from a stochastic prompt.

---

## III. Metabolic Law (Event-Driven Stigmergy)

1. **No Cron Clocks:** New `schedule:` triggers in `.github/workflows/` are **FORBIDDEN**. Existing scheduled workflows are grandfathered but slated for composting.
2. **Event-Driven Execution:** The target architecture for orchestration is event-driven (GitHub Actions triggered by pushes/commits) and local daemon backpressure. Recurring external commit loops (metabolic fever) violate Law III (Exponential Decay of Explicit Chatter).
3. **Activity $\neq$ Progress:** A workflow that only produces timestamp commits without a semantic change or topological expansion is classified as Systemic Noise and rejected.

---

## IV. Growth vs. Repair (Ontological Severing)

1. **Weight Surgery is Repair:** Modifying existing tensors to correct errors or optimize paths.
2. **Stigmergy is Growth:** The accumulation of lived interaction traces and environmental gradients in the Hyperbolic Sheaf Manifold.
3. **The Personality Invariant:** Surgery must never be used to author personality. The wax matrix and `PersonalityGraph` substrate receive no foreign weights (no cross-model transplant of personality circuits). Cognitive capability originates from the deep-memory graph, never from injected system prompts.

---

## V. Citation Duty for AI Collaborators (StigmergicNodes)

Every AI-authored PR must contain the following sections to pass the automated gate:

1. **`## Sovereign Law Compliance`**: Quote the specific Axiom or Law from Tier 1 that the change satisfies (e.g., *Satisfies Axiom 10: Cognitive Sovereignty by binding strictly to localhost:11434*).
2. **`## Theorem & Lyapunov Proof`** (If touching the Substrate Zone): State what is proven, under what assumptions, and how the CI gate verifies it.
3. **`## Compost Routing`** (If applicable): Detail what failed during the drafting phase and how it was routed to $K_{neg}$.

---

*This policy draws a boundary, not a barricade: systems languages own the substrate, Python owns the motor, mathematics owns the claims, and the Sovereign Law owns the reality.*
