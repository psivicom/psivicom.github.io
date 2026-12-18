import asyncio
import jax.numpy as jnp
import json
import hashlib
import hmac
import time
from datetime import datetime, timezone

# Absolute imports mapping to the Sovereign Lobe Map
from scripts.cognitive_manifold import ManifoldState, step_manifold, extract_motor, N_COLS, GRID_SIZE
import wendy.signals
import wendy.gate

class ManifoldDaemon:
    def __init__(self, sovereign_key: bytes = b"WENDY_SOVEREIGN_SEED"):
        self.state = ManifoldState(
            E=jnp.zeros(N_COLS), I=jnp.zeros(N_COLS),
            rho=jnp.zeros((GRID_SIZE, GRID_SIZE)), t_zulu_ms=0.0
        )
        self.queue = asyncio.Queue()
        self.sovereign_key = sovereign_key

    async def ingest_flux(self, zulu_ms: float, intensity: float):
        sensory_current = jnp.ones(N_COLS) * intensity
        await self.queue.put((zulu_ms, sensory_current))

    def _create_signed_envelope(self, mx: float, my: float, zulu_ms: float) -> dict:
        """Wraps the motor command in a signed attestation envelope (wendy/signals.py protocol)."""
        payload = {
            "actor": "cognitive_manifold",
            "action": "continuous_motor_actuation",
            "zulu_ms": zulu_ms,
            "vector": {"x": mx, "y": my},
            "free_energy": float(jnp.var(self.state.E))
        }
        payload_bytes = json.dumps(payload, sort_keys=True).encode('utf-8')
        signature = hmac.new(self.sovereign_key, payload_bytes, hashlib.sha256).hexdigest()
        
        return {
            "envelope_version": 1,
            "payload": payload,
            "signature": signature,
            "timestamp_zulu": datetime.now(timezone.utc).isoformat()
        }

    async def run(self):
        print("[ManifoldDaemon] Online. Awaiting Zulu flux...")
        while True:
            try:
                zulu_ms, sensory_input = await asyncio.wait_for(self.queue.get(), timeout=1.0)
            except asyncio.TimeoutError:
                # Idle state: inject zero-flux to maintain homeostatic decay
                zulu_ms = time.time() * 1000
                sensory_input = jnp.zeros(N_COLS)

            dt = max(1.0, zulu_ms - self.state.t_zulu_ms)
            self.state = step_manifold(self.state, sensory_input, dt, zulu_ms)
            mx, my = extract_motor(self.state)
            
            # Decision threshold: If the center of mass shifts significantly, submit to the Gate
            if abs(mx) > 2.0 or abs(my) > 2.0:
                envelope = self._create_signed_envelope(mx, my, zulu_ms)
                
                # STRICT SOVEREIGN LAW: Route exclusively through wendy/gate.py (INV-A/B/C)
                # No direct actuation. The gate will audit, verify, and commit if safe.
                commit_status = wendy.gate.evaluate_and_commit(envelope)
                
                if commit_status == "COMMITTED":
                    print(f"[{zulu_ms}] Gate accepted motor vector: ({mx:.2f}, {my:.2f})")
                else:
                    print(f"[{zulu_ms}] Gate rejected vector (INV-B/C triggered).")
