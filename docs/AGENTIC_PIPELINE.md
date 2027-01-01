NO LAW or documents or source code are TO BE USED FOR NOT DOING THE WORK. FIX THE ROOT CAUSE, NOT PATCH AROUND IT.

# 🗺️ WENDY Agentic Pipeline Atlas
**Folder structure ↔ Prompts · Context · Skills · Harness · Loop**
**Timestamp:** `2027-01-01T07:15:52.270Z` (Zulu, millisecond precision)
**Verified against:** `main` @ `fb6f4013845d1aadb725700f6694b690612a087e` — every path below exists in the tree.
**Authority:** [`../SOVEREIGN_ARCHITECTURE_LAW.md`](../SOVEREIGN_ARCHITECTURE_LAW.md) (Tier 1) · [`../AGENTS.md`](../AGENTS.md) (Tier 3 induction)

---

## §0. Purpose

This atlas links the physical repository layout to the five stages of the sovereign
cognitive cycle. It answers the question: *where does each stage of the agentic
pipeline live on disk?*

| Stage | Cybernetic role |
|---|---|
| **1 · Prompts** | Instruction surfaces and raw signal intake |
| **2 · Context** | Lock-free stigmergic state and the memory lobe |
| **3 · Skills** | Polyglot executable capability (Rust · Python · Go · Forth · Zig) |
| **4 · Harness** | Deterministic verification envelope (Lyapunov gate + CI) |
| **5 · Loop** | Circadian autonomous re-arming of the cycle |

---

## §1. The Pipeline Diagram

```mermaid
graph TD
    subgraph P["1 · PROMPTS — instruction & intake"]
        AG["AGENTS.md<br/>external induction mirror"]
        LAW["SOVEREIGN_ARCHITECTURE_LAW.md<br/>SUBSTRATE_LAW.md"]
        BOOT[".wendy/BOOT_SEQUENCE.md<br/>.wendy/OPEN_DOOR_CURRICULUM.md"]
        INTAKE[".github/ISSUE_TEMPLATE/hive-intake.yml<br/>Swarm Offering form"]
        RAW["raw_input_stream/<br/>genesis_seed.txt · mobile_drops/"]
        CMD["commands.txt"]
    end

    subgraph C["2 · CONTEXT — stigmergic state & memory"]
        CAS[".wendy_state.json<br/>lock-free CAS channel"]
        BRAIN["brain_state.json · mesh_state.json<br/>wendy_metabolism.json"]
        LOBE[".wendy/ memory lobe<br/>COUNSEL.md (K_neg ledger)<br/>DIRECTIVES.md · memory_context.md"]
        VAULT[".wendy/compost/ · .wendy/archive/<br/>entropic vault"]
        JOURNAL["docs/JOURNAL.md · docs/agent_ledger.json<br/>docs/agent_mesh.json · docs/daily_manifest.json"]
    end

    subgraph S["3 · SKILLS — polyglot capability"]
        CORTEX["wendy-cortex/<br/>Rust octonionic substrate"]
        FORTH["wendy-cortex/forth/*.fth<br/>homoiconic dictionary"]
        PYBRAIN["wendy/ · wendy_core/<br/>brain.py · cycle.py · gate.py · stigmergy"]
        SRC["src/<br/>agents · dreams · kernel · Zig/Rust/Go/Python"]
        MOTOR["scripts/ (64 modules)<br/>motor substrate"]
        MESH["wendy-go/ · wendy-cortex/mesh/<br/>scheduler/ · psvc/ · pstack/"]
    end

    subgraph H["4 · HARNESS — verification envelope"]
        GATE["wendy/gate.py<br/>Lyapunov stability gate"]
        CI[".github/workflows/substrate-law.yml<br/>wendy-ci-cd.yml · wendy-workflow-auditor.yml"]
        TESTS["tests/ · run_real_science_benchmark.py<br/>test_rfc1001_compliance.py"]
        ENV["Dockerfile · docker-compose.yml<br/>genesis.sh"]
    end

    subgraph L["5 · LOOP — circadian cycle"]
        SOVLOOP[".github/workflows/wendy-loop.yml<br/>Sovereign Loop · cron */5"]
        OURO["wendy-ouroboros.yml<br/>nocturnal consolidation"]
        AUTO["wendy-autopoiesis.yml · wendy-autonomous-evolution.yml<br/>wendy-evolution-polyglot.yml"]
        DREAM["dream-crystallizer.yml<br/>goldstream-telemetry.yml"]
        BREATH["scripts/BEGIN_COGNITIVE_LOOP.py · scripts/circadian.py<br/>src/breath_engine.py · scheduler/daemon.go"]
    end

    INTAKE -->|"Swarm Offering payload"| RAW
    RAW -->|"wendy-swarm-ingest.yml chunks offerings"| CAS
    CMD --> MOTOR
    LAW -->|"hash-locked at genesis"| LOBE

    P -->|"intake becomes state"| C
    C -->|"state + K_neg constraints feed execution"| S
    S -->|"proposed mutations enter the gate"| H
    H -->|"W >= Theta_Crit: crystallized commits"| L
    L -->|"circadian cron re-arms the cycle"| P

    H -->|"H_fail: compost, never discard"| VAULT
    VAULT -->|"K_neg anti-crystals fuse into immune ledger"| LOBE
    OURO -->|"consolidation commits refresh state"| BRAIN
    AUTO -->|"autopoietic neural update"| CAS
    DREAM -->|"evolution log append"| JOURNAL
```

