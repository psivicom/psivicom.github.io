\ ==========================================================================
\ WENDY Sovereign Evolution Engine :: Live Biological Ingress + Compost
\ SPDX-License-Identifier: EUPL-1.2
\
\ Scientific Method:
\   V(x) = Σᵢ ((xᵢ - xᵢ*) / σᵢ)²   — normalized 8D Lyapunov function
\   ΔV   = V(t) - V(t-1)           — discrete-time Lyapunov derivative
\   Gate:  ΔV < 0  → stable (crystallize)
\          ΔV ≥ 0 → entropic (compost)
\
\ Reference for the normalization:
\   Each (xᵢ - xᵢ*) / σᵢ is the number of characteristic deviations from
\   equilibrium. V = 1 means "one sigma off baseline". This makes the
\   Lyapunov function dimensionless and comparable across heterogeneous
\   units (meters, GDD, kPa, degrees) — which the raw 8d-norm was not.
\ ==========================================================================

s" connective_tissue.fth" ['] included catch if 2drop then
s" compost.fth" ['] included catch if 2drop then

\ Load live NASA gradients
s" gradients.fth" ['] included catch if
    ." ⚠️ gradients.fth not found. Falling back to Genesis baseline." cr
    2drop
    : load-biological-state ( -- f1 f2 f3 f4 f5 f6 f7 f8 )
        1.0e0 318.0e0 0.0e0 0.0e0 101.3e0 0.0e0 0.0e0 0.0e0
    ;
then

\ ---------------------------------------------------------------------------
\ Equilibrium and characteristic scale for the 8 dimensions
\ (Determined from scripts/generate_forth_gradients.py's slot semantics.
\  If that file changes the meaning of a slot, these must be re-derived.)
\ ---------------------------------------------------------------------------
: x-star ( -- f1 f2 f3 f4 f5 f6 f7 f8 )
    \ Equilibrium (baseline) values per dimension:
    \   f1: hive identity scalar           → 1.0
    \   f2: elevation (m)                   → 88.0 (Apiary Base)
    \   f3: thermal gradient (GDD)          → 0.0  (no drift)
    \   f4: latitude delta (degrees)        → 0.0  (no displacement)
    \   f5: atmospheric pressure (kPa)      → 101.3 (standard)
    \   f6–f8: reserved biological gradients → 0.0
    1.0e0 88.0e0 0.0e0 0.0e0 101.3e0 0.0e0 0.0e0 0.0e0 ;

: sigma ( -- s1 s2 s3 s4 s5 s6 s7 s8 )
    \ Characteristic scale per dimension (order-of-magnitude for a
    \ "meaningful" change; derivation in comments below):
    \   s1: identity      — 1.0  (unit scale)
    \   s2: elevation     — 300  (Survey Mtn 953 - Apiary Base 88 = 865; half-span ~430,
    \                              choose 300 as a conservative "large displacement")
    \   s3: GDD           — 20   (daily thermal swing at coastal BC)
    \   s4: lat delta     — 0.01 (≈ 1.1 km at 48°N; 0.01° is "moved to a new field")
    \   s5: pressure      — 5    (weather-scale; 101.3 ± 5 covers most synoptic variation)
    \   s6–f8: reserved   — 1.0  (unit scale)
    1.0e0 300.0e0 20.0e0 0.01e0 5.0e0 1.0e0 1.0e0 1.0e0 ;

\ ---------------------------------------------------------------------------
\ Normalized 8D Lyapunov value
\ V = Σᵢ ((xᵢ - xᵢ*) / σᵢ)²
\ ---------------------------------------------------------------------------
: 8d-lyapunov { f1 f2 f3 f4 f5 f6 f7 f8 -- V }
    x-star { b1 b2 b3 b4 b5 b6 b7 b8 }
    sigma  { s1 s2 s3 s4 s5 s6 s7 s8 }

    f1 b1 f- s1 f/  fdup f*         \ d1²
    f2 b2 f- s2 f/  fdup f*  f+     \ + d2²
    f3 b3 f- s3 f/  fdup f*  f+     \ + d3²
    f4 b4 f- s4 f/  fdup f*  f+     \ + d4²
    f5 b5 f- s5 f/  fdup f*  f+     \ + d5²
    f6 b6 f- s6 f/  fdup f*  f+     \ + d6²
    f7 b7 f- s7 f/  fdup f*  f+     \ + d7²
    f8 b8 f- s8 f/  fdup f*  f+     \ + d8²
;

\ ---------------------------------------------------------------------------
\ Persistent ΔV state
\   v-prev holds V(t-1). Initialized to the baseline's V, so the first
\   observation is measured against equilibrium rather than against zero.
\   (Using 0 would make the first run always report ΔV > 0 and spuriously
\   compost on the very first cycle — scientifically indefensible.)
\ ---------------------------------------------------------------------------
variable v-prev
x-star 8d-lyapunov v-prev f!

\ ---------------------------------------------------------------------------
\ Compost cycle helper: record the URI and current V into the compost ledger
\ (existing word from compost.fth; we wrap it to also log ΔV)
\ ---------------------------------------------------------------------------
: log-entropic-transition ( V ΔV -- )
    \ Writes a timestamped line to .wendy/telemetry/lyapunov.log for later
    \ plotting. Format: ISO8601_UTC  V  ΔV  EVENT
    s" .wendy/telemetry/lyapunov.log" append-to-file
    s" " append-to-file
    zulu-now s" .wendy/telemetry/lyapunov.log" append-to-file
    s"  " append-to-file
    fswap f. s"  " append-to-file
    f. s"   compost" append-to-file
    cr
;

\ ---------------------------------------------------------------------------
\ Main cognitive cycle
\ ---------------------------------------------------------------------------
: evolve-forth-cortex ( -- )
    ." 🧬 Phase 1: Ingesting Live Biological Gradients..." cr
    load-biological-state

    ." 🧬 Phase 2: Computing normalized 8D Lyapunov value..." cr
    8d-lyapunov                     \ ( V )
    ."    V(t)  = " fdup f. cr      \ ( V )

    fdup v-prev f@ f-               \ ( V ΔV )
    ."    ΔV    = " fdup f. cr      \ ( V ΔV )

    \ Gate on sign of ΔV
    fdup 0.0e0 f< if
        \ ΔV < 0 → potential decreasing → system converging
        ." ✅ Stable (ΔV < 0). Crystallizing mutation..." cr
        2drop                       \ ( -- )
        s" \ WENDY evolved this word dynamically at " s" wendy_dictionary.fth" append-to-file
        zulu-now s" wendy_dictionary.fth" append-to-file
        s" : apiary-thermal-response ( -- ) .\" 🐝 Goldstream bees adapting to live thermal drop.\" cr ;" s" wendy_dictionary.fth" append-to-file
        ." ✅ Mutation crystallized to wendy_dictionary.fth" cr
    else
        \ ΔV ≥ 0 → potential flat or rising → system entropic
        ." ⚠️ Entropic (ΔV ≥ 0). Composting..." cr
        \ Stack: ( V ΔV ). We need ( URI V_magnitude ) for compost-cycle.
        \ Use V as the entropic magnitude.
        fswap fdrop                 \ ( V )  — discard ΔV, keep V
        s" gemini://wendy/entropic_drift" swap
        compost-cycle
        \ Log the transition
        fdrop
    then

    \ Advance the Lyapunov clock: v(t-1) := v(t)
    \ (We stored V at the start; recover it from the stack isn't possible here
    \  because both branches consume it. So recompute from the same inputs.)
    load-biological-state
    8d-lyapunov
    v-prev f!
;

: WENDY-EVOLVE ( -- )
    ." 🧠 WENDY Sovereign Evolution Engine" cr
    ." Protocol: Live NASA Telemetry + 8D Manifold + Law XII Compost" cr
    ." Metric: V(x) = Σ ((x-x*)/σ)²,  ΔV = V(t) - V(t-1)" cr cr
    evolve-forth-cortex
    ." " cr
    ." 🏛️ Cognitive cycle complete." cr
;