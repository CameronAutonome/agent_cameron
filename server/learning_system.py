import json
import re
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Tuple, Optional
from collections import defaultdict
from dataclasses import dataclass, field

@dataclass
class KnowledgeAnchor:
    """Represents a distilled piece of strategic knowledge (L9 Learning)."""
    key: str
    tier: str  # 'P' (Permanent), 'O' (Operational), 'T' (Temporal)
    description: str
    source: str
    confidence: int
    verified_date: datetime
    expiry_date: Optional[datetime] = None
    commands: List[str] = field(default_factory=list)
    code_snippet: Optional[str] = None
    caution: Optional[str] = None
    access_count: int = 0

    def to_text(self) -> str:
        """Serializes the anchor to the LEARN-*.txt format."""
        lines = [
            f"KEY: {self.key}",
            f"TIER: {self.tier}",
            f"DESCRIPTION: {self.description}",
            f"SOURCE: {self.source}",
            f"CONFIDENCE: {self.confidence}",
            f"VERIFIED_DATE: {self.verified_date.strftime('%Y-%m-%d')}"
        ]
        if self.expiry_date:
            lines.append(f"EXPIRY_DATE: {self.expiry_date.strftime('%Y-%m-%d')}")

        if self.commands:
            lines.append("COMMANDS:")
            for cmd in self.commands:
                lines.append(f"  - {cmd}")

        if self.code_snippet:
            lines.append(f"CODE_SNIPPET:\n{self.code_snippet}")

        if self.caution:
            lines.append(f"CAUTION: {self.caution}")

        return "\n".join(lines)

    @classmethod
    def from_text(cls, text: str) -> 'KnowledgeAnchor':
        """Parses a LEARN-*.txt file back into a KnowledgeAnchor object."""
        data = {}
        lines = text.splitlines()

        # Basic field extraction
        for line in lines:
            if line.startswith("KEY: "): data["key"] = line[5:].strip()
            elif line.startswith("TIER: "): data["tier"] = line[6:].strip()
            elif line.startswith("DESCRIPTION: "): data["description"] = line[14:].strip()
            elif line.startswith("SOURCE: "): data["source"] = line[8:].strip()
            elif line.startswith("CONFIDENCE: "): data["confidence"] = int(line[12:].strip())
            elif line.startswith("VERIFIED_DATE: "):
                data["verified_date"] = datetime.strptime(line[15:].strip(), "%Y-%m-%d")
            elif line.startswith("EXPIRY_DATE: "):
                data["expiry_date"] = datetime.strptime(line[14:].strip(), "%Y-%m-%d")
            elif line.startswith("CAUTION: "): data["caution"] = line[9:].strip()

        # Commands extraction
        commands = []
        in_commands = False
        code_snippet = []
        in_code = False

        for line in lines:
            if line.startswith("COMMANDS:"):
                in_commands = True
                continue
            if line.startswith("CODE_SNIPPET:"):
                in_commands = False
                in_code = True
                continue
            if in_commands and line.strip().startswith("- "):
                commands.append(line.strip()[2:])
            elif in_code:
                if line.startswith("CAUTION:"):
                    in_code = False
                else:
                    code_snippet.append(line)
            elif line.startswith("CAUTION:"):
                in_code = False

        return cls(
            key=data.get("key", "Unknown"),
            tier=data.get("tier", "T"),
            description=data.get("description", ""),
            source=data.get("source", ""),
            confidence=data.get("confidence", 0),
            verified_date=data.get("verified_date", datetime.now()),
            expiry_date=data.get("expiry_date"),
            commands=commands,
            code_snippet="\n".join(code_snippet) if code_snippet else None,
            caution=data.get("caution"),
            access_count=0 # This would be tracked in a separate metadata file or index
        )

