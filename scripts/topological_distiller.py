import numpy as np
import os
import hashlib
import logging

class TopologicalDistiller:
    """
    The Detective Protocol: Forages the sovereign repository, 
    reads open-science artifacts, and distills them into 8D sensory gradients.
    Zero external NLP dependencies. Pure mathematical topology.
    """
    
    @staticmethod
    def distill_file(filepath: str) -> np.ndarray:
        if not os.path.exists(filepath):
            return np.zeros(8)
            
        with open(filepath, 'rb') as f:
            raw_bytes = f.read()
            
        # Strip whitespace/ego artifacts by normalizing bytes
        clean_bytes = bytes([b for b in raw_bytes if b > 32 and b < 127])
        if not clean_bytes:
            return np.zeros(8)

        # Distill into 8 dimensions (matching Wendy's sensory input cortex)
        vector = np.zeros(8)
        chunk_size = max(1, len(clean_bytes) // 8)
        
        for i in range(8):
            start = i * chunk_size
            end = start + chunk_size if i < 7 else len(clean_bytes)
            chunk = clean_bytes[start:end]
            
            # Use SHA-256 to create a deterministic, high-variance hash of the chunk
            h = hashlib.sha256(chunk).digest()
            
            # Map the first 4 bytes of the hash to a float between -1.0 and 1.0
            val = int.from_bytes(h[:4], byteorder='big') / (2**32 - 1)
            vector[i] = (val * 2.0) - 1.0 
            
        logging.info(f"DISTILLER: Processed {filepath} into 8D gradient.")
        return vector

    @classmethod
    def forage_repository(cls, root_dir: str = ".") -> np.ndarray:
        """Scans the pantry for key ingredients and blends them into a signal pool."""
        ingredients = [
            "raw_input_stream/genesis_seed.txt",
            "wendy-cortex/forth/homoiconic_cortex.fth",
            "SOVEREIGN_ARCHITECTURE_LAW.md",
            "nasa-open-science/Module_1/readme.md"
        ]
        
        pool = []
        for path in ingredients:
            full_path = os.path.join(root_dir, path)
            if os.path.exists(full_path):
                pool.append(cls.distill_file(full_path))
                
        if not pool:
            # Fallback to random environmental noise if files are missing
            return np.random.default_rng().normal(size=(500, 8))
            
        # Expand the distilled ingredients into a 500-signal pool via harmonic interpolation
        # This gives the Circadian Rhythm a rich environment to triage
        rng = np.random.default_rng(42)
        base_pool = np.vstack(pool)
        expanded_pool = np.zeros((500, 8))
        
        for i in range(500):
            # Blend existing ingredients with slight variance to simulate environmental shifts
            idx = i % len(base_pool)
            noise = rng.normal(scale=0.1, size=8)
            expanded_pool[i] = base_pool[idx] + noise
            
        return expanded_pool
