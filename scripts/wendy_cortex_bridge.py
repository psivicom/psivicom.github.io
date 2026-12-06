#!/usr/bin/env python3
"""
WENDY CORTEX BRIDGE :: RUST FFI LOADER
Protocol: ctypes, Zero-Dependency, Cross-Platform Memory Safety
Target: libwendy_cortex.so / .dylib / .dll
"""
import ctypes
import os
import sys
import math
import platform
from pathlib import Path
from typing import List, Optional
from datetime import datetime, timezone

def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

class CortexBridge:
    def __init__(self):
        self.lib = self._load_library()
        if self.lib:
            self._configure_signatures()

    def _load_library(self) -> Optional[ctypes.CDLL]:
        """Locates and loads the compiled Rust artifact."""
        system = platform.system()
        if system == "Linux":
            lib_name = "libwendy_cortex.so"
        elif system == "Darwin":
            lib_name = "libwendy_cortex.dylib"
        elif system == "Windows":
            lib_name = "wendy_cortex.dll"
        else:
            print(f"[{zulu_now()}] [CORTEX] Unsupported OS: {system}")
            return None

        search_paths = [
            Path(__file__).resolve().parent.parent / "wendy-cortex" / "target" / "release" / lib_name,
            Path(__file__).resolve().parent.parent / "target" / "release" / lib_name,
            Path(__file__).resolve().parent.parent / lib_name,
        ]

        for path in search_paths:
            if path.exists():
                try:
                    return ctypes.CDLL(str(path))
                except OSError as e:
                    print(f"[{zulu_now()}] [CORTEX] Failed to load {path}: {e}")
                    return None
                    
        print(f"[{zulu_now()}] [CORTEX] {lib_name} not found. FFI Offline.")
        return None

    def _configure_signatures(self):
        """Strictly maps the Rust C-ABI to Python ctypes."""
        self.lib.wendy_octonionic_norm.argtypes = [
            ctypes.c_float, 
            ctypes.POINTER(ctypes.c_float), 
            ctypes.c_size_t
        ]
        self.lib.wendy_octonionic_norm.restype = ctypes.c_float

        self.lib.wendy_cortex_heartbeat.argtypes = []
        self.lib.wendy_cortex_heartbeat.restype = ctypes.c_int

    def is_alive(self) -> bool:
        if not self.lib:
            return False
        try:
            return self.lib.wendy_cortex_heartbeat() == 1
        except Exception:
            return False

    def calculate_norm(self, anchor: float, gradients: List[float]) -> float:
        """Safely passes a Python list to a Rust raw pointer, or falls back to Python math."""
        if len(gradients) != 7:
            raise ValueError(f"Octonionic manifold requires exactly 7 imaginary gradients. Got {len(gradients)}.")

        if not self.lib:
            # Pure Python Fallback if Rust binary is not compiled
            sum_squares = (anchor * anchor) + sum(g * g for g in gradients)
            return math.sqrt(sum_squares)
            
        c_array = (ctypes.c_float * 7)(*gradients)
        return self.lib.wendy_octonionic_norm(
            ctypes.c_float(anchor), 
            ctypes.cast(c_array, ctypes.POINTER(ctypes.c_float)), 
            ctypes.c_size_t(7)
        )

cortex = CortexBridge()
