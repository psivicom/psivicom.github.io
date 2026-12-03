use anyhow::Result;
use std::sync::Arc;
use tokio::net::TcpListener;
use tokio::io::{AsyncReadExt, AsyncWriteExt};
#[cfg(target_arch = "x86_64")]
use std::arch::x86_64::*;

pub struct CortexCore;

impl CortexCore {
    pub fn new() -> Self { Self }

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
        // Process 8 floats at a time using 256-bit YMM registers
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
        let core_clone = core.clone();
        tokio::spawn(async move {
            let mut buf = vec![0; 1024];
            let n = socket.read(&mut buf).await.unwrap_or(0);
            if n == 0 { return; }
            
            let command = String::from_utf8_lossy(&buf[..n]);
            println!("📡 Received IPC from Forth: {}", command.trim());
            
            // Dynamically allocate the weight matrix and flora gradients in RAM
            let mut weights = vec![1.0f32; 1024];
            let flora = vec![1.2, 0.8, 1.5, 0.9, 1.1, 0.7, 1.3, 0.85];
            
            // Execute true bare-metal AVX2 surgery
            core_clone.execute_resonance_cycle(&mut weights, &flora, 0.05).unwrap();
            
            let response = format!("✅ AVX2 Resonance Complete. First weight: {}\n", weights[0]);
            socket.write_all(response.as_bytes()).await.unwrap();
        });
    }
}
