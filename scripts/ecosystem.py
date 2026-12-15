import numpy as np
import json
import logging
import os
from datetime import datetime, timezone

class AgentEcosystem:
    def __init__(self, ledger_path="docs/agent_ledger.json"):
        self.ledger_path = ledger_path
        self.ledger = {
            "Healer": {"success": 0, "failure": 0, "synergy_score": 0.5, "tier": "Peripheral"},
            "Synthesizer": {"success": 0, "failure": 0, "synergy_score": 0.5, "tier": "Peripheral"},
            "Architect": {"success": 0, "failure": 0, "synergy_score": 0.5, "tier": "Peripheral"},
            "Critic": {"success": 0, "failure": 0, "synergy_score": 0.5, "tier": "Peripheral"}
        }
        if os.path.exists(self.ledger_path):
            try:
                with open(self.ledger_path, 'r') as f:
                    self.ledger = json.load(f)
            except:
                pass

    def record_outcome(self, agent_name: str, accepted: bool, loss_delta: float):
        ts = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'
        if agent_name not in self.ledger:
            self.ledger[agent_name] = {"success": 0, "failure": 0, "synergy_score": 0.5, "tier": "Peripheral"}
            
        if accepted:
            self.ledger[agent_name]["success"] += 1
            self.ledger[agent_name]["synergy_score"] = min(1.0, self.ledger[agent_name]["synergy_score"] + 0.05)
            logging.info(f"[{ts}] ECOSYSTEM: {agent_name} promoted. Synergy increased.")
        else:
            self.ledger[agent_name]["failure"] += 1
            self.ledger[agent_name]["synergy_score"] = max(0.0, self.ledger[agent_name]["synergy_score"] - 0.05)
            self.perform_autopsy(agent_name, loss_delta)

    def perform_autopsy(self, agent_name: str, loss_delta: float):
        ts = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'
        if abs(loss_delta) > 0.5:
            diagnosis = "Reckless"
        elif abs(loss_delta) < 0.001:
            diagnosis = "Timid"
        else:
            diagnosis = "Misaligned"
        logging.warning(f"[{ts}] AUTOPSY ({agent_name}): {diagnosis}")
        if self.ledger[agent_name]["synergy_score"] < 0.3:
            self.ledger[agent_name]["tier"] = "Peripheral"

    def promote_to_critical_brain(self):
        for agent in self.ledger:
            if self.ledger[agent]["synergy_score"] > 0.7:
                self.ledger[agent]["tier"] = "Critical"
                
    def export_ledger(self):
        os.makedirs(os.path.dirname(self.ledger_path), exist_ok=True)
        with open(self.ledger_path, 'w') as f:
            json.dump(self.ledger, f, indent=2)
