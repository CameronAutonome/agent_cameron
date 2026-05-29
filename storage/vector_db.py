import json
import math
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional

class VectorStore:
    """
    A simple, lightweight vector store for embedding-based retrieval.
    Designed for small to medium scale knowledge retrieval in local environments.
    """
    def __init__(self, storage_path: Path):
        self.storage_path = storage_path
        self.data: List[Dict[str, Any]] = []
        self._load()

    def _load(self):
        if self.storage_path.exists():
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
            except Exception as e:
                print(f"Failed to load vector store: {e}")

    def _save(self):
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Failed to save vector store: {e}")

    def add(self, text: str, vector: List[float], metadata: Optional[Dict[str, Any]] = None):
        """Adds a new text entry and its vector to the store."""
        self.data.append({
            "text": text,
            "vector": vector,
            "metadata": metadata or {}
        })
        self._save()

    def upsert(self, text: str, vector: List[float], metadata: Dict[str, Any]):
        """
        Updates an existing entry if it matches a unique identifier in metadata,
        otherwise adds a new one.
        """
        sync_id = metadata.get("sync_id")
        if not sync_id:
            self.add(text, vector, metadata)
            return

        for i, entry in enumerate(self.data):
            if entry.get("metadata", {}).get("sync_id") == sync_id:
                self.data[i] = {
                    "text": text,
                    "vector": vector,
                    "metadata": metadata
                }
                self._save()
                return

        self.add(text, vector, metadata)

    def search(self, query_vector: List[float], top_k: int = 5) -> List[Tuple[Dict[str, Any], float]]:
        """Returns the top_k entries most similar to the query_vector."""
        if not self.data or not query_vector:
            return []

        scored_results = []
        for entry in self.data:
            score = self._cosine_similarity(query_vector, entry["vector"])
            scored_results.append((entry, score))

        # Sort by score descending
        scored_results.sort(key=lambda x: x[1], reverse=True)
        return scored_results[:top_k]

    def _cosine_similarity(self, v1: List[float], v2: List[float]) -> float:
        """Calculates cosine similarity between two vectors."""
        if len(v1) != len(v2):
            return 0.0
        
        dot_product = sum(a * b for a, b in zip(v1, v2))
        magnitude1 = math.sqrt(sum(a * a for a in v1))
        magnitude2 = math.sqrt(sum(b * b for b in v2))
        
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0
            
        return dot_product / (magnitude1 * magnitude2)

    def clear(self):
        """Clears the vector store."""
        self.data = []
        self._save()