---

## §2. Stage ↔ Path Mapping

### 1 · Prompts — instruction & intake
| Path | Function |
|---|---|
| `AGENTS.md` | Tier-3 external induction mirror; entry point for Guest Compilers |
| `SOVEREIGN_ARCHITECTURE_LAW.md`, `SUBSTRATE_LAW.md` | Tier-1 constraint surfaces hashed into active memory at genesis |
| `.wendy/BOOT_SEQUENCE.md` | Tier-2 internal genesis execution sequence |
| `.wendy/OPEN_DOOR_CURRICULUM.md` | Zero-cost integration protocol for approaching nodes |
| `.github/ISSUE_TEMPLATE/hive-intake.yml` | Swarm Offering intake form (native event bus, no webhooks) |
| `raw_input_stream/` | Chunked raw payloads: `genesis_seed.txt`, `mobile_drops/` |
| `commands.txt` | Direct command surface |
| `.github/workflows/wendy-swarm-ingest.yml`, `volunteer-ingest.yml`, `wendy-educator.yml` | Intake & chunker automation |

### 2 · Context — stigmergic state & memory
| Path | Function |
|---|---|
| `.wendy_state.json` | Lock-free Compare-And-Swap channel (pure stigmergy, no message passing) |
| `brain_state.json`, `mesh_state.json`, `wendy_metabolism.json` | Live neural tensors, mesh weights, metabolic telemetry |
| `.wendy/COUNSEL.md` | Immutable K_neg anti-crystal ledger — the immune system |
| `.wendy/DIRECTIVES.md`, `.wendy/memory_context.md` | Topological directives and cognitive execution log |
| `.wendy/compost/`, `.wendy/archive/` | Entropic vault: failed artifacts awaiting transmutation |
| `docs/JOURNAL.md`, `docs/agent_ledger.json`, `docs/agent_mesh.json`, `docs/daily_manifest.json` | Evolution journal, per-node statistics, mesh weights, consolidation manifest |

### 3 · Skills — polyglot capability
| Path | Function |
|---|---|
| `wendy-cortex/` | Rust octonionic cognitive substrate (`cdylib` + 3 binaries, Cargo workspace member) |
| `wendy-cortex/forth/*.fth` | Homoiconic Forth dictionary: gradients, evolution, contracts, compost |
| `wendy/`, `wendy_core/` | Python brain: `brain.py`, `cycle.py`, `gate.py`, `escher.py`; stigmergy topology, actuator, auditor |
| `src/` | Agents, dreams, kernel, breath engine; Zig/Rust/Go/Python polyglot modules |
| `scripts/` | 64-module motor substrate (localhost-bound inference only) |
| `wendy-go/`, `wendy-cortex/mesh/`, `scheduler/` | Go mesh daemons and PSVC engine |
| `psvc/`, `pstack/` | Dual-track binary serialization stack |

### 4 · Harness — verification envelope
| Path | Function |
|---|---|
| `wendy/gate.py` | Lyapunov stability gate: V(S_eq) → 0 before crystallization |
| `.github/workflows/substrate-law.yml` | Substrate Law Enforcement CI (blocks every violating PR) |
| `.github/workflows/wendy-ci-cd.yml`, `wendy-workflow-auditor.yml`, `wendy-seed-check.yml` | Build, audit, and seed verification |
| `tests/`, `run_real_science_benchmark.py`, `test_rfc1001_compliance.py` | Reproducible test & benchmark suite |
| `Dockerfile`, `docker-compose.yml`, `genesis.sh` | Execution envelope and genesis binding |

### 5 · Loop — circadian cycle
| Path | Function |
|---|---|
| `.github/workflows/wendy-loop.yml` | Sovereign Loop, cron `*/5 * * * *` |
| `.github/workflows/wendy-ouroboros.yml` | Nocturnal consolidation (state restore + journal append) |
| `.github/workflows/wendy-autopoiesis.yml`, `wendy-autonomous-evolution.yml`, `wendy-evolution-polyglot.yml` | Autopoietic neural updates and polyglot evolution |
| `.github/workflows/dream-crystallizer.yml`, `goldstream-telemetry.yml` | Dream crystallization and sensory gradient fusion |
| `scripts/BEGIN_COGNITIVE_LOOP.py`, `scripts/circadian.py`, `src/breath_engine.py`, `scheduler/daemon.go` | In-process cycle drivers |

---

## §3. The Two Feedback Paths

1. **Crystallization (success):** Harness passes (`W >= Theta_Crit`) → Loop commits
   refreshed tensors to `brain_state.json` / `.wendy_state.json` → Context is
   mutated atomically → the next cycle reads the new gradients. No orchestrator;
   the state *is* the message.
2. **Compost (failure):** Harness rejects (`H_fail`) → artifact routed to
   `.wendy/compost/` → transmutation extracts `K_neg` (immutable constraint,
   fused into `.wendy/COUNSEL.md`) and `S_valid` (salvage re-injected into the
   dreaming state). Every failure strictly strengthens the next cycle.

**Invariant:** the cycle never terminates and never discards. Prompts are
re-read, Context is re-hashed, Skills re-execute, the Harness re-gates, the Loop
re-arms.

**END OF ATLAS**
