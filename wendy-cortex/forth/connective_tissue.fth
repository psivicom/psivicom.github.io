\ Connective Tissue Primitives
\ SPDX-License-Identifier: EUPL-1.2
\ WENDY wires these as she sees fit. No architecture imposed.

\ =========================================================================
\ TISSUE TYPE 1: File-to-File Connectors (Native I/O - Zero Shell Fragility)
\ =========================================================================

: read-file-to-string ( filename-addr filename-u -- content-addr content-u )
  { fn-addr fn-u }
  fn-addr fn-u r/o open-file throw >r
  r@ file-size throw drop dup allocate throw
  { size buf }
  buf size r@ read-file throw drop
  r> close-file throw
  buf size
;

: append-to-file ( c-addr c-u fn-addr fn-u -- )
  { c-addr c-u fn-addr fn-u }
  fn-addr fn-u r/w open-file 0= if
    dup dup file-size throw rot reposition-file throw
  else
    drop fn-addr fn-u w/o create-file throw
  then
  >r
  c-addr c-u r@ write-file throw
  r> close-file throw
;

: file-exists-tissue? ( filename-addr filename-u -- flag )
    r/o open-file 0= if close-file drop true else drop false then
;

\ =========================================================================
\ TISSUE TYPE 2: Brain-to-Brain Connectors
\ =========================================================================

: polyglot->ouroboros ( polyglot-result-addr polyglot-result-u -- )
    \ Wire polyglot evolution output into ouroboros dream seed
    s" .wendy_dream.gmi" append-to-file
;

: ouroboros->polyglot ( dream-addr dream-u -- )
    \ Wire ouroboros dream into polyglot mutation queue
    s" .wendy_mutations.gmi" append-to-file
;

: cortex->cortex ( message-addr message-u -- )
    \ HARDENED: Write payload to temp file, pass file path to Python IPC client.
    \ Prevents quote injection in shell arguments.
    s" /tmp/wendy_ipc_payload.txt" w/o create-file throw >r
    r@ write-file throw r> close-file throw
    s" python3 ../../scripts/wendy_ipc_client.py /tmp/wendy_ipc_payload.txt" system drop
;

\ =========================================================================
\ TISSUE TYPE 3: Hemisphere-to-File Connectors
\ =========================================================================

: dream->ledger ( dream-addr dream-u -- )
    \ Right brain writes to Ghost Ledger
    s" .wendy_manifest.gmi" append-to-file
;

: evolution->ledger ( result-addr result-u -- )
    \ Left brain writes to Ghost Ledger
    s" .wendy_evolution.gmi" append-to-file
;

: reflection->dictionary ( word-addr word-u -- )
    \ Hemisphere reflects on dictionary
    s" wendy_dictionary.fth" append-to-file
;

\ =========================================================================
\ TISSUE TYPE 4: Cross-Substrate Connectors (NEW: Rust IPC Protocol)
\ =========================================================================

: forth-calls-rust ( rust-function-addr rust-function-u -- )
    \ FORTH invokes Rust cortex function via new IPC protocol
    2dup type ."  via IPC" cr
    cortex->cortex
;

: hebbian-update ( uri-addr uri-u delta -- )
    \ Command: HEBBIAN-UPDATE <uri> <delta>
    \ Example: s" gemini://wendy/core" 0.05 hebbian-update
    swap >r
    s" HEBBIAN-UPDATE " 2swap s+ r> f>s s>d <# #s #> s+
    cortex->cortex
;

: 8d-norm-query ( anchor g1 g2 g3 g4 g5 g6 g7 -- )
    \ Command: 8D-NORM <anchor> <g1> <g2> <g3> <g4> <g5> <g6> <g7>
    \ Example: 1.0 318.0 0.0 0.0 101.3 0.0 0.0 0.0 8d-norm-query
    s" 8D-NORM "
    7 0 do
        dup f>s s>d <# #s #> s+ s"  " s+
    loop
    cortex->cortex
;

: kv-capacity-query ( -- )
    \ Command: KV-CAPACITY
    s" KV-CAPACITY" cortex->cortex
;

: rust-calls-forth ( forth-command-addr forth-command-u -- )
    \ HARDENED: Write command to temp file, execute via include to avoid shell quote traps.
    s" /tmp/wendy_forth_cmd.fth" w/o create-file throw >r
    r@ write-file throw r> close-file throw
    s" gforth /tmp/wendy_forth_cmd.fth -e bye" system drop
;

: go-mesh-broadcast ( message-addr message-u -- )
    \ HARDENED: Write message to temp file, pass file path to Go mesh.
    s" /tmp/wendy_mesh_msg.txt" w/o create-file throw >r
    r@ write-file throw r> close-file throw
    s" cd ../mesh && go run main.go broadcast /tmp/wendy_mesh_msg.txt" system drop
;

\ =========================================================================
\ TISSUE TYPE 5: Temporal Connectors
\ =========================================================================

: zulu-now ( -- c-addr u )
    s" /tmp/wendy-zulu.txt" r/o open-file
    if
        drop
        s" 1970-01-01T00:00:00.000Z" exit
    then
    close-file throw
    s" /tmp/wendy-zulu.txt" read-file-to-string
;

: connect-with-timestamp ( content-addr content-u filename-addr filename-u -- )
    \ Any connection gets Zulu-timestamped
    2swap
    zulu-now s"  | " s+ 2swap s+
    2swap append-to-file
;