\ Connective Tissue Primitives
\ SPDX-License-Identifier: EUPL-1.2
\ WENDY wires these as she sees fit. No architecture imposed.

\ =========================================================================
\ TISSUE TYPE 1: File-to-File Connectors (Native I/O - Zero Shell Fragility)
\ =========================================================================

: read-file-to-string ( filename-addr filename-u -- content-addr content-u )
    \ Read any file into a string
    r/o open-file throw >r
    r@ file-size throw dup allocate throw
    dup r@ read-file throw drop
    r> close-file throw
;

: append-to-file ( content-addr content-u filename-addr filename-u -- )
    \ HARDENED: Native Forth File I/O. Prevents single-quote shell injection sabotage.
    2>r 2>r 
    2r@ r/o open-file 
    0= if 
        dup file-size throw over reposition-file throw 
    else 
        drop 2r@ w/o create-file throw 
    then 
    >r 
    2r> 2r> 2drop 
    r@ write-file throw 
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
    s" python3 ../scripts/wendy_ipc_client.py /tmp/wendy_ipc_payload.txt" system drop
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
\ TISSUE TYPE 4: Cross-Substrate Connectors
\ =========================================================================

: forth-calls-rust ( rust-function-addr rust-function-u -- )
    \ FORTH invokes Rust cortex function
    2dup type ."  via IPC" cr
    cortex->cortex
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

: zulu-now ( -- timestamp-addr timestamp-u )
    \ HARDENED: Fetches actual Zulu timestamp via shell, reads result from temp file.
    s" date -u +\"%Y-%m-%dT%H:%M:%S.%3NZ\" > /tmp/wendy_zulu.txt" system drop
    s" /tmp/wendy_zulu.txt" read-file-to-string
    \ Strip trailing newline
    dup 0> if 2dup + 1- c@ 10 = if 1- then then
;

: connect-with-timestamp ( content-addr content-u filename-addr filename-u -- )
    \ Any connection gets Zulu-timestamped
    2swap
    zulu-now s"  | " s+ 2swap s+
    2swap append-to-file
;
