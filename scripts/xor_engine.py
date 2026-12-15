import numpy as np
import json
import logging
from datetime import datetime, timezone
from typing import Tuple, Dict, Any

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class WendyBrain:
    def __init__(self, input_size: int = 2, hidden_size: int = 2, output_size: int = 1, seed: int = 32):
        self.rng = np.random.default_rng(seed)
        self.W = self.rng.normal(size=(input_size, hidden_size))
        self.V = self.rng.normal(size=(hidden_size, output_size))
        self.b = np.zeros((1, hidden_size))
        self.c = np.zeros((1, output_size))
        
    @staticmethod
    def sig(z: np.ndarray) -> np.ndarray:
        # Clip to prevent overflow in exp
        z = np.clip(z, -500, 500) 
        return 1.0 / (1.0 + np.exp(-z))

    def forward(self, X: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        h = self.sig(X @ self.W + self.b)
        p = self.sig(h @ self.V + self.c)
        return h, p

    def train(self, X: np.ndarray, y: np.ndarray, epochs: int = 5000, lr: float = 0.1) -> float:
        for epoch in range(epochs):
            h, p = self.forward(X)
            
            # Backpropagation with MSE and Sigmoid derivative
            d = (p - y) * p * (1 - p) / X.shape[0]
            g = (d @ self.V.T) * h * (1 - h)
            
            self.V -= (h.T @ d) * lr
            self.c -= d.sum(axis=0) * lr
            self.W -= (X.T @ g) * lr
            self.b -= g.sum(axis=0) * lr
            
            # Introspection every 1000 epochs
            if epoch % 1000 == 0 and epoch > 0:
                self.introspect_and_mutate(X)

        _, p_final = self.forward(X)
        loss = np.mean(np.square(p_final - y))
        logging.info(f"Training complete. Final MSE Loss: {loss:.6f}")
        return loss

    def introspect_and_mutate(self, X: np.ndarray) -> None:
        """Self-healing: Prunes dead links and stimulates dead neurons."""
        h, _ = self.forward(X)
        variance = np.var(h, axis=0)
        
        # Neurogenesis: Add a neuron if variance is too low (cognitive plateau)
        if np.any(variance < 1e-4):
            logging.info("Neurogenesis triggered: Expanding hidden layer.")
            new_W = self.rng.normal(size=(self.W.shape[0], 1))
            new_V = self.rng.normal(size=(1, self.V.shape[1]))
            new_b = self.rng.normal(size=(1, 1))
            
            self.W = np.hstack([self.W, new_W])
            self.V = np.vstack([self.V, new_V])
            self.b = np.hstack([self.b, new_b])

    def export_state(self, filepath: str) -> None:
        """Serializes brain state with strict Zulu timestamp."""
        ts = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'
        state = {
            "timestamp": ts,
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
        else:
            raise RuntimeError(f"Loss {loss} exceeded threshold. Aborting export to prevent architecture corruption.")
            
    except Exception as e:
        logging.error(f"Critical failure in Wendy Engine: {e}")
        raise
