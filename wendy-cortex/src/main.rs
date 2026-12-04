//! WENDY SOVEREIGN CORTEX :: TOKIO IPC SUBSTRATE
//! SPDX-License-Identifier: EUPL-1.2
//! Protocol: Lock-Free CAS, AVX2 SIMD, 8D Octonionic Manifold

use anyhow::Result;
use std::sync::Arc;
use tokio::net::TcpListener;
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::sync::RwLock;
#[cfg(target_arch = "x86_64")]
use std::arch::x86_64::*;

// Import the crystallized TSM modules
use crate::tsm_kv_cache::TsmKvCache;
use crate::tsm_octonion_manifold::OctonionNode;
use crate::topology::hebbian_registry::HebbianRegistry;
use crate::topology::HebbianTopology;

pub struct CortexCore {
    /// The Lock-Free Hebbian Cognitive Graph (Mutex-wrapped for async mutation)
    pub topology: RwLock<HebbianTopology>,
    
    /// The Lock-Free Edge Registry (Atomic CAS)
    pub registry: Arc<HebbianRegistry>,
    
    /// The Fractal Tail-to-Head Ring Buffer (CPU L3 SRAM)
    pub kv_cache: Arc<TsmKvCache>,
}

impl CortexCore {
    pub fn new() -> Self { 
        Self {
            topology: RwLock::new(HebbianTopology::new()),
            registry: Arc::new(HebbianRegistry::new()),
            // Initialize KV-Cache with 4096 capacity (Power of 2 for fractal wrapping)
            kv_cache: Arc::new(TsmKvCache::new(4096)),
        }
    }

    /// Legacy AVX2 Resonance Cycle (Preserved for backward compatibility)
    pub fn execute_resonance_cycle(&self, weights: &mut [f32], flora_gradients: &[f32], alpha: f32) -> Result<()> {
        #[cfg(target_arch = "x86_64")]
        if is_x86_feature_detected!("avx2") {
            unsafe { self.avx2_weight_subtraction(weights, flora_gradients, alpha) }
        } else {
            println!("⚠️ AVX2 not available, falling back to scalar math.");
            for i in 0..weights.len() {
                weights[i] -= alpha * flora_gradients[i % flora_gradients.len()];
            }
        }
        Ok(())
    }

    #[cfg(target_arch = "x86_64")]
    #[target_feature(enable = "avx2")]
    unsafe fn avx2_weight_subtraction(&self, weights: &mut [f32], flora_gradients: &[f32], alpha: f32) {
        let v_alpha = _mm256_set1_ps(alpha);
        let mut i = 0;
        while i + 8 <= weights.len() {
            let v_weights = _mm256_loadu_ps(weights.as_ptr().add(i));
            let v_flora = _mm256_loadu_ps(flora_gradients.as_ptr().add(i % flora_gradients.len()));
            let v_intervention = _mm256_mul_ps(v_flora, v_alpha);
            let v_result = _mm256_sub_ps(v_weights, v_intervention);
            _mm256_storeu_ps(weights.as_mut_ptr().add(i), v_result);
            i += 8;
        }
    }
}

#[tokio::main]
async fn main() -> Result<()> {
    println!("🧠 WENDY Sovereign Cortex Online. Binding IPC Port 1966...");
    let listener = TcpListener::bind("127.0.0.1:1966").await?;
    println!("✅ IPC Port 1966 bound. Awaiting Forth connective tissue...");

    let core = Arc::new(CortexCore::new());

    loop {
        let (mut socket, _) = listener.accept().await?;
        let core_clone = core.clone();
        
        tokio::spawn(async move {
            let mut buf = vec![0; 4096];
            let n = socket.read(&mut buf).await.unwrap_or(0);
            if n == 0 { return; }
            
            let command = String::from_utf8_lossy(&buf[..n]);
            let cmd_str = command.trim();
            println!("📡 Received IPC from Forth: {}", cmd_str);
            
            let response = if cmd_str.starts_with("HEBBIAN-UPDATE") {
                // Command: HEBBIAN-UPDATE <uri> <delta>
                let parts: Vec<&str> = cmd_str.split_whitespace().collect();
                if parts.len() == 3 {
                    let uri = parts[1];
                    let delta: f32 = parts[2].parse().unwrap_or(0.0);
                    
                    // 1. Update the Lock-Free Registry (Atomic CAS)
                    let uri_hash = fxhash::hash64(uri);
                    let is_new = core_clone.registry.apply_hebbian_delta(uri_hash, delta);
                    
                    // 2. Update the Async Topology (Mutex)
                    let mut topo = core_clone.topology.write().await;
                    topo.update_weight(uri, delta).await;
                    
                    format!("✅ HEBBIAN-UPDATE {} | delta={} | new_edge={}\n", uri, delta, is_new)
                } else {
                    "❌ Syntax: HEBBIAN-UPDATE <uri> <delta>\n".to_string()
                }
                
            } else if cmd_str.starts_with("8D-NORM") {
                // Command: 8D-NORM <anchor> <g1> <g2> <g3> <g4> <g5> <g6> <g7>
                let parts: Vec<&str> = cmd_str.split_whitespace().collect();
                if parts.len() == 9 {
                    let anchor: f32 = parts[1].parse().unwrap_or(0.0);
                    let mut gradients = [0.0f32; 7];
                    for i in 0..7 {
                        gradients[i] = parts[i + 2].parse().unwrap_or(0.0);
                    }
                    
                    let node = OctonionNode::from_apiary_telemetry(
                        anchor, gradients[0], gradients[1], gradients[2], 
                        gradients[3], gradients[4], gradients[5], gradients[6]
                    );
                    let norm = node.get_cognitive_magnitude();
                    
                    format!("✅ 8D-NORM | magnitude={:.6}\n", norm)
                } else {
                    "❌ Syntax: 8D-NORM <anchor> <g1> ... <g7>\n".to_string()
                }
                
            } else if cmd_str == "KV-CAPACITY" {
                format!("✅ KV-CACHE | capacity=4096 | status=LOCK_FREE\n")
                
            } else {
                // Fallback: Legacy AVX2 Resonance
                let mut weights = vec![1.0f32; 1024];
                let flora = vec![1.2, 0.8, 1.5, 0.9, 1.1, 0.7, 1.3, 0.85];
                core_clone.execute_resonance_cycle(&mut weights, &flora, 0.05).unwrap();
                format!("✅ AVX2 Resonance Complete. First weight: {}\n", weights[0])
            };
            
            socket.write_all(response.as_bytes()).await.unwrap();
        });
    }
}
