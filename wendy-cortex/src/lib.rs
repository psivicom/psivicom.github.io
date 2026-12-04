//! WENDY Crystalline Cortex: Real Science Artifacts
//! SPDX-License-Identifier: EUPL-1.2
//! Hard real-time, numerically stable telemetry processing.

/// The [8_1_7] Topological State Mesh
/// Exposes the Octonionic cognitive manifold to the Orchestrator and FFI boundary.
pub mod tsm_octonion_manifold;

/// The llm.asm Qwen Substrate (CPU-Native SIMD & mlock)
pub mod tsm_qwen_inference;

/// Lock-Free Fractal Tail-to-Head Ring Buffer
pub mod tsm_kv_cache;

// Re-export for the FORTH dictionary, Python Bridge, and Orchestrator
pub use tsm_kv_cache::TsmKvCache;
pub use tsm_qwen_inference::{pin_qwen_to_cache, qwen_rope_simd_avx2, BlockQ4K};

/// Calculates the sample variance of a massive telemetry stream (e.g., SAR backscatter)
/// using Welford's Online Algorithm to prevent catastrophic floating-point cancellation.
/// 
/// # Safety
/// The caller must ensure `data` points to a valid array of `len` f64 elements.
#[no_mangle]
pub extern "C" fn wendy_welford_variance(data: *const f64, len: usize) -> f64 {
    if data.is_null() || len == 0 {
        return 0.0;
    }

    let slice = unsafe { std::slice::from_raw_parts(data, len) };
    
    let mut count: f64 = 0.0;
    let mut mean: f64 = 0.0;
    let mut m2: f64 = 0.0;

    // LLVM will auto-vectorize this loop in --release mode (SIMD optimization)
    for &x in slice {
        count += 1.0;
        let delta = x - mean;
        mean += delta / count;
        let delta2 = x - mean;
        m2 += delta * delta2;
    }

    if count < 2.0 {
        return 0.0;
    }
    
    // Return sample variance (Bessel's correction)
    m2 / (count - 1.0)
}

/// Base heartbeat to verify the C-FFI boundary is intact.
#[no_mangle]
pub extern "C" fn wendy_cortex_heartbeat() -> i32 {
    1
}

/// FFI Bridge for the 8D Cognitive Magnitude (Lyapunov Norm)
/// Allows the Python App Doctrine to query the Rust Forge for the exact [8_1_7] norm.
/// 
/// # Safety
/// The caller must ensure `gradients` points to a valid array of exactly 7 f32 elements.
#[no_mangle]
pub extern "C" fn wendy_octonionic_norm(anchor: f32, gradients: *const f32, len: usize) -> f32 {
    if gradients.is_null() || len != 7 {
        return anchor; // Fallback to 1D Real axis if 7D gradients are missing or malformed
    }
    
    let g_slice = unsafe { std::slice::from_raw_parts(gradients, 7) };
    let mut sum = anchor * anchor;
    for &g in g_slice {
        sum += g * g;
    }
    sum.sqrt()
}
