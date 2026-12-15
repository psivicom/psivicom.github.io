import numpy as np
import json
import logging
import os
from datetime import datetime, timezone

DEFAULT_AGENTS = {
    "Healer":      {"role": "Reconnects dormant pathways",     "icon": "⚕", "color": "#00ff88"},
    "Synthesizer": {"role": "Synthesizes creative patterns",   "icon": "✦", "color": "#ff00ff"},
    "Architect":   {"role": "Neurogenesis — grows neurons",    "icon": "⌘", "color": "#00d4ff"},
    "Critic":      {"role": "Clips runaway weights",           "icon": "⚖", "color": "#ff4444"},
    "Explorer":    {"role": "Random weight-space exploration", "icon": "➤", "color": "#ffaa00"},
    "Guardian":    {"role": "Protects critical weights",       "icon": "◈", "color": "#88aaff"},
    "Oracle":      {"role": "Predicts loss trajectory",        "icon": "◉", "color": "#aaff88"},
    "Sentinel":    {"role": "Detects anomalies, resets brain", "icon": "◬", "color": "#ff88aa"},
}

SYNERGY_FLOOR = 0.15   # change #2 — agents can always recover from here

class AgentEcosystem:
    def __init__(self, ledger_path="docs/agent_ledger.json"):
        self.ledger_path = ledger_path
        self.ledger = {}
        for name, meta in DEFAULT_AGENTS.items():
            self.ledger[name] = {
                "success": 0, "failure": 0,
                "synergy_score": 0.5, "tier": "Peripheral",
                "role": meta["role"], "icon": meta["icon"], "color": meta["color"]
            }
        if os.path.exists(self.ledger_path):
            try:
                with open(self.ledger_path, 'r') as f:
                    loaded = json.load(f)
                for name, meta in DEFAULT_AGENTS.items():
                    if name not in loaded:
                        loaded[name] = {"success": 0, "failure": 0, "synergy_score": 0.5,
                                        "tier": "Peripheral", **meta}
                    else:
                        loaded[name].setdefault("role", meta["role"])
                        loaded[name].setdefault("icon", meta["icon"])
                        loaded[name].setdefault("color", meta["color"])
                self.ledger = loaded
            except Exception:
                pass

    def record_outcome(self, agent_name: str, accepted: bool, loss_delta: float):
        if agent_name not in self.ledger:
            meta = DEFAULT_AGENTS.get(agent_name, {"role": "Unknown", "icon": "◆", "color": "#ffffff"})
            self.ledger[agent_name] = {"success": 0, "failure": 0, "synergy_score": 0.5,
                                       "tier": "Peripheral", **meta}
        if accepted:
            self.ledger[agent_name]["success"] += 1
            self.ledger[agent_name]["synergy_score"] = min(1.0, self.ledger[agent_name]["synergy_score"] + 0.05)
        else:
            self.ledger[agent_name]["failure"] += 1
            # Floor at SYNERGY_FLOOR so a bad streak never permanently exiles an agent
            self.ledger[agent_name]["synergy_score"] = max(
                SYNERGY_FLOOR, self.ledger[agent_name]["synergy_score"] - 0.05)
            self.perform_autopsy(agent_name, loss_delta)

    def perform_autopsy(self, agent_name: str, loss_delta: float):
        if abs(loss_delta) > 0.5:
            diagnosis = "Reckless"
        elif abs(loss_delta) < 0.001:
            diagnosis = "Timid"
        else:
            diagnosis = "Misaligned"
        if self.ledger[agent_name]["synergy_score"] < 0.3:
            self.ledger[agent_name]["tier"] = "Peripheral"
        logging.info(f"AUTOPSY [{agent_name}]: {diagnosis} (Δ={loss_delta:+.4f})")

    def promote_to_critical_brain(self):
        for agent in self.ledger:
            if self.ledger[agent]["synergy_score"] > 0.7:
                self.ledger[agent]["tier"] = "Critical"

    def export_ledger(self):
        os.makedirs(os.path.dirname(self.ledger_path), exist_ok=True)
        with open(self.ledger_path, 'w') as f:
            json.dump(self.ledger, f, indent=2)