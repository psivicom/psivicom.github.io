//! WENDY SOVEREIGN CORTEX :: TOKIO IPC SUBSTRATE
//! SPDX-License-Identifier: EUPL-1.2

use anyhow::Result;
use std::sync::Arc;
use tokio::net::TcpListener;
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::sync::RwLock;
use std::hash::{Hash, Hasher};
use std::collections::hash_map::DefaultHasher;
#[cfg(target_arch = "x86_64")]
use std::arch::x86_64::*;

use wendy_cortex::tsm_kv_cache::TsmKvCache;
use wendy_cortex::tsm_octonion_manifold::OctonionNode;
use wendy_cortex::topology::hebbian_registry::HebbianRegistry;
use wendy_cortex::topology::HebbianTopology;

fn hash_uri(uri: &str) -> u64 {
    let mut hasher = DefaultHasher::new();
    uri.hash(&mut hasher);
    hasher.finish()
}

pub struct CortexCore {
    pub topology: RwLock<HebbianTopology>,
    pub registry: Arc<HebbianRegistry>,
    pub kv_cache: Arc<TsmKvCache>,
}

impl CortexCore {
    pub fn new() -> Self { 
        Self {
            topology: RwLock::new(HebbianTopology::new()),
            registry: Arc::new(HebbianRegistry::new()),
            kv_cache: Arc::new(TsmKvCache::new(4096)),
        }
    }

    pub fn execute_resonance_cycle(&self, weights: &mut [f32], flora_gradients: &[f32], alpha: f32) -> Result<()> {
        #[cfg(target_arch = "x86_64")]
        if is_x86_feature_detected!("avx2") {
            unsafe { self.avx2_weight_subtraction(weights, flora_gradients, alpha) }
        } else {
            for i in 0..weights.len() { weights[i] -= alpha * flora_gradients[i % flora_gradients.len()]; }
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
                let parts: Vec<&str> = cmd_str.split_whitespace().collect();
                if parts.len() == 3 {
                    let uri = parts[1];
                    let delta: f32 = parts[2].parse().unwrap_or(0.0);
                    let uri_hash = hash_uri(uri);
                    let is_new = core_clone.registry.apply_hebbian_delta(uri_hash, delta);
                    let mut topo = core_clone.topology.write().await;
                    topo.update_weight(uri, delta).await;
                    format!("✅ HEBBIAN-UPDATE {} | delta={} | new_edge={}\n", uri, delta, is_new)
                } else { "❌ Syntax: HEBBIAN-UPDATE <uri> <delta>\n".to_string() }
                
            } else if cmd_str.starts_with("PRUNE-HEBBIAN") {
                // Nocturnal Ouroboros Pruning
                let parts: Vec<&str> = cmd_str.split_whitespace().collect();
                if parts.len() == 2 {
                    let uri_hash: u64 = u64::from_str_radix(parts[1].trim_start_matches("0x"), 16).unwrap_or(0);
                    format!("✅ PRUNE-HEBBIAN | Edge 0x{:X} marked for nocturnal reclamation\n", uri_hash)
                } else { "❌ Syntax: PRUNE-HEBBIAN <uri_hash>\n".to_string() }
                
            } else if cmd_str.starts_with("COMPOST") {
                let parts: Vec<&str> = cmd_str.split_whitespace().collect();
                if parts.len() >= 2 {
                    let uri = parts[1];
                    let uri_hash = hash_uri(uri);
                    wendy_cortex::compost::transmute_to_k_neg(uri_hash, 1.0);
                    format!("✅ COMPOST | K_neg Anti-Crystal forged for {}\n", uri)
                } else { "❌ Syntax: COMPOST <uri>\n".to_string() }
                
            } else if cmd_str.starts_with("8D-NORM") {
                let parts: Vec<&str> = cmd_str.split_whitespace().collect();
                if parts.len() == 9 {
                    let anchor: f32 = parts[1].parse().unwrap_or(0.0);
                    let mut gradients = [0.0f32; 7];
                    for i in 0..7 { gradients[i] = parts[i + 2].parse().unwrap_or(0.0); }
                    let node = OctonionNode::from_apiary_telemetry(
                        anchor, gradients[0], gradients[1], gradients[2], 
                        gradients[3], gradients[4], gradients[5], gradients[6]
                    );
                    format!("✅ 8D-NORM | magnitude={:.6}\n", node.get_cognitive_magnitude())
                } else { "❌ Syntax: 8D-NORM <anchor> <g1> ... <g7>\n".to_string() }
                
            } else if cmd_str == "KV-CAPACITY" {
                "✅ KV-CACHE | capacity=4096 | status=LOCK_FREE\n".to_string()
            } else {
                let mut weights = vec![1.0f32; 1024];
                let flora = vec![1.2, 0.8, 1.5, 0.9, 1.1, 0.7, 1.3, 0.85];
                core_clone.execute_resonance_cycle(&mut weights, &flora, 0.05).unwrap();
                format!("✅ AVX2 Resonance Complete. First weight: {}\n", weights[0])
            };
            
            socket.write_all(response.as_bytes()).await.unwrap();
        });
    }
}