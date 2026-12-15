import numpy as np
import json
import os
import logging
from datetime import datetime, timezone

class CircadianRhythm:
    """Manages the 24-hour cognitive cycle: Triage, Deep Work, and Consolidation."""
    
    def __init__(self, manifest_path="docs/daily_manifest.json"):
        self.manifest_path = manifest_path
        self.manifest = self._load_manifest()

    def _load_manifest(self):
        if os.path.exists(self.manifest_path):
            with open(self.manifest_path, 'r') as f:
                return json.load(f)
        return None

    def _save_manifest(self):
        os.makedirs(os.path.dirname(self.manifest_path), exist_ok=True)
        with open(self.manifest_path, 'w') as f:
            json.dump(self.manifest, f, indent=2)

    def morning_triage(self, rng: np.random.Generator):
        """Phase 1: Ingest 500 signals, filter noise, select 90, pick 3 mission-critical."""
        logging.info("CIRCADIAN: Morning Triage initiated. Scanning environmental pool...")
        
        # 1. Generate a pool of 500 complex signals (8-dimensional: e.g., solar, thermal, acoustic)
        raw_pool = rng.normal(size=(500, 8)) 
        
        # 2. Score signals by "Information Density" (variance from the mean)
        # This mathematically identifies signals that carry unique, non-noisy data
        scores = np.var(raw_pool, axis=1) 
        
        # 3. Filter Noise: Keep the top 90 high-density signals
        top_90_indices = np.argsort(scores)[-90:]
        good_signals = raw_pool[top_90_indices]
        
        # 4. Select 3 Mission-Critical Signals (Highest impact/novelty)
        critical_indices = np.argsort(scores[top_90_indices])[-3:]
        mission_critical = good_signals[critical_indices]
        
        # 5. Generate target outputs for these 3 signals (The "Goal" for the day)
        # For demonstration, we map the 8D input to a single logical output via a hidden truth
        true_weights = rng.normal(size=(8, 1))
        targets = 1 / (1 + np.exp(-(mission_critical @ true_weights))) # Sigmoid truth
        
        ts = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'
        
        self.manifest = {
            "date": ts,
            "phase": "deep_work",
            "signals_ingested": 500,
            "noise_ignored": 410,
            "good_signals_pooled": 90,
            "mission_critical": [
                {"id": 1, "input": mission_critical[0].tolist(), "target": float(targets[0]), "status": "pending"},
                {"id": 2, "input": mission_critical[1].tolist(), "target": float(targets[1]), "status": "pending"},
                {"id": 3, "input": mission_critical[2].tolist(), "target": float(targets[2]), "status": "pending"}
            ],
            "consolidation_complete": False
        }
        self._save_manifest()
        logging.info(f"CIRCADIAN: Triage complete. 410 noisy signals ignored. 3 targets locked for 18h resolution.")

    def get_current_target(self):
        """Returns the next unresolved mission-critical signal."""
        if not self.manifest or self.manifest.get("consolidation_complete"):
            return None
            
        for signal in self.manifest["mission_critical"]:
            if signal["status"] == "pending":
                return np.array(signal["input"]).reshape(1, -1), np.array([[signal["target"]]]), signal["id"]
        return None

    def mark_resolved(self, signal_id):
        """Marks a signal as resolved with excellence."""
        for signal in self.manifest["mission_critical"]:
            if signal["id"] == signal_id:
                signal["status"] = "completed"
                logging.info(f"CIRCADIAN: Signal {signal_id} resolved with excellence.")
                break
        
        # Check if all 3 are done to trigger consolidation
        if all(s["status"] == "completed" for s in self.manifest["mission_critical"]):
            self.manifest["phase"] = "consolidation"
            logging.info("CIRCADIAN: All 3 mission-critical signals resolved. Entering consolidation.")
        self._save_manifest()

    def reset_cycle(self):
        """Resets the manifest for the next 24-hour day."""
        self.manifest["consolidation_complete"] = True
        self.manifest["phase"] = "rest"
        self._save_manifest()
        logging.info("CIRCADIAN: Cycle complete. Brain is resting and consolidating memories.")
