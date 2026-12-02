# SPDX-FileCopyrightText: 2026 Louis-Philippe Audette <louis@psivi.com>
# SPDX-License-Identifier: EUPL-1.2
#
# FAIR Open Science Software - NASA OS101 Aligned
# Repository: https://github.com/psivicom/psivicom.github.io

import json
from pathlib import Path

class CitationGraph:
    """
    AXIOM 2: ProletariatNodes. Lock-free cognitive graph.
    Maps the scientific record as stigmergic wax gradients.
    """
    def __init__(self, graph_path: str = ".wendy/hive_memory/citation_graph.json"):
        self.path = Path(graph_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.graph = self._load()
        
    def _load(self) -> dict:
        if self.path.exists():
            with open(self.path, 'r') as f:
                return json.load(f)
        return {"nodes": {}, "edges": []}
        
    def save(self):
        with open(self.path, 'w') as f:
            json.dump(self.graph, f, indent=2)
            
    def add_paper(self, doi: str, title: str, concepts: list, pheromone: float = 1.0):
        if doi not in self.graph["nodes"]:
            self.graph["nodes"][doi] = {
                "title": title,
                "concepts": concepts,
                "pheromone": pheromone,
                "read": False
            }
        else:
            self.graph["nodes"][doi]["pheromone"] += pheromone
            
    def add_citation(self, source_doi: str, target_doi: str):
        edge = {"source": source_doi, "target": target_doi}
        if edge not in self.graph["edges"]:
            self.graph["edges"].append(edge)
            
    def deposit_pheromone(self, target_doi: str, amount: float):
        if target_doi in self.graph["nodes"]:
            self.graph["nodes"][target_doi]["pheromone"] += amount
            
    def get_unread_targets(self) -> list:
        return [
            {"doi": doi, **data} 
            for doi, data in self.graph["nodes"].items() 
            if not data["read"]
        ]
