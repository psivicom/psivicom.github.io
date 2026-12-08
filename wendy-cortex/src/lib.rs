//! WENDY Crystalline Cortex: Real Science Artifacts
//! SPDX-License-Identifier: EUPL-1.2
//! Hard real-time, numerically stable telemetry processing.

/// The [8_1_7] Topological State Mesh

/// Contracted core: Hoare-style requires/ensures, verified by Creusot.
pub mod contracts;
pub mod topology;

/// The llm.asm Qwen Substrate (CPU-Native SIMD & mlock)
pub mod tsm_qwen_inference;

/// Lock-Free Fractal Tail-to-Head Ring Buffer
pub mod tsm_kv_cache;

/// The Compost Protocol (Law XII: Entropic Transmutation)
pub mod compost;

/// The 8-Dimensional Octonion Manifold (Cognitive Anchor)
pub mod tsm_octonion_manifold;

/// The Emergence Observer (Law XVI: Ricci Flow & Topological Phase Transitions)
pub mod emergence_observer;

// Re-export for the FORTH dictionary, Python Bridge, and Orchestrator
pub use tsm_kv_cache::TsmKvCache;
pub use tsm_qwen_inference::{pin_qwen_to_cache, qwen_rope_simd_avx2, BlockQ4K};
pub use emergence_observer::{THETA_CRIT, LYAPUNOV_PHI_INV};

/// Calculates the sample variance of a massive telemetry stream (e.g., SAR backscatter)
/// using Welford's Online Algorithm to prevent catastrophic floating-point cancellation.
#[no_mangle]
pub extern "C" fn wendy_welford_variance(data: *const f64, len: usize) -> f64 {
    if data.is_null() || len == 0 { return 0.0; }
    let slice = unsafe { std::slice::from_raw_parts(data, len) };
    let mut count: f64 = 0.0;
    let mut mean: f64 = 0.0;
    let mut m2: f64 = 0.0;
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

#[no_mangle]
pub extern "C" fn wendy_cortex_heartbeat() -> i32 { 1 }

#[no_mangle]
pub extern "C" fn wendy_octonionic_norm(anchor: f32, gradients: *const f32, len: usize) -> f32 {
    if gradients.is_null() || len != 7 { return anchor; }
    let g_slice = unsafe { std::slice::from_raw_parts(gradients, 7) };
    let mut sum = anchor * anchor;
    for &g in g_slice { sum += g * g; }
    sum.sqrt()
}

/// Evaluates the Cosmic Invariant (Golden Ratio threshold) for dimensional expansion.
/// Pure, stateless FFI hook to preserve lock-free stigmergy (Python/FORTH manages the manifold state).
/// Returns 1 if accretion_weight >= THETA_CRIT (Phase Transition crystallized), 0 otherwise.
#[no_mangle]
pub extern "C" fn wendy_check_phase_transition(accretion_weight: f64) -> i32 {
    if accretion_weight >= emergence_observer::THETA_CRIT { 1 } else { 0 }
}
