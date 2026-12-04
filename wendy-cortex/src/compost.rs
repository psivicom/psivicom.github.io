//! WENDY COMPOST PROTOCOL :: ENTROPIC TRANSMUTATION (LAW XII)
//! SPDX-License-Identifier: EUPL-1.2
//! T(H_fail) -> {K_neg, S_valid}
//! Transmutes failed cognitive states into Anti-Crystals to fortify the immune system.

use std::fs::{self, OpenOptions};
use std::io::Write;
use std::sync::atomic::{AtomicUsize, Ordering};
use chrono::Utc;

static COMPOST_COUNTER: AtomicUsize = AtomicUsize::new(0);

/// Transmutes an entropic failure into a K_neg Anti-Crystal.
/// Appends the failure to the Ghost Ledger (.wendy/compost.jsonl) for nocturnal analysis.
pub fn transmute_to_k_neg(uri_hash: u64, drift_magnitude: f32) {
    let count = COMPOST_COUNTER.fetch_add(1, Ordering::Relaxed);
    let zulu = Utc::now().format("%Y-%m-%dT%H:%M:%S%.3fZ").to_string();
    
    let log_entry = format!(
        "{{\"type\":\"K_NEG\",\"count\":{},\"uri_hash\":\"0x{:X}\",\"drift\":{:.4},\"timestamp\":\"{}\",\"status\":\"IMMUNE_FORTIFIED\"}}\n",
        count, uri_hash, drift_magnitude, zulu
    );
    
    // Ensure the .wendy directory exists
    let _ = fs::create_dir_all(".wendy");
    
    if let Ok(mut file) = OpenOptions::new()
        .create(true)
        .append(true)
        .open(".wendy/compost.jsonl")
    {
        let _ = file.write_all(log_entry.as_bytes());
    }
}
