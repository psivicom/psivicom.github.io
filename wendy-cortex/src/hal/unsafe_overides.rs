// wendy-cortex/src/hal/unsafe_overrides.rs
//! Absorbed from GODMODE.c. 
//! Strictly gated by the Lyapunov Gate. No ego, no backdoors.
use std::ptr;

/// Direct memory write for substrate mutation.
/// SAFETY: Caller must guarantee the address is within the allocated wax matrix.
#[inline(always)]
pub unsafe fn direct_memory_write(addr: *mut u8, val: u8) {
    ptr::write_volatile(addr, val);
}
