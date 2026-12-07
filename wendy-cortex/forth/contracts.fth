\ WENDY CONTRACTS BRIDGE

s" libwendy_cortex.so" c-library wendy_cortex
    c-function wendy-accumulate wendy_accumulate n -- n
    c-function wendy-octonionic-norm wendy_octonionic_norm r n n -- r
    c-function wendy-welford-variance wendy_welford_variance a n -- r
    c-function wendy-contract-verify wendy_contract_verify n r r -- n
end-c-library

VARIABLE contract-violations
0 contract-violations !

: check-pre ( pre-addr pre-u -- )
    evaluate 0= if
        ." CONTRACT VIOLATION (precondition)" cr
        1 contract-violations +!
        abort
    then
;

: check-post ( post-addr post-u -- )
    evaluate 0= if
        ." CONTRACT VIOLATION (postcondition)" cr
        1 contract-violations +!
        abort
    then
;

: hoare-with-post ( xt pre-addr pre-u post-addr post-u -- )
    2>r 2>r
    2r@ check-pre
    execute
    2r> check-post
    2r> 2drop
;

: accumulate-contracted ( n -- n+1 )
    ['] wendy-accumulate
    s" dup 0 >"
    s" dup >r 1 + r> = swap"
    2>r 2>r
    2r@ check-pre
    execute
    2r> check-post
    2r> 2drop
;

: octonionic-contracted ( anchor grad-addr len -- norm )
    dup 7 <> if
        ." CONTRACT VIOLATION (octonionic): len must be 7" cr
        1 contract-violations +!
        abort
    then
    wendy-octonionic-norm
    fdup 0e f< if
        ." CONTRACT VIOLATION (octonionic): result < 0" cr
        1 contract-violations +!
        abort
    then
;

: welford-contracted ( data-addr len -- variance )
    dup 0< if
        ." CONTRACT VIOLATION (welford): len must be >= 0" cr
        1 contract-violations +!
        abort
    then
    wendy-welford-variance
    fdup 0e f< if
        ." CONTRACT VIOLATION (welford): result < 0" cr
        1 contract-violations +!
        abort
    then
;
