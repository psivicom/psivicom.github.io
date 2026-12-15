import numpy as np
import json
import os
import logging
from datetime import datetime, timezone
from topological_distiller import TopologicalDistiller

class CircadianRhythm:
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
        logging.info("CIRCADIAN: Morning Triage initiated. Foraging sovereign repository...")
        
        # UPGRADE: Attempt to forage the repository for semantic ingredients
        try:
            raw_pool = TopologicalDistiller.forage_repository(".")
            if raw_pool.shape != (500, 8):
                raise ValueError("Distiller returned unexpected shape.")
        except Exception as e:
            logging.warning(f"CIRCADIAN: Distiller failed ({e}). Falling back to environmental noise.")
            raw_pool = rng.normal(size=(500, 8))

        scores = np.var(raw_pool, axis=1) 
        top_90_indices = np.argsort(scores)[-90:]
        good_signals = raw_pool[top_90_indices]
        critical_indices = np.argsort(scores[top_90_indices])[-3:]
        mission_critical = good_signals[critical_indices]
        
        true_weights = rng.normal(size=(8, 1))
        
        # FIX: Added .flatten() to convert the (3,1) matrix into a (3,) scalar array
        targets = (1 / (1 + np.exp(-(mission_critical @ true_weights)))).flatten()
        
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
        logging.info(f"CIRCADIAN: Triage complete. 410 noisy signals ignored. 3 targets locked.")

    def get_current_target(self):
        if not self.manifest or self.manifest.get("consolidation_complete"):
            return None
        for signal in self.manifest["mission_critical"]:
            if signal["status"] == "pending":
                return np.array(signal["input"]).reshape(1, -1), np.array([[signal["target"]]]), signal["id"]
        return None

    def mark_resolved(self, signal_id):
        for signal in self.manifest["mission_critical"]:
            if signal["id"] == signal_id:
                signal["status"] = "completed"
                logging.info(f"CIRCADIAN: Signal {signal_id} resolved with excellence.")
                break
        if all(s["status"] == "completed" for s in self.manifest["mission_critical"]):
            self.manifest["phase"] = "consolidation"
            logging.info("CIRCADIAN: All 3 mission-critical signals resolved. Entering consolidation.")
        self._save_manifest()

    def reset_cycle(self):
        self.manifest["consolidation_complete"] = True
        self.manifest["phase"] = "rest"
        self._save_manifest()
