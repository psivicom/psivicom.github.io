import json
import logging
import os
from datetime import datetime, timezone

def generate_mermaid_topology(json_path: str, output_path: str) -> None:
    if not os.path.exists(json_path):
        raise FileNotFoundError(f"Brain state file not found at {json_path}")

    with open(json_path, 'r') as f:
        state = json.load(f)

    arch = state["architecture"]
    W = state["W"]
    V = state["V"]
    ts = state["timestamp"]

    mermaid = ["graph LR;"]
    mermaid.append(f"    subgraph Wendy AI Brain [Updated: {ts}]")
    
    # Input Nodes
    for i in range(arch["input"]):
        mermaid.append(f"        I{i}((Input {i}))")
        
    # Hidden Nodes
    for h in range(arch["hidden"]):
        mermaid.append(f"        H{h}((Hidden {h}))")
        
    # Output Nodes
    for o in range(arch["output"]):
        mermaid.append(f"        O{o}((Output {o}))")

    # Edges (Weights)
    for i in range(arch["input"]):
        for h in range(arch["hidden"]):
            weight = W[i][h]
            # Visual mapping: thickness/color based on weight magnitude and sign
            style = "stroke:green,stroke-width:3px" if weight > 0.5 else "stroke:red,stroke-width:3px" if weight < -0.5 else "stroke:gray,stroke-width:1px"
            mermaid.append(f"        I{i} -- {weight:.2f} --> H{h}::{style};")

    for h in range(arch["hidden"]):
        for o in range(arch["output"]):
            weight = V[h][o]
            style = "stroke:green,stroke-width:3px" if weight > 0.5 else "stroke:red,stroke-width:3px" if weight < -0.5 else "stroke:gray,stroke-width:1px"
            mermaid.append(f"        H{h} -- {weight:.2f} --> O{o}::{style};")

    mermaid.append("    end")
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w') as f:
        f.write("```mermaid\n")
        f.write("\n".join(mermaid))
        f.write("\n```\n")
        
    logging.info(f"Topology diagram rendered to {output_path}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    try:
        generate_mermaid_topology("brain_state.json", "docs/topology.md")
    except Exception as e:
        logging.error(f"Diagram rendering failed: {e}")
        raise
