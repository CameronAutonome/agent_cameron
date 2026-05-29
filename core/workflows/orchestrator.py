from __future__ import annotations
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from server.performance_tracker import PerformanceTracker
from server.learning_system import LearningSystem
from server.adaptive_optimizer import AdaptiveOptimizer
from .utils import _enrich_with_quatrain_data, _load_agent_instruction

from .notifier import run_notifier_workflow
from .proposer import run_proposer_workflow
from .scout import run_scout_workflow
from .research import run_research_workflow
from .nostra import run_nostra_workflow
from .pivot import run_agentic_pivot_workflow

def _classify_task_type(prompt: str) -> str:
    prompt_lower = prompt.lower()
    if any(word in prompt_lower for word in ["slack", "message", "notify", "send"]):
        return "notification"
    elif any(word in prompt_lower for word in ["story", "write", "create", "generate"]):
        return "content_creation"
    elif any(word in prompt_lower for word in ["analyze", "review", "check", "file"]):
        return "analysis"
    elif any(word in prompt_lower for word in ["research", "investigate", "deep dive", "facts", "weather", "temperature", "forecast", "climate"]):
        return "research"
    elif any(word in prompt_lower for word in ["system", "status", "health", "startup"]):
        return "system_operations"
    elif any(word in prompt_lower for word in ["scout", "signal", "intelligence", "trend", "emerging", "monitor", "detect", "rss", "news", "feed", "brief", "inbox", "mission"]):
        return "scout"
    else:
        return "general"

