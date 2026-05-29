import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any

class PerformanceTracker:
    """Tracks system performance metrics for self-improvement."""
    
    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        self.metrics_file = repo_root / "server" / "performance_metrics.json"
        self.metrics = self._load_metrics()
        
    def _load_metrics(self) -> Dict[str, Any]:
        """Load existing metrics or create new structure."""
        if self.metrics_file.exists():
            try:
                with open(self.metrics_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                logging.error(f"Failed to load performance metrics: {e}")
                pass

        return {
            "routing_accuracy": {
                "total_tasks": 0,
                "successful_routes": 0,
                "failed_routes": 0,
                "accuracy_by_task_type": {}
            },
            "task_performance": {
                "completion_times": [],
                "success_rates": {},
                "user_satisfaction": []
            },
            "agent_performance": {
                "agent_usage": {},
                "agent_success_rates": {},
                "agent_efficiency": {}
            },
            "learning_data": {
                "routing_patterns": [],
                "successful_examples": [],
                "failed_examples": []
            },
            "last_updated": datetime.now().isoformat()
        }
        
    def track_routing_decision(self, task_type: str, selected_workflow: str, 
                             user_intent: str, success: bool = None):
        """Track routing decisions and outcomes."""
        routing_metrics = self.metrics["routing_accuracy"]
        
        routing_metrics["total_tasks"] += 1
        
        if success is True:
            routing_metrics["successful_routes"] += 1
            self.metrics["learning_data"]["successful_examples"].append({
                "task_type": task_type,
                "workflow": selected_workflow,
                "intent": user_intent,
                "timestamp": datetime.now().isoformat()
            })
        elif success is False:
            routing_metrics["failed_routes"] += 1
            self.metrics["learning_data"]["failed_examples"].append({
                "task_type": task_type,
                "workflow": selected_workflow,
                "intent": user_intent,
                "timestamp": datetime.now().isoformat()
            })
            
        # Track accuracy by task type
        if task_type not in routing_metrics["accuracy_by_task_type"]:
            routing_metrics["accuracy_by_task_type"][task_type] = {
                "attempts": 0,
                "successes": 0
            }
        
        routing_metrics["accuracy_by_task_type"][task_type]["attempts"] += 1
        if success is True:
            routing_metrics["accuracy_by_task_type"][task_type]["successes"] += 1
            
        self._save_metrics()
        
    def track_task_performance(self, task_id: str, workflow: str, 
                             start_time: float, end_time: float, 
                             success: bool, user_rating: int = None):
        """Track task completion performance."""
        completion_time = end_time - start_time
        
        self.metrics["task_performance"]["completion_times"].append({
            "task_id": task_id,
            "workflow": workflow,
            "completion_time": completion_time,
            "success": success,
            "timestamp": datetime.now().isoformat()
        })
        
        # Track success rates by workflow
        if workflow not in self.metrics["task_performance"]["success_rates"]:
            self.metrics["task_performance"]["success_rates"][workflow] = {
                "attempts": 0,
                "successes": 0
            }
        
        self.metrics["task_performance"]["success_rates"][workflow]["attempts"] += 1
        if success:
            self.metrics["task_performance"]["success_rates"][workflow]["successes"] += 1
            
        # Track user satisfaction
        if user_rating is not None:
            self.metrics["task_performance"]["user_satisfaction"].append({
                "task_id": task_id,
                "workflow": workflow,
                "rating": user_rating,
                "timestamp": datetime.now().isoformat()
            })
            
        self._save_metrics()
        
    def track_agent_performance(self, agent_name: str, task_count: int, 
                             success_count: int, avg_response_time: float):
        """Track individual agent performance."""
        agent_metrics = self.metrics["agent_performance"]
        
        # Track usage
        if agent_name not in agent_metrics["agent_usage"]:
            agent_metrics["agent_usage"][agent_name] = 0
        agent_metrics["agent_usage"][agent_name] += task_count
        
        # Track success rates
        if agent_name not in agent_metrics["agent_success_rates"]:
            agent_metrics["agent_success_rates"][agent_name] = {
                "attempts": 0,
                "successes": 0
            }
        
        agent_metrics["agent_success_rates"][agent_name]["attempts"] += task_count
        agent_metrics["agent_success_rates"][agent_name]["successes"] += success_count
        
        # Track efficiency
        agent_metrics["agent_efficiency"][agent_name] = avg_response_time
        
        self._save_metrics()
        
    def get_routing_accuracy(self, task_type: str = None) -> float:
        """Get routing accuracy percentage."""
        routing_metrics = self.metrics["routing_accuracy"]
        
        if task_type and task_type in routing_metrics["accuracy_by_task_type"]:
            type_metrics = routing_metrics["accuracy_by_task_type"][task_type]
            if type_metrics["attempts"] > 0:
                return (type_metrics["successes"] / type_metrics["attempts"]) * 100
        
        if routing_metrics["total_tasks"] > 0:
            return (routing_metrics["successful_routes"] / routing_metrics["total_tasks"]) * 100
        
        return 0.0
        
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get comprehensive performance summary."""
        routing_metrics = self.metrics["routing_accuracy"]
        task_metrics = self.metrics["task_performance"]
        agent_metrics = self.metrics["agent_performance"]
        
        summary = {
            "overall_routing_accuracy": self.get_routing_accuracy(),
            "total_tasks_processed": routing_metrics["total_tasks"],
            "successful_routes": routing_metrics["successful_routes"],
            "failed_routes": routing_metrics["failed_routes"],
            "avg_completion_time": 0.0,
            "top_performing_workflow": None,
            "most_used_agent": None,
            "improvement_opportunities": []
        }
        
        # Calculate average completion time
        completion_times = [t["completion_time"] for t in task_metrics["completion_times"]]
        if completion_times:
            summary["avg_completion_time"] = sum(completion_times) / len(completion_times)
        
        # Find top performing workflow
        success_rates = task_metrics.get("success_rates", {})
        if success_rates and len(success_rates) > 0:
            best_workflow_result = max(
                success_rates.items(),
                key=lambda x: (x[1]["successes"] / x[1]["attempts"]) if x[1]["attempts"] > 0 else 0
            )
            best_workflow = best_workflow_result[0] if best_workflow_result else None
            summary["top_performing_workflow"] = best_workflow
        
        # Find most used agent
        agent_usage = agent_metrics.get("agent_usage", {})
        if agent_usage and len(agent_usage) > 0:
            most_used_agent = max(agent_usage.items(), key=lambda x: x[1])
            summary["most_used_agent"] = most_used_agent[0] if most_used_agent else None
        
        # Identify improvement opportunities
        for task_type, metrics in routing_metrics["accuracy_by_task_type"].items():
            if metrics["attempts"] >= 5:  # Only consider task types with sufficient data
                accuracy = (metrics["successes"] / metrics["attempts"]) * 100
                if accuracy < 80:  # Below 80% accuracy needs improvement
                    summary["improvement_opportunities"].append({
                        "task_type": task_type,
                        "accuracy": accuracy,
                        "attempts": metrics["attempts"]
                    })
        
        return summary
        
    def _save_metrics(self):
        """Save metrics to file."""
        self.metrics["last_updated"] = datetime.now().isoformat()
        
        # Create directory if it doesn't exist
        self.metrics_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.metrics_file, 'w') as f:
            json.dump(self.metrics, f, indent=2)
            
    def get_learning_data(self) -> Dict[str, List]:
        """Get learning data for analysis."""
        return {
            "successful_examples": self.metrics["learning_data"]["successful_examples"],
            "failed_examples": self.metrics["learning_data"]["failed_examples"],
            "routing_patterns": self.metrics["learning_data"]["routing_patterns"]
        }
        
    def add_routing_pattern(self, pattern: Dict[str, Any]):
        """Add a routing pattern for learning."""
        self.metrics["learning_data"]["routing_patterns"].append({
            **pattern,
            "timestamp": datetime.now().isoformat()
        })
        self._save_metrics()
