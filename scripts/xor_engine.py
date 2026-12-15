import numpy as np
import json
import logging
import os
from datetime import datetime, timezone
from subconscious import SubconsciousMesh, WendyExecutive
from ecosystem import AgentEcosystem
from scribe import TheScribe

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class WendyBrain:
    def __init__(self, input_size: int = 2, hidden_size: int = 4, output_size: int = 1, seed: int = 32):
        self.rng = np.random.default_rng(seed)
        limit_W = np.sqrt(6.0 / (input_size + hidden_size))
        self.W = self.rng.uniform(-limit_W, limit_W, size=(input_size, hidden_size))
        limit_V = np.sqrt(6.0 / (hidden_size + output_size))
        self.V = self.rng.uniform(-limit_V, limit_V, size=(hidden_size, output_size))
        self.b = np.zeros((1, hidden_size))
        self.c = np.zeros((1, output_size))
        self.last_active_agent = "Initialization"
        
    @staticmethod
    def sig(z: np.ndarray) -> np.ndarray:
        z = np.clip(z, -500, 500) 
        return 1.0 / (1.0 + np.exp(-z))

    def forward(self, X: np.ndarray):
        h = self.sig(X @ self.W + self.b)
        p = self.sig(h @ self.V + self.c)
        return h, p

    def train(self, X: np.ndarray, y: np.ndarray, epochs: int = 10000, lr: float = 1.0) -> float:
        subconscious = SubconsciousMesh(self.rng)
        ecosystem = AgentEcosystem()
        
        for epoch in range(epochs):
            h, p = self.forward(X)
            d = (p - y) * p * (1 - p) / X.shape[0]
            g = (d @ self.V.T) * h * (1 - h)
            self.V -= (h.T @ d) * lr
            self.c -= d.sum(axis=0) * lr
            self.W -= (X.T @ g) * lr
            self.b -= g.sum(axis=0) * lr
            
            if np.any(np.var(h, axis=0) < 1e-5):
                crude_data = self.W[:, np.var(h, axis=0) < 1e-5]
                WendyExecutive.prepare_fruit_salad(self, subconscious, crude_data.flatten(), epoch)
            
            if epoch % 500 == 0 and epoch > 0:
                agent_action = WendyExecutive.evaluate_and_apply(self, subconscious, X, y, epoch, ecosystem)
                self.last_active_agent = agent_action

        ecosystem.export_ledger()
        _, p_final = self.forward(X)
        loss = np.mean(np.square(p_final - y))
        logging.info(f"Training complete. Final MSE Loss: {loss:.6f}")
        return loss

    def export_state(self, filepath: str) -> None:
        ts = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'
        state = {
            "timestamp": ts,
            "last_active_agent": getattr(self, 'last_active_agent', 'Equilibrium'),
            "W": self.W.tolist(),
            "V": self.V.tolist(),
            "b": self.b.tolist(),
            "c": self.c.tolist(),
            "architecture": {
                "input": self.W.shape[0],
                "hidden": self.W.shape[1],
                "output": self.V.shape[1]
            }
        }
        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else '.', exist_ok=True)
        with open(filepath, 'w') as f:
            json.dump(state, f, indent=2)
        logging.info(f"Brain state exported to {filepath} at {ts}")

if __name__ == "__main__":
    X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
    y = np.array([[0], [1], [1], [0]])
    
    try:
        brain = WendyBrain()
        loss = brain.train(X, y)
        
        if loss < 0.05:
            brain.export_state("brain_state.json")
            TheScribe.document_evolution("brain_state.json", "docs/JOURNAL.md")
        else:
            raise RuntimeError(f"Loss {loss} exceeded threshold. Aborting export.")
            
    except Exception as e:
        logging.error(f"Critical failure in Wendy Engine: {e}")
        raise