def run_orchestrator_workflow(
    repo_root: Path,
    run_store: Any,
    ollama: Any,
    run_id: str,
    inputs: dict[str, Any]
) -> None:
    prompt = _enrich_with_quatrain_data(inputs.get('prompt', ''))
    inputs['prompt'] = prompt

    try:
        run_store.update_run(run_id, status='running')
        run_store.append_log(run_id, 'Starting Autonomous Strategist with Learning')

        try:
            tracker = PerformanceTracker(repo_root)
            learning_system = LearningSystem(repo_root)
            optimizer = AdaptiveOptimizer(repo_root)
        except ImportError as e:
            run_store.append_log(run_id, f'Learning system import failed: {e}')
            return _basic_orchestrator_workflow(repo_root, run_store, ollama, run_id, inputs)

        if optimizer.should_optimize():
            run_store.append_log(run_id, 'Running adaptive optimization cycle')
            optimization_results = optimizer.run_optimization_cycle()
            run_store.append_log(run_id, f'Optimization completed: {optimization_results.get("status", "unknown")}')

        orchestrator_instruction = _load_agent_instruction(repo_root, 'orchestrator')
        routing_recommendations = learning_system.get_routing_recommendations(prompt)
        recommended_workflow = routing_recommendations.get("recommended_workflow", "orchestrator")
        confidence = routing_recommendations.get("confidence", 0.5)

        task_type = _classify_task_type(prompt)
        reasoning = routing_recommendations.get("reasoning", "")
        if task_type == 'scout' and recommended_workflow == 'orchestrator':
            recommended_workflow = 'scout'
            confidence = 0.9
            reasoning = "Forced scout workflow based on task type classification"

        run_store.append_log(run_id, f'Recommended workflow: {recommended_workflow} (confidence: {confidence:.2f})')

        orchestrator_prompt = f"""Analyze user request and route to appropriate workflows: {prompt}

        Recommended workflow: {recommended_workflow} (confidence: {confidence:.2f})
        Reasoning: {reasoning}
        IMPORTANT: If [STRICT CONTEXT] is provided above, use that quatrain data exclusively.

        Follow the Orchestrator agent instructions exactly. Use the recommendation above but apply your own analysis. POLICY: Zero manual workflow selection required.

        Generate ONLY formatted intelligent routing report."""

        start_time = time.time()
        orchestrator_response = ollama.generate(orchestrator_instruction, orchestrator_prompt, temperature=0.2)
        end_time = time.time()

        run_store.append_log(run_id, 'Generated intelligent routing plan')
        tracker.track_routing_decision(task_type, recommended_workflow, prompt)
        tracker.track_task_performance(run_id, recommended_workflow, start_time, end_time, True)

        learning_system.update_patterns(
            successful_examples=[{
                "task_type": task_type,
                "workflow": recommended_workflow,
                "intent": prompt,
                "timestamp": datetime.now().isoformat()
            }],
            failed_examples=[]
        )

        routing_metadata = {
            "recommended_workflow": recommended_workflow,
            "confidence": confidence,
            "reasoning": reasoning,
            "alternatives": routing_recommendations.get("alternatives", [])
        }

        routing_plan = f"""# Intelligent Routing Report

        ## Metadata
        - **Run ID:** `{run_id}`
        - **Timestamp:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

        ## Recommendation
        {orchestrator_response}

        ## Routing Metadata
        ```json
        {json.dumps(routing_metadata, indent=2)}
        ```

        ## Performance Tracking
        - Task Type: {task_type}
        - Confidence: {confidence:.2f}
        - Processing Time: {end_time - start_time:.2f}s
        """

        orchestrator_path = run_store.write_artifact_text(run_id, 'routing_plan.md', routing_plan)

        run_store.append_log(run_id, f'Executing recommended workflow: {recommended_workflow}')

        # Note: run_generic_agent_workflow and run_flexible_mission_control are still in flexible.py
        # We will import them dynamically or handle them as exceptions to avoid circular imports
        workflow_map = {
            'notifier': run_notifier_workflow,
            'scout': run_scout_workflow,
            'research': run_research_workflow,
            'proposer': run_proposer_workflow,
            'nostra_oracle': run_nostra_workflow,
            'nostra-oracle': run_nostra_workflow,
            'agentic_pivot': run_agentic_pivot_workflow,
        }

        if recommended_workflow in workflow_map and workflow_map[recommended_workflow]:
            workflow_func = workflow_map[recommended_workflow]
            workflow_func(repo_root, run_store, ollama, run_id, inputs)
        else:
            # Fallback to generic agent or flexible mission control (imported from .flexible)
            try:
                from .flexible import run_generic_agent_workflow
                run_generic_agent_workflow(repo_root, run_store, ollama, run_id, inputs, recommended_workflow)
            except Exception as e:
                run_store.append_log(run_id, f'Generic execution failed: {str(e)}')
                run_store.update_run(run_id, status='failed', error=str(e))
                raise

    except Exception as e:
        run_store.update_run(run_id, status='failed', error=str(e))
        run_store.append_log(run_id, f'CRITICAL FAILURE: {str(e)}')
        raise

def _basic_orchestrator_workflow(
    repo_root: Path,
    run_store: Any,
    ollama: Any,
    run_id: str,
    inputs: dict[str, Any]
) -> None:
    prompt = inputs.get('prompt', '')

    try:
        run_store.append_log(run_id, 'Using basic orchestrator (learning system unavailable)')
        orchestrator_instruction = _load_agent_instruction(repo_root, 'orchestrator')
        orchestrator_prompt = f"""Analyze user request and route to appropriate workflows: {prompt}

        Follow the Orchestrator agent instructions exactly. Analyze intent, select optimal workflows, and coordinate execution. POLICY: Zero manual workflow selection required.

        Generate ONLY formatted intelligent routing report."""
        orchestrator_response = ollama.generate(orchestrator_instruction, orchestrator_prompt, temperature=0.2)
        run_store.append_log(run_id, 'Generated intelligent routing plan')
        orchestrator_path = run_store.write_artifact_text(run_id, 'routing_plan.md', orchestrator_response)
        run_store.update_run(
            run_id,
            status='succeeded',
            artifacts={'routing_plan': orchestrator_path},
        )
        run_store.append_log(run_id, 'Basic autonomous routing completed')
    except Exception as e:
        run_store.update_run(run_id, status='failed', error=str(e))
        run_store.append_log(run_id, f'CRITICAL FAILURE: {str(e)}')
        raise
