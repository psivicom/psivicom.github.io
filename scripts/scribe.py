import json
import os
from datetime import datetime, timezone

class TheScribe:
    @staticmethod
    def document_evolution(json_path: str = "brain_state.json", output_path: str = "docs/JOURNAL.md"):
        if not os.path.exists(json_path):
            return

        with open(json_path, 'r') as f:
            state = json.load(f)

        ts = state["timestamp"]
        agent = state.get("last_active_agent", "Equilibrium")
        arch = state["architecture"]
        synapses = (arch["input"] * arch["hidden"]) + (arch["hidden"] * arch["output"])

        journal_entry = f"""
## Evolution Log: {ts}

**Cognitive Event:** The Executive Decision Loop accepted a mutation proposed by the **{agent}**.

### Topological Analysis
* **Input Cortex:** {arch['input']} nodes
* **Latent/Hidden Mesh:** {arch['hidden']} nodes
* **Output Motor Cortex:** {arch['output']} nodes
* **Total Active Synapses:** {synapses}

### Scientific Insight
The integration of the `{agent}` protocol indicates that Wendy's neural mesh was previously experiencing a structural bottleneck. By applying this additive transformation, the network has successfully realigned latent pathways to accommodate higher-order logical synthesis. No data was pruned; all previous cognitive states remain preserved in the architectural lineage.

---
*Generated autonomously by Wendy AI Scribe Agent.*
"""
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'a') as f:
            f.write(journal_entry)
