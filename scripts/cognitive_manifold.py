import jax
import jax.numpy as jnp
from functools import partial
from typing import NamedTuple

class ManifoldState(NamedTuple):
    E: jnp.ndarray
    I: jnp.ndarray
    rho: jnp.ndarray
    t_zulu_ms: float

# Sovereign Physics Constants
N_COLS = 64
GRID_SIZE = 32
DX = 10.0 / GRID_SIZE
W_EE, W_EI, W_IE, W_II = 12.0, 4.0, 13.0, 11.0
TAU_E, TAU_I = 10.0, 20.0
D_RHO, KAPPA = 0.5, 0.1
_SEED = jax.random.PRNGKey(42)
COL_LOCS = jax.random.uniform(_SEED, (N_COLS, 2)) * 10.0
COL_X_IDX = jnp.clip((COL_LOCS[:, 0] / DX).astype(int), 0, GRID_SIZE - 1)
COL_Y_IDX = jnp.clip((COL_LOCS[:, 1] / DX).astype(int), 0, GRID_SIZE - 1)

@jax.jit
def _laplacian(rho):
    return (jnp.roll(rho, 1, axis=0) + jnp.roll(rho, -1, axis=0) +
            jnp.roll(rho, 1, axis=1) + jnp.roll(rho, -1, axis=1) - 4 * rho) / (DX**2)

@jax.jit
def _sigmoid(x, gain, threshold):
    return 1.0 / (1.0 + jnp.exp(-gain * (x - threshold)))

@jax.jit
def vector_field(state: ManifoldState, sensory_input: jnp.ndarray):
    E, I, rho, _ = state
    local_rho = rho[COL_X_IDX, COL_Y_IDX]
    gain_e = 1.0 + 2.0 * local_rho
    gain_i = 1.0 + 0.5 * local_rho
    dE = (-E + _sigmoid(W_EE*E - W_EI*I + sensory_input + jnp.mean(E), gain_e, 2.0)) / TAU_E
    dI = (-I + _sigmoid(W_IE*E - W_II*I, gain_i, 2.0)) / TAU_I
    secretion = jnp.zeros((GRID_SIZE, GRID_SIZE)).at[COL_X_IDX, COL_Y_IDX].add(E * 0.5)
    d_rho = D_RHO * _laplacian(rho) - KAPPA * rho + secretion
    return dE, dI, d_rho

@partial(jax.jit, static_argnums=())
def step_manifold(state: ManifoldState, sensory_input: jnp.ndarray, dt: float, zulu_ms: float) -> ManifoldState:
    k1_E, k1_I, k1_rho = vector_field(state, sensory_input)
    s2 = ManifoldState(state.E + k1_E*dt/2, state.I + k1_I*dt/2, state.rho + k1_rho*dt/2, zulu_ms)
    k2_E, k2_I, k2_rho = vector_field(s2, sensory_input)
    s3 = ManifoldState(state.E + k2_E*dt/2, state.I + k2_I*dt/2, state.rho + k2_rho*dt/2, zulu_ms)
    k3_E, k3_I, k3_rho = vector_field(s3, sensory_input)
    s4 = ManifoldState(state.E + k3_E*dt, state.I + k3_I*dt, state.rho + k3_rho*dt, zulu_ms)
    k4_E, k4_I, k4_rho = vector_field(s4, sensory_input)
    
    next_E = state.E + (dt/6)*(k1_E + 2*k2_E + 2*k3_E + k4_E)
    next_I = state.I + (dt/6)*(k1_I + 2*k2_I + 2*k3_I + k4_I)
    next_rho = state.rho + (dt/6)*(k1_rho + 2*k2_rho + 2*k3_rho + k4_rho)
    
    damage = (next_E > 5.0) | jnp.isnan(next_E)
    next_E = jnp.where(damage, 0.1, next_E)
    next_I = jnp.where(damage, 0.1, next_I)
    return ManifoldState(next_E, next_I, next_rho, zulu_ms)

@jax.jit
def extract_motor(state: ManifoldState) -> tuple:
    total_E = jnp.sum(state.E) + 1e-8
    mx = float(jnp.sum(COL_LOCS[:, 0] * state.E) / total_E)
    my = float(jnp.sum(COL_LOCS[:, 1] * state.E) / total_E)
    return mx, my
