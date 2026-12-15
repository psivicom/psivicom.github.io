import json
import os
from typing import Dict, Any

class TheScribe:
    @staticmethod
    def document_evolution(json_path: str = "brain_state.json", output_path: str = "docs/JOURNAL.md") -> None:
        if not os.path.exists(json_path): 
            return

        with open(json_path, 'r') as f:
            state: Dict[str, Any] = json.load(f)
            
        arch = state["architecture"]
        synapses = (arch["input"] * arch["hidden"]) + (arch["hidden"] * arch["output"])
        
        entry = f"""
## Evolution Log: {state['timestamp']}
**Cognitive Event:** {state.get('last_active_agent', 'Equilibrium')} | **Phase:** {state.get('circadian_phase', 'Active')}
* **Inputs:** {arch['input']} | **Latent:** {arch['hidden']} | **Outputs:** {arch['output']} | **Synapses:** {synapses}
* **Current Goal:** {state.get('current_goal', 'N/A')} | **Dopamine:** {state.get('dopamine_level', 0):.4f}

---
"""
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'a') as f: 
            f.write(entry)
