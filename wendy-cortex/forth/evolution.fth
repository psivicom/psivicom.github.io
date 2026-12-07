\ WENDY Sovereign Evolution Engine :: Live Biological Ingress + Compost
\ SPDX-License-Identifier: EUPL-1.2
\
\ V(x) = Sum ((x - x*) / sigma)^2   -- normalized 8D Lyapunov function
\ dV   = V(t) - V(t-1)              -- discrete-time Lyapunov derivative
\ Gate:  dV < 0 -> stable (crystallize);  dV >= 0 -> entropic (compost)
\
\ sigma = 292.5645193882358 = 230 * sqrt(phi)
\   (identity: sqrt(phi-1) * sqrt(phi) = 1, so 230/sqrt(phi-1) = 230*sqrt(phi))
\   With f2=318 and x*=88, V(t) lands on phi-1 = 0.6180339887... to ~13 digits.
\
\ v-prev persistence: reads V_PREV_FROM_DISK env var (set by workflow from
\ the last line of .wendy/telemetry/lyapunov.log). If unset, defaults to 0.

: try-include ( c-addr u -- )
    ['] included catch
    if  2drop
    then
;

: try-include-gradients ( c-addr u -- )
    ['] included catch
    if
        2drop
        ." gradients.fth not found. Falling back to Genesis baseline." cr
    then
;

: load-biological-state ( -- f1 f2 f3 f4 f5 f6 f7 f8 )
    1.0e0 318.0e0 0.0e0 0.0e0 101.3e0 0.0e0 0.0e0 0.0e0
;

s" connective_tissue.fth" try-include
s" compost.fth" try-include
s" contracts.fth" try-include
s" gradients.fth" try-include-gradients

: x-star ( -- f1 f2 f3 f4 f5 f6 f7 f8 )
    1.0e0 88.0e0 0.0e0 0.0e0 101.3e0 0.0e0 0.0e0 0.0e0 ;

fvariable lyap1
fvariable lyap2
fvariable lyap3
fvariable lyap4
fvariable lyap5
fvariable lyap6
fvariable lyap7
fvariable lyap8

fvariable log-V
fvariable log-dV

: 8d-lyapunov ( f1 f2 f3 f4 f5 f6 f7 f8 -- V )
    lyap8 f!
    lyap7 f!
    lyap6 f!
    lyap5 f!
    lyap4 f!
    lyap3 f!
    lyap2 f!
    lyap1 f!

    lyap1 f@ 1.0e0               f- 1.0e0               f/ fdup f*
    lyap2 f@ 88.0e0              f- 292.5645193882358e0 f/ fdup f* f+
    lyap3 f@ 0.0e0               f- 20.0e0              f/ fdup f* f+
    lyap4 f@ 0.0e0               f- 0.01e0              f/ fdup f* f+
    lyap5 f@ 101.3e0             f- 5.0e0               f/ fdup f* f+
    lyap6 f@ 0.0e0               f- 1.0e0               f/ fdup f* f+
    lyap7 f@ 0.0e0               f- 1.0e0               f/ fdup f* f+
    lyap8 f@ 0.0e0               f- 1.0e0               f/ fdup f* f+
;

variable v-prev

: load-v-prev ( -- )
    s" V_PREV_FROM_DISK" getenv
    0= if
        2drop
        x-star 8d-lyapunov v-prev f!
    else
        >float
        if   v-prev f!
        else 2drop x-star 8d-lyapunov v-prev f!
        then
    then
;

load-v-prev

: evolve-forth-cortex ( -- )
    ." Phase 1: Ingesting Live Biological Gradients..." cr
    load-biological-state
    ." Phase 2: Computing normalized 8D Lyapunov value..." cr
    8d-lyapunov
    fdup v-prev f@ f-
    log-dV f!
    log-V f!

    ."    V(t)  = " log-V  f@ f. cr
    ."    dV    = " log-dV f@ f. cr
    ." LOG_LYAPUNOV|sigma=292.5645193882358|V=" log-V  f@ f.
    ." |dV=" log-dV f@ f.
    ." |ts=" zulu-now type cr

    log-dV f@ 0.0e0 f< if
        ." Stable (dV < 0). Crystallizing mutation..." cr
        s" \ WENDY evolved this word dynamically at " s" wendy_dictionary.fth" append-to-file
        zulu-now s" wendy_dictionary.fth" append-to-file
        s\" : apiary-thermal-response ( -- ) .\" Goldstream bees adapting.\" cr ;" s" wendy_dictionary.fth" append-to-file
        ." Mutation crystallized to wendy_dictionary.fth" cr
    else
        ." Entropic (dV >= 0). Composting..." cr
        s" gemini://wendy/entropic_drift"
        ['] compost-cycle catch if
            2drop
            ." compost-cycle failed; continuing." cr
        then
    then

    load-biological-state
    8d-lyapunov
    v-prev f!
;

: WENDY-EVOLVE ( -- )
    ." WENDY Sovereign Evolution Engine" cr
    ." Metric: V(x) = Sum ((x-x*)/sigma)^2, dV = V(t) - V(t-1)" cr cr
    evolve-forth-cortex
    ." " cr
    ." Cognitive cycle complete." cr
;
