#!/usr/bin/env python3
"""
WENDY Interactive Brain & Architecture Viewer
Strictly additive, zero-cost open-source renderer for massive topologies.
Maps all 1456 repository files to WENDY's Brain Lobes and merges neural weights.
"""

import json
import logging
import os
import subprocess
from datetime import datetime, timezone

# Optional dependency for robust graph building. If missing, fallback to standard dict.
try:
    import networkx as nx
    HAS_NX = True
except ImportError:
    HAS_NX = False
    logging.warning("networkx not found. Falling back to basic JSON generation.")

ZULU_MS_FORMAT = '%Y-%m-%dT%H:%M:%S.%f'
TIMESTAMP_ZULU = datetime.now(timezone.utc).strftime(ZULU_MS_FORMAT)[:-3] + 'Z'

# Mapping based on WENDY SOVEREIGN_ARCHITECTURE_LAW.md / README.md Lobe structure
LOBE_MAPPING = {
    'wendy/': 'Commit / Sovereignty',
    'wendy_core/': 'Organ Layer',
    'wendy-cortex/': 'Substrate (Homoiconic Forth)',
    'scripts/': 'Python Brain + Motor',
    '.wendy/': 'Memory + Counsel',
    '.github/workflows/': 'Circadian Loop',
    'src/': 'Research Orchestration'
}

def get_repo_files():
    """Fetches all tracked files in the repository."""
    try:
        result = subprocess.run(['git', 'ls-files'], capture_output=True, text=True, check=True)
        return result.stdout.splitlines()
    except Exception as e:
        logging.error(f"Failed to read git tree: {e}")
        return []

def build_graph():
    """Constructs the unified WENDY graph (Files + Neural Topology)."""
    elements = []
    node_ids = set()

    # 1. Create Lobe Clusters
    for lobe_name in set(LOBE_MAPPING.values()):
        elements.append({"data": {"id": lobe_name, "label": lobe_name, "type": "lobe"}})

    # 2. Map 1456 Files to Lobes
    for file_path in get_repo_files():
        lobe = "Unmapped / Root"
        for prefix, lobe_name in LOBE_MAPPING.items():
            if file_path.startswith(prefix):
                lobe = lobe_name
                break
        
        # Prevent Mermaid/Cytoscape from rendering actual binary blobs as text nodes
        # We just represent the file existence
        elements.append({
            "data": {
                "id": f"file_{file_path}",
                "label": file_path.split('/')[-1],
                "type": "file",
                "parent": lobe
            }
        })
        node_ids.add(f"file_{file_path}")

    # 3. Ingest Neural Topology (brain_state.json)
    state_path = "brain_state.json"
    if os.path.exists(state_path):
        with open(state_path, 'r') as f:
            state = json.load(f)
        
        arch = state.get("architecture", {})
        W = state.get("W", [])
        V = state.get("V", [])
        
        # Add Neural Subgraph
        elements.append({"data": {"id": "Neural Topology", "label": "Neural Topology", "type": "lobe"}})
        
        # Add Neurons
        for i in range(arch.get("input", 0)):
            elements.append({"data": {"id": f"I{i}", "label": f"I{i}", "type": "neuron", "parent": "Neural Topology"}})
        for h in range(arch.get("hidden", 0)):
            elements.append({"data": {"id": f"H{h}", "label": f"H{h}", "type": "neuron", "parent": "Neural Topology"}})
        for o in range(arch.get("output", 0)):
            elements.append({"data": {"id": f"O{o}", "label": f"O{o}", "type": "neuron", "parent": "Neural Topology"}})

        # Add Synaptic Edges (Weights)
        for i, row in enumerate(W):
            for h, weight in enumerate(row):
                if abs(weight) > 0.1: # Prune weak synapses to save rendering power
                    elements.append({
                        "data": {"source": f"I{i}", "target": f"H{h}", "weight": weight, "type": "synapse"}
                    })
                    
        for h, row in enumerate(V):
            for o, weight in enumerate(row):
                 if abs(weight) > 0.1:
                    elements.append({
                        "data": {"source": f"H{h}", "target": f"O{o}", "weight": weight, "type": "synapse"}
                    })
    else:
        logging.info("No brain_state.json found. Rendering architectural file tree only.")

    return elements

def generate_html(elements, output_path):
    """Injects graph data into a zero-dependency Cytoscape.js HTML template."""
    graph_json = json.dumps({"elements": elements}, indent=2)
    
    html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WENDY Brain & Cortex Viewer [{TIMESTAMP_ZULU}]</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/cytoscape/3.28.1/cytoscape.min.js"></script>
    <style>
        body {{ margin: 0; padding: 0; background: #0d1117; color: #e6edf3; font-family: monospace; }}
        #cy {{ width: 100vw; height: 100vh; display: block; }}
        #info {{ position: absolute; top: 10px; left: 10px; background: rgba(0,0,0,0.7); padding: 10px; border-radius: 5px; z-index: 10; }}
    </style>
</head>
<body>
    <div id="info">WENDY Interactive Cortex | Rendered: {TIMESTAMP_ZULU} | Scroll to zoom, drag to pan.</div>
    <div id="cy"></div>
    <script>
        var cy = cytoscape({{
            container: document.getElementById('cy'),
            elements: {graph_json},
            style: [
                {{ selector: 'node[type="lobe"]', style: {{ 'background-color': '#1f6feb', 'label': 'data(label)', 'color': '#fff', 'text-valign': 'center', 'font-size': '16px', 'shape': 'round-rectangle', 'padding': '20px' }} }},
                {{ selector: 'node[type="file"]', style: {{ 'background-color': '#238636', 'label': 'data(label)', 'color': '#e6edf3', 'font-size': '10px', 'shape': 'ellipse', 'width': '15px', 'height': '15px' }} }},
                {{ selector: 'node[type="neuron"]', style: {{ 'background-color': '#f85149', 'label': 'data(label)', 'color': '#fff', 'font-size': '12px', 'width': '25px', 'height': '25px' }} }},
                {{ selector: 'edge[type="synapse"]', style: {{ 'width': 'mapData(weight, -1, 1, 1, 5)', 'line-color': 'mapData(weight, -1, 1, #f85149, #238636)', 'target-arrow-color': 'mapData(weight, -1, 1, #f85149, #238636)', 'target-arrow-shape': 'triangle', 'curve-style': 'bezier' }} }}
            ],
            layout: {{ 
                name: 'cose', 
                animate: true, 
                padding: 50,
                nodeRepulsion: 8000,
                idealEdgeLength: 100
            }}
        }});
    </script>
</body>
</html>"""

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w') as f:
        f.write(html_template)
    logging.info(f"Interactive WENDY brain rendered to {output_path}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format='%(asctime)s.%(msecs)03dZ %(levelname)s %(message)s', datefmt='%Y-%m-%dT%H:%M:%S')
    try:
        elements = build_graph()
        generate_html(elements, "docs/wendy_brain_interactive.html")
    except Exception as e:
        logging.error(f"Interactive rendering failed: {e}")
        raise
