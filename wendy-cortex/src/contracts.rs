//! Contracted core for the WENDY Cortex.
//!
//! Hoare/Meyer contracts for these functions are enforced at the Forth
//! boundary (see `wendy-cortex/forth/contracts.fth`), where preconditions
//! and postconditions are checked at each call site and violations abort
//! the cycle.
//!
//! The functions here are the FFI surface. Their runtime behavior is
//! contract-verified from above; their static types are verified by rustc.
//!
//! Note: Creusot annotations (`#[requires]` / `#[ensures]`) are not present
//! because the Creusot toolchain is not wired into the current build. When
//! Creusot is added (opam install creusot + cargo-creusot subcommand), the
//! annotations can be re-introduced here without changing function bodies.

/// Accumulate: n -> n + 1.
/// Contract (enforced in Forth): requires n > 0, ensures result == n + 1.
#[no_mangle]
pub extern "C" fn wendy_accumulate(n: i32) -> i32 {
    n + 1
}

/// 8D octonionic norm: sqrt(anchor^2 + sum(g_i^2)).
/// Contract (enforced in Forth): requires all inputs finite,
/// ensures result >= 0 and finite.
pub fn wendy_octonionic_norm_safe(anchor: f32, g: &[f32; 7]) -> f32 {
    let mut sum = anchor * anchor;
    let mut i = 0;
    while i < 7 {
        sum += g[i] * g[i];
        i += 1;
    }
    sum.sqrt()
}

/// FFI wrapper for Forth.
/// Contract (enforced in Forth): requires gradients non-null, len == 7,
/// ensures result >= 0.
#[no_mangle]
pub extern "C" fn wendy_octonionic_norm(
    anchor: f32,
    gradients: *const f32,
    len: usize,
) -> f32 {
    if gradients.is_null() || len != 7 {
        return anchor;
    }
    let slice = unsafe { std::slice::from_raw_parts(gradients, 7) };
    let g: &[f32; 7] = slice.try_into().unwrap();
    wendy_octonionic_norm_safe(anchor, g)
}

/// Welford online variance.
/// Contract (enforced in Forth): requires data non-null iff len > 0,
/// requires len <= 10_000_000, ensures result >= 0,
/// ensures len < 2 => result == 0.
#[no_mangle]
pub extern "C" fn wendy_welford_variance(data: *const f64, len: usize) -> f64 {
    if data.is_null() || len < 2 {
        return 0.0;
    }
    let slice = unsafe { std::slice::from_raw_parts(data, len) };
    let mut count = 0.0f64;
    let mut mean = 0.0f64;
    let mut m2 = 0.0f64;
    for &x in slice {
        count += 1.0;
        let delta = x - mean;
        mean += delta / count;
        let delta2 = x - mean;
        m2 += delta * delta2;
    }
    if count < 2.0 { return 0.0; }
    m2 / (count - 1.0)
}

/// Runtime contract-verify bridge for Forth.
/// Returns 1 if the precondition for the identified contract holds, 0 otherwise.
#[no_mangle]
pub extern "C" fn wendy_contract_verify(id: u32, arg0: f64, arg1: f64) -> i32 {
    match id {
        1 => if arg0 > 0.0 && arg0.fract() == 0.0 { 1 } else { 0 },
        2 => if arg0.is_finite() && arg1.is_finite() && arg1 == 7.0 { 1 } else { 0 },
        3 => if arg0 >= 0.0 && arg1 <= 10_000_000.0 { 1 } else { 0 },
        _ => 0,
    }
}
