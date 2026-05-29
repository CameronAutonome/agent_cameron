import json
from pathlib import Path
from typing import List, Dict, Any, Set, Optional
from datetime import datetime

class KnowledgeGraph:
    """
    A graph-based memory structure that tracks entities and their relationships.
    Enables complex reasoning and long-term goal tracking.
    """
    def __init__(self, storage_path: Path):
        self.storage_path = storage_path
        self.nodes: Dict[str, Dict[str, Any]] = {}
        self.edges: List[Dict[str, Any]] = []
        self._load()

    def _load(self):
        if self.storage_path.exists():
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.nodes = data.get("nodes", {})
                    self.edges = data.get("edges", [])
            except Exception as e:
                print(f"Failed to load knowledge graph: {e}")

    def _save(self):
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump({"nodes": self.nodes, "edges": self.edges}, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Failed to save knowledge graph: {e}")

    def add_node(self, node_id: str, label: str, properties: Optional[Dict[str, Any]] = None):
        """Adds or updates a node in the graph."""
        self.nodes[node_id] = {
            "label": label,
            "properties": properties or {},
            "updated_at": datetime.now().isoformat()
        }
        self._save()

    def add_edge(self, source: str, target: str, relationship: str, properties: Optional[Dict[str, Any]] = None):
        """Adds a directed relationship between two nodes."""
        if source not in self.nodes or target not in self.nodes:
            print(f"Warning: Cannot add edge. One or both nodes ({source}, {target}) do not exist.")
            return

        self.edges.append({
            "source": source,
            "target": target,
            "relationship": relationship,
            "properties": properties or {},
            "created_at": datetime.now().isoformat()
        })
        self._save()

    def get_neighbors(self, node_id: str) -> List[Dict[str, Any]]:
        """Returns all nodes connected to the given node."""
        neighbors = []
        for edge in self.edges:
            if edge["source"] == node_id:
                neighbors.append({
                    "node_id": edge["target"],
                    "relationship": edge["relationship"],
                    "direction": "outbound"
                })
            elif edge["target"] == node_id:
                neighbors.append({
                    "node_id": edge["source"],
                    "relationship": edge["relationship"],
                    "direction": "inbound"
                })
        return neighbors

    def find_nodes_by_label(self, label: str) -> List[str]:
        """Returns all node IDs with the given label."""
        return [node_id for node_id, data in self.nodes.items() if data["label"] == label]

    def get_subgraph(self, node_id: str, depth: int = 1) -> Dict[str, Any]:
        """Recursively retrieves a subgraph centered at the node_id."""
        visited_nodes = {node_id}
        result_edges = []
        
        to_visit = [(node_id, 0)]
        while to_visit:
            current_id, current_depth = to_visit.pop(0)
            if current_depth >= depth:
                continue
            
            for edge in self.edges:
                neighbor_id = None
                if edge["source"] == current_id:
                    neighbor_id = edge["target"]
                elif edge["target"] == current_id:
                    neighbor_id = edge["source"]
                
                if neighbor_id and neighbor_id not in visited_nodes:
                    visited_nodes.add(neighbor_id)
                    result_edges.append(edge)
                    to_visit.append((neighbor_id, current_depth + 1))
        
        return {
            "nodes": {nid: self.nodes[nid] for nid in visited_nodes},
            "edges": result_edges
        }
