import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Tuple
from collections import defaultdict

class LearningSystem:
    """Analyzes performance data to improve routing decisions."""
    
    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        self.performance_file = repo_root / "server" / "performance_metrics.json"
        self.learning_file = repo_root / "server" / "learning_patterns.json"
        self.patterns = self._load_patterns()
        
    def _load_patterns(self) -> Dict[str, Any]:
        """Load existing learning patterns or create new structure."""
        if self.learning_file.exists():
            try:
                with open(self.learning_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        
        return {
            "intent_patterns": {},
            "workflow_success_patterns": {},
            "routing_rules": {},
            "task_type_mapping": {},
            "last_updated": datetime.now().isoformat()
        }
        
    def analyze_successful_routing(self, successful_examples: List[Dict]) -> Dict[str, Any]:
        """Analyze successful routing examples to identify patterns."""
        patterns = defaultdict(list)
        
        for example in successful_examples:
            intent = example["intent"].lower()
            workflow = example["workflow"]
            task_type = example["task_type"]
            
            # Extract keywords from intent
            keywords = self._extract_keywords(intent)
            
            # Build patterns by workflow
            for keyword in keywords:
                patterns[workflow].append(keyword)
            
            # Build task type mappings
            if task_type not in self.patterns["task_type_mapping"]:
                self.patterns["task_type_mapping"][task_type] = {}
            
            if workflow not in self.patterns["task_type_mapping"][task_type]:
                self.patterns["task_type_mapping"][task_type][workflow] = 0
            
            self.patterns["task_type_mapping"][task_type][workflow] += 1
            
        # Calculate keyword frequencies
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
        """Analyze failed routing examples to identify problems."""
        problems = defaultdict(list)
        
        for example in failed_examples:
            intent = example["intent"].lower()
            workflow = example["workflow"]
            task_type = example["task_type"]
            
            # Identify problematic patterns
            keywords = self._extract_keywords(intent)
            
            if task_type not in problems:
                problems[task_type] = defaultdict(int)
            
            problems[task_type][workflow] += 1
            
        return dict(problems)
        
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract meaningful keywords from text."""
        # Common action keywords
        action_keywords = [
            "send", "write", "create", "analyze", "review", "update", "delete",
            "generate", "compile", "search", "find", "get", "fetch", "notify",
            "slack", "message", "story", "report", "data", "file", "system"
        ]
        
        # Extract words that match action keywords
        words = re.findall(r'\b\w+\b', text.lower())
        keywords = [word for word in words if word in action_keywords]
        
        # Add unique words (potential domain-specific terms)
        unique_words = [word for word in words if len(word) > 3 and word not in action_keywords]
        keywords.extend(unique_words[:5])  # Limit to top 5 unique words
        
        return keywords
        
    def generate_routing_rules(self, successful_patterns: Dict, failed_patterns: Dict) -> Dict[str, Any]:
        """Generate improved routing rules based on analysis."""
        rules = {}
        
        # Generate rules from successful patterns
        for workflow, keywords_freq in successful_patterns["workflow_keywords"].items():
            # Find top keywords for this workflow
            top_keywords = sorted(keywords_freq.items(), key=lambda x: x[1], reverse=True)[:5]
            
            # Calculate confidence based on highest frequency
            max_freq = max(keywords_freq.values()) if keywords_freq else 0
            
            rules[workflow] = {
                "keywords": [kw[0] for kw in top_keywords],
                "confidence": top_keywords[0][1] / max_freq if top_keywords and max_freq > 0 else 0,
                "task_types": []
            }
        
        # Add task type mappings
        for task_type, workflow_counts in successful_patterns["task_type_mappings"].items():
            if workflow_counts and len(workflow_counts) > 0:
                best_workflow_result = max(workflow_counts.items(), key=lambda x: x[1])
                if best_workflow_result and len(best_workflow_result) > 0:
                    best_workflow = best_workflow_result[0]
                    if best_workflow in rules:
                        rules[best_workflow]["task_types"].append(task_type)
        
        # Adjust rules based on failures
        for task_type, workflow_failures in failed_patterns.items():
            if workflow_failures and len(workflow_failures) > 0:
                worst_workflow_result = max(workflow_failures.items(), key=lambda x: x[1])
                if worst_workflow_result and len(worst_workflow_result) > 0:
                    worst_workflow = worst_workflow_result[0]
                    # Reduce confidence for problematic workflows
                    if worst_workflow in rules:
                        rules[worst_workflow]["confidence"] *= 0.8
        
        return rules
        
    def improve_intent_recognition(self, intent: str) -> Tuple[str, float]:
        """Improved intent recognition using learned patterns."""
        keywords = self._extract_keywords(intent.lower())
        
        best_workflow = None
        best_score = 0.0
        
        # Score each workflow based on keyword matches
        for workflow, rules in self.patterns["routing_rules"].items():
            score = 0.0
            
            # Keyword matching
            for keyword in keywords:
                if keyword in rules["keywords"]:
                    score += rules["confidence"]
            
            # Task type matching
            for task_type, workflow_mappings in self.patterns["task_type_mapping"].items():
                if task_type in intent.lower() and workflow in workflow_mappings:
                    score += 0.5
            
            if score > best_score:
                best_score = score
                best_workflow = workflow
        
        # Fallback to default routing if no patterns found
        if best_workflow is None:
            best_workflow = self._default_routing(intent)
            best_score = 0.5  # Low confidence for fallback
        
        confidence = min(best_score, 1.0)
        return best_workflow, confidence
        
    def _default_routing(self, intent: str) -> str:
        """Default routing when no patterns are available."""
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
        """Update learning patterns with new data."""
        # Analyze new data
        successful_patterns = self.analyze_successful_routing(successful_examples)
        failed_patterns = self.analyze_failed_routing(failed_examples)
        
        # Generate new rules
        new_rules = self.generate_routing_rules(successful_patterns, failed_patterns)
        
        # Update patterns
        self.patterns["routing_rules"].update(new_rules)
        self.patterns["last_updated"] = datetime.now().isoformat()
        
        # Save updated patterns
        self._save_patterns()
        
    def get_routing_recommendations(self, intent: str) -> Dict[str, Any]:
        """Get routing recommendations with confidence scores."""
        workflow, confidence = self.improve_intent_recognition(intent)
        
        # Get alternative workflows
        alternatives = []
        for alt_workflow in self.patterns["routing_rules"].keys():
            if alt_workflow != workflow:
                alt_confidence = self._calculate_alternative_confidence(intent, alt_workflow)
                if alt_confidence > 0.3:  # Only include reasonable alternatives
                    alternatives.append({
                        "workflow": alt_workflow,
                        "confidence": alt_confidence
                    })
        
        # Sort alternatives by confidence
        alternatives.sort(key=lambda x: x["confidence"], reverse=True)
        
        return {
            "recommended_workflow": workflow,
            "confidence": confidence,
            "alternatives": alternatives[:3],  # Top 3 alternatives
            "reasoning": self._generate_reasoning(intent, workflow, confidence)
        }
        
    def _calculate_alternative_confidence(self, intent: str, workflow: str) -> float:
        """Calculate confidence for alternative workflow."""
        keywords = self._extract_keywords(intent.lower())
        
        if workflow not in self.patterns["routing_rules"]:
            return 0.0
        
        rules = self.patterns["routing_rules"][workflow]
        score = 0.0
        
        for keyword in keywords:
            if keyword in rules["keywords"]:
                score += rules["confidence"] * 0.5  # Reduce confidence for alternatives
        
        return min(score, 1.0)
        
    def _generate_reasoning(self, intent: str, workflow: str, confidence: float) -> str:
        """Generate reasoning for routing recommendation."""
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
        """Save learning patterns to file."""
        self.learning_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.learning_file, 'w') as f:
            json.dump(self.patterns, f, indent=2)
            
    def get_learning_summary(self) -> Dict[str, Any]:
        """Get summary of learning system status."""
        return {
            "total_routing_rules": len(self.patterns["routing_rules"]),
            "task_types_mapped": len(self.patterns["task_type_mapping"]),
            "last_updated": self.patterns["last_updated"],
            "workflow_coverage": list(self.patterns["routing_rules"].keys())
        }