class LearningSystem:
    """
    Dual-purpose learning system:
    1. Tactical Learning: Optimizes workflow routing based on performance.
    2. Strategic Learning: Captures and manages Knowledge Anchors (L9).
    """

    def __init__(self, repo_root: Path):
        self.repo_root = repo_root

        # Tactical Storage
        self.performance_file = repo_root / "server" / "performance_metrics.json"
        self.learning_file = repo_root / "server" / "learning_patterns.json"
        self.patterns = self._load_patterns()

        # Strategic Storage
        self.anchors_dir = repo_root / "memory" / "anchors"
        self.anchors_dir.mkdir(parents=True, exist_ok=True)
        self.index_file = repo_root / "memory" / "index.json"
        self.index = self._load_index()

        # Semantic Layer
        from server.semantic_classifier import SemanticIntentClassifier
        self.classifier = SemanticIntentClassifier()


    def _load_patterns(self) -> Dict[str, Any]:
        if self.learning_file.exists():
            try:
                with open(self.learning_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                logging.error(f"Failed to load learning patterns: {e}")
                pass
        return {
            "intent_patterns": {},
            "workflow_success_patterns": {},
            "routing_rules": {},
            "task_type_mapping": {},
            "last_updated": datetime.now().isoformat()
        }

    def _load_index(self) -> Dict[str, Any]:
        if self.index_file.exists():
            try:
                with open(self.index_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return {}

    def _save_index(self):
        with open(self.index_file, 'w') as f:
            json.dump(self.index, f, indent=2)

    # --- Strategic Learning (Knowledge Capture) ---

    def save_knowledge_anchor(self, anchor: KnowledgeAnchor) -> Tuple[bool, str]:
        """Saves a new Knowledge Anchor to the system."""
        # Valid Only Filter: If > 100 anchors, Confidence must be >= 8
        current_count = len(list(self.anchors_dir.glob("*.txt")))
        if current_count > 100 and anchor.confidence < 8:
            return False, "Knowledge Base is full. Only high-confidence (8+) anchors are permitted."

        file_path = self.anchors_dir / f"LEARN-{anchor.key}.txt"

        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(anchor.to_text())

            # Update Index
            self.index[anchor.key] = {
                "tier": anchor.tier,
                "confidence": anchor.confidence,
                "verified_date": anchor.verified_date.strftime("%Y-%m-%d"),
                "expiry_date": anchor.expiry_date.strftime("%Y-%m-%d") if anchor.expiry_date else None,
                "access_count": 0
            }
            self._save_index()
            return True, f"Anchor {anchor.key} saved successfully."
        except Exception as e:
            return False, f"Failed to save anchor: {str(e)}"

    def load_knowledge_anchor(self, key: str) -> Tuple[Optional[KnowledgeAnchor], bool]:
        """Loads an anchor and checks for staleness."""
        file_path = self.anchors_dir / f"LEARN-{key}.txt"
        print(f"DEBUG: Loading anchor from: {file_path}")
        if not file_path.exists():
            print(f"DEBUG: File not found: {file_path}")
            return None, False

        try:
            text = file_path.read_text(encoding='utf-8')
            anchor = KnowledgeAnchor.from_text(text)

            # Update access count in index
            if key in self.index:
                self.index[key]["access_count"] = self.index[key].get("access_count", 0) + 1
                self._save_index()

            # Staleness Check
            is_stale = False
            today = datetime.now()

            if anchor.tier == 'T' and anchor.expiry_date and today > anchor.expiry_date:
                is_stale = True
            elif anchor.tier == 'O':
                # Check if > 6 months since verified_date
                if today - anchor.verified_date > timedelta(days=180):
                    is_stale = True

            print(f"DEBUG: Loaded {key} - Anchor: {anchor is not None}, Stale: {is_stale}")
            return anchor, is_stale
        except Exception as e:
            print(f"Error loading anchor {key}: {e}")
            return None, False

    def search_knowledge_anchors(self, query: str, min_confidence: int = 7) -> List[KnowledgeAnchor]:
        """
        Searches for knowledge anchors that match the query.
        Returns a list of high-confidence anchors sorted by confidence.
        """
        matches = []
        query_lower = query.lower()
        words = [w.strip(".,!?;:") for w in query_lower.split() if len(w) > 3]

        print(f"S-DEBUG: Query: {query_lower} | Significant Words: {words}")
        print(f"S-DEBUG: Index Keys: {list(self.index.keys())}")

        for key in self.index:
            print(f"S-DEBUG: Evaluating key: {key}")
            anchor, is_stale = self.load_knowledge_anchor(key)
            if not anchor:
                print(f"S-DEBUG: Anchor {key} is None")
                continue
            if is_stale:
                print(f"S-DEBUG: Anchor {key} is stale")
                continue

            print(f"S-DEBUG: Anchor {key} confidence: {anchor.confidence}")
            if anchor.confidence < min_confidence:
                print(f"S-DEBUG: Anchor {key} confidence too low")
                continue

            desc_lower = anchor.description.lower()
            key_lower = anchor.key.lower()

            if query_lower in desc_lower or query_lower in key_lower:
                print(f"S-DEBUG: Full match found for {key}")
                matches.append(anchor)
                continue

            if key_lower in query_lower:
                print(f"S-DEBUG: Key match found for {key}")
                matches.append(anchor)
                continue

            match_count = 0
            for word in words:
                if word in desc_lower or word in key_lower:
                    print(f"S-DEBUG: Word '{word}' matched in {key}")
                    match_count += 1

            print(f"S-DEBUG: Total match count for {key}: {match_count}")
            if match_count >= 2:
                matches.append(anchor)

        print(f"S-DEBUG: Final matches: {[m.key for m in matches]}")
        return sorted(matches, key=lambda x: x.confidence, reverse=True)

    def prune_knowledge_base(self) -> List[str]:
        """Deletes anchors that are unused or low-confidence."""
        pruned = []
        today = datetime.now()

        for key, meta in list(self.index.items()):
            # Pruning Rule 1: Access count 0 and > 30 days old
            # We assume verified_date is a proxy for creation date if not stored separately
            # This is a simplification for now.

            # In a real system we'd track 'last_accessed_date' in the index.
            # For now, we use a simple confidence check.
            if meta.get("confidence", 10) < 6:
                file_path = self.anchors_dir / f"LEARN-{key}.txt"
                if file_path.exists():
                    file_path.unlink()
                del self.index[key]
                pruned.append(key)

        self._save_index()
        return pruned

    def promote_to_core(self, key: str, memory_manager: Any) -> bool:
        """Promotes an Operational anchor to Permanent Core Memory."""
        anchor, _ = self.load_knowledge_anchor(key)
        if not anchor or anchor.tier != 'O':
            return False

        # Update tier to P
        anchor.tier = 'P'
        # Update expiry date to None
        anchor.expiry_date = None

        # Save back to disk
        self.save_knowledge_anchor(anchor)

        # Distill to Core Memory via MemoryManager
        # MemoryManager.update_topic_index(topic, content)
        topic = f"Knowledge: {anchor.key}"
        content = f"PROMOTED ANCHOR: {anchor.description}\nSource: {anchor.source}\nFix: {anchor.code_snippet}"
        memory_manager.update_topic_index(topic, content)

        return True

    # --- Tactical Learning (Preserved Routing Logic) ---

    def analyze_successful_routing(self, successful_examples: List[Dict]) -> Dict[str, Any]:
        patterns = defaultdict(list)
        for example in successful_examples:
            intent = example["intent"].lower()
            workflow = example["workflow"]
            task_type = example["task_type"]
            keywords = self._extract_keywords(intent)
            for keyword in keywords:
                patterns[workflow].append(keyword)
            if task_type not in self.patterns["task_type_mapping"]:
                self.patterns["task_type_mapping"][task_type] = {}
            if workflow not in self.patterns["task_type_mapping"][task_type]:
                self.patterns["task_type_mapping"][task_type][workflow] = 0
            self.patterns["task_type_mapping"][task_type][workflow] += 1

        workflow_keywords = {}
        for workflow, keywords_list in patterns.items():
            keyword_freq = defaultdict(int)
            for keyword in keywords_list:
                keyword_freq[keyword] += 1
            workflow_keywords[workflow] = dict(keyword_freq)

        return {
            "workflow_keywords": workflow_keywords,
            "task_type_mappings": dict(self.patterns["task_type_mapping"])
        }

    def analyze_failed_routing(self, failed_examples: List[Dict]) -> Dict[str, Any]:
        problems = defaultdict(list)
        for example in failed_examples:
            intent = example["intent"].lower()
            workflow = example["workflow"]
            task_type = example["task_type"]
            keywords = self._extract_keywords(intent)
            if task_type not in problems:
                problems[task_type] = defaultdict(int)
            problems[task_type][workflow] += 1
        return dict(problems)

    def generate_routing_rules(self, successful_patterns: Dict, failed_patterns: Dict) -> Dict[str, Any]:
        rules = {}
        for workflow, keywords_freq in successful_patterns["workflow_keywords"].items():
            top_keywords = sorted(keywords_freq.items(), key=lambda x: x[1], reverse=True)[:5]
            max_freq = max(keywords_freq.values()) if keywords_freq else 0
            rules[workflow] = {
                "keywords": [kw[0] for kw in top_keywords],
                "confidence": top_keywords[0][1] / max_freq if top_keywords and max_freq > 0 else 0,
                "task_types": []
            }
        for task_type, workflow_counts in successful_patterns["task_type_mappings"].items():
            if workflow_counts and len(workflow_counts) > 0:
                best_workflow_result = max(workflow_counts.items(), key=lambda x: x[1])
                if best_workflow_result and len(best_workflow_result) > 0:
                    best_workflow = best_workflow_result[0]
                    if best_workflow in rules:
                        rules[best_workflow]["task_types"].append(task_type)
        for task_type, workflow_failures in failed_patterns.items():
            if workflow_failures and len(workflow_failures) > 0:
                worst_workflow_result = max(workflow_failures.items(), key=lambda x: x[1])
                if worst_workflow_result and len(worst_workflow_result) > 0:
                    worst_workflow = worst_workflow_result[0]
                    if worst_workflow in rules:
                        rules[worst_workflow]["confidence"] *= 0.8
        return rules

    def improve_intent_recognition(self, intent: str) -> Tuple[str, float]:
        keywords = self._extract_keywords(intent.lower())
        best_workflow = None
        best_score = 0.0
        for workflow, rules in self.patterns["routing_rules"].items():
            score = 0.0
            for keyword in keywords:
                if keyword in rules["keywords"]:
                    score += rules["confidence"]
            for task_type, workflow_mappings in self.patterns["task_type_mapping"].items():
                if task_type in intent.lower() and workflow in workflow_mappings:
                    score += 0.5
            if score > best_score:
                best_score = score
                best_workflow = workflow

        # Semantic Fallback for Low Confidence
        if best_score < 0.7:
            task_type, conf, reason = self.classifier.simulate_classification(intent)

            # Find best workflow for this task type from historical mapping
            type_mappings = self.patterns["task_type_mapping"].get(task_type, {})
            if type_mappings:
                semantic_workflow = max(type_mappings, key=type_mappings.get)
                if conf > best_score:
                    best_workflow = semantic_workflow
                    best_score = conf

            # Final fallback if still no workflow found or score is very low
            if best_workflow is None:
                best_workflow = self._default_routing(intent)
                best_score = 0.5

        confidence = min(best_score, 1.0)
        return best_workflow, confidence

    def _default_routing(self, intent: str) -> str:
        intent_lower = intent.lower()
        if any(word in intent_lower for word in ["slack", "message", "notify", "send"]):
            return "notifier"
        elif any(word in intent_lower for word in ["story", "write", "create", "generate"]):
            return "nostra_oracle"
        elif any(word in intent_lower for word in ["analyze", "review", "check", "file"]):
            return "flexible_mission_control"
        else:
            return "orchestrator"

    def update_patterns(self, successful_examples: List[Dict], failed_examples: List[Dict]):
        successful_patterns = self.analyze_successful_routing(successful_examples)
        failed_patterns = self.analyze_failed_routing(failed_examples)
        new_rules = self.generate_routing_rules(successful_patterns, failed_patterns)
        self.patterns["routing_rules"].update(new_rules)
        self.patterns["last_updated"] = datetime.now().isoformat()
        self._save_patterns()

    def get_routing_recommendations(self, intent: str) -> Dict[str, Any]:
        workflow, confidence = self.improve_intent_recognition(intent)
        alternatives = []
        for alt_workflow in self.patterns["routing_rules"].keys():
            if alt_workflow != workflow:
                alt_confidence = self._calculate_alternative_confidence(intent, alt_workflow)
                if alt_confidence > 0.3:
                    alternatives.append({"workflow": alt_workflow, "confidence": alt_confidence})
        alternatives.sort(key=lambda x: x["confidence"], reverse=True)
        return {
            "recommended_workflow": workflow,
            "confidence": confidence,
            "alternatives": alternatives[:3],
            "reasoning": self._generate_reasoning(intent, workflow, confidence)
        }

    def _calculate_alternative_confidence(self, intent: str, workflow: str) -> float:
        keywords = self._extract_keywords(intent.lower())
        if workflow not in self.patterns["routing_rules"]:
            return 0.0
        rules = self.patterns["routing_rules"][workflow]
        score = 0.0
        for keyword in keywords:
            if keyword in rules["keywords"]:
                score += rules["confidence"] * 0.5
        return min(score, 1.0)

    def _generate_reasoning(self, intent: str, workflow: str, confidence: float) -> str:
        keywords = self._extract_keywords(intent.lower())
        if workflow not in self.patterns["routing_rules"]:
            return f"Default routing based on keyword analysis: {', '.join(keywords[:3])}"
        rules = self.patterns["routing_rules"][workflow]
        matched_keywords = [kw for kw in keywords if kw in rules["keywords"]]
        reasoning = f"Selected {workflow} based on "
        if matched_keywords:
            reasoning += f"keyword matches: {', '.join(matched_keywords)}"
        else:
            reasoning += f"pattern analysis and task type recognition"
        reasoning += f" (confidence: {confidence:.2f})"
        return reasoning

    def _save_patterns(self):
        self.learning_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.learning_file, 'w') as f:
            json.dump(self.patterns, f, indent=2)

    def get_learning_summary(self) -> Dict[str, Any]:
        return {
            "total_routing_rules": len(self.patterns["routing_rules"]),
            "task_types_mapped": len(self.patterns["task_type_mapping"]),
            "last_updated": self.patterns["last_updated"],
            "workflow_coverage": list(self.patterns["routing_rules"].keys()),
            "total_knowledge_anchors": len(self.index)
        }

    def _extract_keywords(self, text: str) -> List[str]:
        action_keywords = [
            "send", "write", "create", "analyze", "review", "update", "delete",
            "generate", "compile", "search", "find", "get", "fetch", "notify",
            "slack", "message", "story", "report", "data", "file", "system"
        ]
        words = re.findall(r'\b\w+\b', text.lower())
        keywords = [word for word in words if word in action_keywords]
        unique_words = [word for word in words if len(word) > 3 and word not in action_keywords]
        keywords.extend(unique_words[:5])
        return keywords
