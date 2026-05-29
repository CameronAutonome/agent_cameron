import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

class AdaptiveOptimizer:
    """Continuously optimizes system performance based on learning data."""
    
    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        self.performance_file = repo_root / "server" / "performance_metrics.json"
        self.learning_file = repo_root / "server" / "learning_patterns.json"
        self.optimization_file = repo_root / "server" / "optimization_history.json"
        self.optimization_history = self._load_optimization_history()
        
    def _load_optimization_history(self) -> Dict[str, Any]:
        """Load optimization history or create new structure."""
        if self.optimization_file.exists():
            try:
                with open(self.optimization_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                logging.error(f"Failed to load optimization history: {e}")
                return self._get_default_history()

        return self._get_default_history()

    def _get_default_history(self) -> Dict[str, Any]:
        return {
            "optimizations": [],
            "performance_trends": {},
            "rule_adjustments": {},
            "last_optimization": None,
            "optimization_count": 0
        }
        
    def analyze_performance_trends(self) -> Dict[str, Any]:
        """Analyze performance trends to identify optimization opportunities."""
        if not self.performance_file.exists():
            return {"status": "no_data"}
            
        with open(self.performance_file, 'r') as f:
            metrics = json.load(f)
        
        trends = {
            "routing_accuracy_trend": self._analyze_routing_trend(metrics),
            "task_performance_trend": self._analyze_task_performance_trend(metrics),
            "agent_efficiency_trend": self._analyze_agent_efficiency_trend(metrics),
            "optimization_opportunities": []
        }
        
        # Identify specific optimization opportunities
        opportunities = self._identify_opportunities(metrics)
        trends["optimization_opportunities"] = opportunities
        
        return trends
        
    def _analyze_routing_trend(self, metrics: Dict) -> Dict[str, Any]:
        """Analyze routing accuracy trends."""
        routing_metrics = metrics.get("routing_accuracy", {})
        
        total_tasks = routing_metrics.get("total_tasks", 0)
        successful_routes = routing_metrics.get("successful_routes", 0)
        
        if total_tasks == 0:
            return {"status": "insufficient_data"}
        
        current_accuracy = (successful_routes / total_tasks) * 100
        
        # Analyze accuracy by task type
        task_type_accuracy = {}
        for task_type, type_metrics in routing_metrics.get("accuracy_by_task_type", {}).items():
            if isinstance(type_metrics, dict):
                attempts = type_metrics.get("attempts", 0)
                successes = type_metrics.get("successes", 0)
            else:
                attempts = 0
                successes = 0
            
            if attempts > 0:
                accuracy = (successes / attempts) * 100
                task_type_accuracy[task_type] = {
                    "accuracy": accuracy,
                    "attempts": attempts,
                    "needs_improvement": accuracy < 80 and attempts >= 5
                }
        
        return {
            "overall_accuracy": current_accuracy,
            "task_type_accuracy": task_type_accuracy,
            "needs_improvement": current_accuracy < 85
        }
        
    def _analyze_task_performance_trend(self, metrics: Dict) -> Dict[str, Any]:
        """Analyze task performance trends."""
        task_metrics = metrics.get("task_performance", {})
        completion_times = task_metrics.get("completion_times", [])
        
        if not completion_times:
            return {"status": "insufficient_data"}
        
        # Calculate average completion time
        avg_time = sum(t["completion_time"] for t in completion_times) / len(completion_times)
        
        # Analyze success rates by workflow
        workflow_performance = {}
        for workflow, rates in task_metrics.get("success_rates", {}).items():
            if isinstance(rates, dict):
                attempts = rates.get("attempts", 0)
                successes = rates.get("successes", 0)
            else:
                attempts = 0
                successes = 0
            
            if attempts > 0:
                success_rate = (successes / attempts) * 100
                workflow_performance[workflow] = {
                    "success_rate": success_rate,
                    "attempts": attempts,
                    "needs_improvement": success_rate < 80
                }
        
        return {
            "average_completion_time": avg_time,
            "workflow_performance": workflow_performance,
            "needs_improvement": any(perf["needs_improvement"] for perf in workflow_performance.values())
        }
        
    def _analyze_agent_efficiency_trend(self, metrics: Dict) -> Dict[str, Any]:
        """Analyze agent efficiency trends."""
        agent_metrics = metrics.get("agent_performance", {})
        
        if not agent_metrics.get("agent_success_rates"):
            return {"status": "insufficient_data"}
        
        agent_efficiency = {}
        for agent, rates in agent_metrics.get("agent_success_rates", {}).items():
            if isinstance(rates, dict):
                attempts = rates.get("attempts", 0)
                successes = rates.get("successes", 0)
            else:
                attempts = 0
                successes = 0
            efficiency = agent_metrics.get("agent_efficiency", {}).get(agent, 0)
            
            if attempts > 0:
                success_rate = (successes / attempts) * 100
                agent_efficiency[agent] = {
                    "success_rate": success_rate,
                    "efficiency": efficiency,
                    "attempts": attempts,
                    "needs_improvement": success_rate < 85 or efficiency > 10.0  # 10 seconds threshold
                }
        
        return {
            "agent_efficiency": agent_efficiency,
            "needs_improvement": any(eff["needs_improvement"] for eff in agent_efficiency.values())
        }
        
    def _identify_opportunities(self, metrics: Dict) -> List[Dict[str, Any]]:
        """Identify specific optimization opportunities."""
        opportunities = []
        
        # Check routing accuracy
        routing_metrics = metrics.get("routing_accuracy", {})
        for task_type, type_metrics in routing_metrics.get("accuracy_by_task_type", {}).items():
            if isinstance(type_metrics, dict):
                attempts = type_metrics.get("attempts", 0)
                successes = type_metrics.get("successes", 0)
            else:
                attempts = 0
                successes = 0
            
            if attempts >= 5:
                accuracy = (successes / attempts) * 100
                if accuracy < 80:
                    opportunities.append({
                        "type": "routing_accuracy",
                        "target": task_type,
                        "current_accuracy": accuracy,
                        "priority": "high" if accuracy < 60 else "medium",
                        "recommendation": f"Improve intent recognition for {task_type} tasks"
                    })
        
        # Check workflow performance
        task_metrics = metrics.get("task_performance", {})
        for workflow, rates in task_metrics.get("success_rates", {}).items():
            if isinstance(rates, dict):
                attempts = rates.get("attempts", 0)
                successes = rates.get("successes", 0)
            else:
                attempts = 0
                successes = 0
            
            if attempts >= 3:
                success_rate = (successes / attempts) * 100
                if success_rate < 75:
                    opportunities.append({
                        "type": "workflow_performance",
                        "target": workflow,
                        "current_success_rate": success_rate,
                        "priority": "high" if success_rate < 50 else "medium",
                        "recommendation": f"Optimize {workflow} workflow execution"
                    })
        
        # Check agent efficiency
        agent_metrics = metrics.get("agent_performance", {})
        for agent, efficiency in agent_metrics.get("agent_efficiency", {}).items():
            if isinstance(efficiency, (int, float)) and efficiency > 15.0:  # 15 seconds threshold
                opportunities.append({
                    "type": "agent_efficiency",
                    "target": agent,
                    "current_efficiency": efficiency,
                    "priority": "medium",
                    "recommendation": f"Optimize {agent} agent response time"
                })
        
        return opportunities
        
    def apply_optimizations(self, opportunities: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Apply optimizations by triggering actual missions in Mission Control."""
        if not opportunities:
            return {"status": "no_opportunities"}

        # 1. Create a consolidated Mission Proposal for these optimizations
        mission_id = f"M-OPT-{datetime.now().strftime('%Y%m%d-%H%M')}"

        mission_content = f"### [{mission_id}] - Autonomous Optimization Cycle\n"
        mission_content += "- **Objective:** Improve system la performance based on identified trends.\n"
        mission_content += "- **Success Criteria:** Verified increase in metrics for identified targets.\n"
        mission_content += "- **Status:** Proposed\n"
        mission_content += "- **Council Seal:** Pending\n\n"
        mission_content += "#### Task Decomposition (The Plan)\n"

        for i, opt in enumerate(opportunities, 1):
            mission_content += f"- [ ] **Task {i}:** {opt['recommendation']} (Target: {opt['target']}) $\rightarrow$ Pending\n"

        mission_content += f"\n#### Strategic Log\n- [{datetime.now().isoformat()}]: Mission triggered by AdaptiveOptimizer based on performance trends.\n---\n"

        # 2. Append to Mission Control
        mission_control_path = self.repo_root / "memory" / "Mission_Control.md"
        with open(mission_control_path, 'a', encoding='utf-8') as f:
            f.write("\n" + mission_content)

        # 3. Keep a minimal record in the history for tracking
        optimization_record = {
            "timestamp": datetime.now().isoformat(),
            "mission_id": mission_id,
            "opportunities_count": len(opportunities),
            "status": "proposed"
        }
        self.optimization_history["optimizations"].append(optimization_record)
        self.optimization_history["last_optimization"] = datetime.now().isoformat()
        self.optimization_history["optimization_count"] += 1
        self._save_optimization_history()

        return {
            "optimizations_applied": len(opportunities),
            "mission_id": mission_id,
            "timestamp": optimization_record["timestamp"]
        }
        
    def _create_optimization(self, opportunity: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create specific optimization for an opportunity."""
        opt_type = opportunity["type"]
        
        if opt_type == "routing_accuracy":
            return self._create_routing_optimization(opportunity)
        elif opt_type == "workflow_performance":
            return self._create_workflow_optimization(opportunity)
        elif opt_type == "agent_efficiency":
            return self._create_agent_optimization(opportunity)
        
        return None
        
    def _create_routing_optimization(self, opportunity: Dict[str, Any]) -> Dict[str, Any]:
        """Create routing accuracy optimization."""
        task_type = opportunity["target"]
        current_accuracy = opportunity["current_accuracy"]
        
        return {
            "type": "routing_accuracy",
            "target": task_type,
            "action": "enhance_intent_recognition",
            "parameters": {
                "task_type": task_type,
                "current_accuracy": current_accuracy,
                "target_accuracy": min(current_accuracy + 15, 95)
            },
            "expected_improvement": f"Improve {task_type} routing accuracy from {current_accuracy:.1f}% to {min(current_accuracy + 15, 95):.1f}%"
        }
        
    def _create_workflow_optimization(self, opportunity: Dict[str, Any]) -> Dict[str, Any]:
        """Create workflow performance optimization."""
        workflow = opportunity["target"]
        current_success_rate = opportunity["current_success_rate"]
        
        return {
            "type": "workflow_performance",
            "target": workflow,
            "action": "optimize_execution",
            "parameters": {
                "workflow": workflow,
                "current_success_rate": current_success_rate,
                "target_success_rate": min(current_success_rate + 20, 90)
            },
            "expected_improvement": f"Improve {workflow} success rate from {current_success_rate:.1f}% to {min(current_success_rate + 20, 90):.1f}%"
        }
        
    def _create_agent_optimization(self, opportunity: Dict[str, Any]) -> Dict[str, Any]:
        """Create agent efficiency optimization."""
        agent = opportunity["target"]
        current_efficiency = opportunity["current_efficiency"]
        
        return {
            "type": "agent_efficiency",
            "target": agent,
            "action": "improve_response_time",
            "parameters": {
                "agent": agent,
                "current_efficiency": current_efficiency,
                "target_efficiency": current_efficiency * 0.7  # 30% improvement
            },
            "expected_improvement": f"Reduce {agent} response time from {current_efficiency:.1f}s to {current_efficiency * 0.7:.1f}s"
        }
        
    def get_optimization_summary(self) -> Dict[str, Any]:
        """Get summary of optimization activities."""
        if not self.optimization_history["optimizations"]:
            return {"status": "no_optimizations"}
        
        recent_optimizations = self.optimization_history["optimizations"][-5:]  # Last 5 optimizations
        
        summary = {
            "total_optimizations": self.optimization_history["optimization_count"],
            "last_optimization": self.optimization_history["last_optimization"],
            "recent_optimizations": recent_optimizations,
            "optimization_frequency": self._calculate_optimization_frequency()
        }
        
        return summary
        
    def _calculate_optimization_frequency(self) -> str:
        """Calculate optimization frequency."""
        if not self.optimization_history["optimizations"]:
            return "no_data"
        
        optimizations = self.optimization_history["optimizations"]
        if len(optimizations) < 2:
            return "insufficient_data"
        
        # Calculate time between last two optimizations
        last_opt = datetime.fromisoformat(optimizations[-1]["timestamp"])
        second_last_opt = datetime.fromisoformat(optimizations[-2]["timestamp"])
        
        time_diff = (last_opt - second_last_opt).total_seconds() / 3600  # Convert to hours
        
        if time_diff < 1:
            return "very_frequent"
        elif time_diff < 6:
            return "frequent"
        elif time_diff < 24:
            return "daily"
        else:
            return "infrequent"
            
    def _save_optimization_history(self):
        """Save optimization history to file."""
        self.optimization_file.parent.mkdir(parents=True, exist_ok=True)

        with open(self.optimization_file, 'w') as f:
            json.dump(self.optimization_history, f, indent=2)

    def log_evolution_event(self, proposal_id: str, delta: float, outcome: str):
        """Log a closed-loop evolution event to the history."""
        record = {
            "timestamp": datetime.now().isoformat(),
            "proposal_id": proposal_id,
            "benchmark_delta": delta,
            "outcome": outcome,
            "version": "1.0"
        }
        self.optimization_history["optimizations"].append(record)
        self._save_optimization_history()
            
    def should_optimize(self) -> bool:
        """Determine if optimization should be run."""
        if not self.optimization_history["last_optimization"]:
            return True  # No optimization yet
        
        last_opt = datetime.fromisoformat(self.optimization_history["last_optimization"])
        time_since_opt = (datetime.now() - last_opt).total_seconds() / 3600  # Hours
        
        # Optimize every 6 hours minimum
        return time_since_opt >= 6
        
    def run_optimization_cycle(self) -> Dict[str, Any]:
        """Run complete optimization cycle."""
        if not self.should_optimize():
            return {"status": "not_needed", "reason": "recent_optimization"}
        
        # Analyze performance trends
        trends = self.analyze_performance_trends()
        
        if trends.get("status") == "no_data":
            return {"status": "no_data", "reason": "insufficient_performance_data"}
        
        # Apply optimizations
        opportunities = trends.get("optimization_opportunities", [])
        optimization_results = self.apply_optimizations(opportunities)
        
        return {
            "status": "completed",
            "trends": trends,
            "optimizations": optimization_results,
            "timestamp": datetime.now().isoformat()
        }
