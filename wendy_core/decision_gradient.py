# SPDX-FileCopyrightText: 2026 Louis-Philippe Audette <louis@psivi.com>
# SPDX-License-Identifier: EUPL-1.2
#
# FAIR Open Science Software - NASA OS101 Aligned
# Repository: https://github.com/psivicom/psivicom.github.io

class DecisionGradient:
    """
    AXIOM 9: Crystallization. Autonomy Engine.
    Calculates the steepest scent gradient for the next cognitive forage.
    """
    def __init__(self, citation_graph):
        self.graph = citation_graph
        
    def evaluate(self) -> dict | None:
        """
        Returns the unread node with the highest accumulated pheromone gradient.
        """
        targets = self.graph.get_unread_targets()
        if not targets:
            return None
            
        # Sort by pheromone descending
        targets.sort(key=lambda x: x["pheromone"], reverse=True)
        return targets[0]
        
    def mark_read(self, doi: str):
        if doi in self.graph.graph["nodes"]:
            self.graph.graph["nodes"][doi]["read"] = True
            self.graph.save()
