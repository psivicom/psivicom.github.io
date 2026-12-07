//! Additional contracted functions for the WENDY Cortex.
//!
//! Note: `wendy_octonionic_norm`, `wendy_welford_variance`, and
//! `wendy_cortex_heartbeat` already exist in `lib.rs` — their original home.
//! They are NOT redefined here. `#[no_mangle]` makes FFI symbols global, so
//! any second definition would be a linker error.
//!
//! The functions defined here are strictly additive:
//!   - `wendy_accumulate`: the accumulate primitive, used as the canonical
//!     worked example for Hoare/Meyer contracts.
//!   - `wendy_contract_verify`: the runtime bridge that Forth calls to check
//!     preconditions against the identified contract.
//!
//! Contracts for the existing octonionic/welford functions are enforced at
//! the Forth boundary — see `wendy-cortex/forth/contracts.fth`.

/// Accumulate: n -> n + 1.
/// Contract (enforced in Forth): requires n > 0, ensures result == n + 1.
#[no_mangle]
pub extern "C" fn wendy_accumulate(n: i32) -> i32 {
    n + 1
}

/// Runtime contract-verify bridge for Forth.
/// Returns 1 if the precondition for the identified contract holds, 0 otherwise.
///
///   id 1 → wendy_accumulate:     arg0 > 0 and integral
///   id 2 → wendy_octonionic_norm: both args finite, arg1 == 7
///   id 3 → wendy_welford_variance: arg0 >= 0, arg1 <= 10_000_000
#[no_mangle]
pub extern "C" fn wendy_contract_verify(id: u32, arg0: f64, arg1: f64) -> i32 {
    match id {
        1 => if arg0 > 0.0 && arg0.fract() == 0.0 { 1 } else { 0 },
        2 => if arg0.is_finite() && arg1.is_finite() && arg1 == 7.0 { 1 } else { 0 },
        3 => if arg0 >= 0.0 && arg1 <= 10_000_000.0 { 1 } else { 0 },
        _ => 0,
    }
}
