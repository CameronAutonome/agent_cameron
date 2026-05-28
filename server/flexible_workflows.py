from __future__ import annotations
import json
import re
import time
from datetime import datetime
from pathlib import Path
from server.agents_registry import AgentFileError, backup_and_write_agent, get_agent, list_agents
from server.messenger import MessengerClient, MessengerError
from server.quatrain_scraper import fetch_quatrain
from typing import Any
from server.state_orchestrator import StateOrchestrator

def _enrich_with_quatrain_data(prompt: str) -> str:
    """Helper to fetch quatrain content and inject it into the prompt to prevent hallucination."""
    # Match patterns like C3Q24, c3q024, C1Q1
    match = re.search(r"\b(C\d+Q\d+)\b", prompt, re.IGNORECASE)
    if match:
        ref = match.group(1).upper()
        try:
            data = fetch_quatrain(ref)
            # Injecting the ground truth text and interpretation into the prompt
            return f"{prompt}\n\n[STRICT CONTEXT: NOSTRADAMUS SOURCE DATA FOR {ref}]\n{data.as_prompt_block()}\n\nNote: Use ONLY the source text above. Do not hallucinate different quatrain numbers or contents."
        except Exception:
            # If scraper fails, we fall back to original prompt to avoid workflow breakage
            return prompt
    return prompt

class AgentFileError(Exception):
    pass

def _load_agent_instruction(repo_root: Path, agent_id: str) -> str:
    path = repo_root / 'agents' / f'.agent.{agent_id}.md'
    if not path.exists():
        raise FileNotFoundError(f'Agent {agent_id} not found')
    
    content = path.read_text(encoding='utf-8')
    
    # Inject current date for operational context
    current_date = datetime.now().strftime("%B %d, %Y")
    content = content.replace("{{CURRENT_DATE}}", current_date)
    
    # Fallback for hard-coded legacy dates (e.g. May 13, 2026)
    # This ensures old agent files work without immediate modification
    content = re.sub(r"May 13, 2026", current_date, content)
    
    return content

def run_generic_agent_workflow(
    repo_root: Path,
    run_store: Any,
    ollama: Any,
    run_id: str,
    inputs: dict[str, Any],
    agent_id: str
) -> None:
    """
    Generic executor that runs any agent found in the agents/ directory.
    Prevents failure when Router suggests a valid agent without a hard-coded workflow.
    """
    prompt = inputs.get('prompt', '')
    constraints = inputs.get('constraints', '')
    
    run_store.update_run(run_id, status='running')
    run_store.append_log(run_id, f'Executing Generic Agent Workflow: {agent_id}')
    
    try:
        instruction = _load_agent_instruction(repo_root, agent_id)
    except FileNotFoundError:
        run_store.append_log(run_id, f'Agent file .agent.{agent_id}.md not found. Attempting fallback.')
        parts = agent_id.split('_')
        for part in parts:
            try:
                instruction = _load_agent_instruction(repo_root, part)
                run_store.append_log(run_id, f'Fallback successful: Using agent {part}')
                break
            except FileNotFoundError:
                continue
        else:
            raise Exception(f'No agent instructions found for {agent_id} or its components.')

    full_prompt = f"Task: {prompt}\n\nConstraints: {constraints}\n\nExecute based on your specialized instructions."
    response = ollama.generate(instruction, full_prompt, temperature=0.3)
    
    final_output = f"{response}\n\n---\n**Run ID:** `{run_id}`"
    artifact_name = f"{agent_id}_output.md"
    path = run_store.write_artifact_text(run_id, artifact_name, final_output)
    
    run_store.update_run(
        run_id,
        status='succeeded',
        artifacts={agent_id: path},
    )
    run_store.append_log(run_id, f'Generic Agent {agent_id} completed successfully')

def run_notifier_workflow(
    repo_root: Path,
    run_store: Any,
    ollama: Any,
    run_id: str,
    inputs: dict[str, Any]
) -> None:
    """Workflow for system notifications and Slack delivery tasks."""
    prompt = inputs.get('prompt', '')
    constraints = inputs.get('constraints', '')
    
    run_store.update_run(run_id, status='running')
    run_store.append_log(run_id, 'Starting Notifier Workflow')
    
    # Load notifier agent instructions
    notifier_instruction = _load_agent_instruction(repo_root, 'notifier')
    
    # Generate notifier response
    notifier_prompt = f"""Generate a Slack notification for this task: {prompt}

Constraints: {constraints}

Follow the Notifier agent instructions exactly. Extract ACTUAL content/data from previous tasks and format it for Slack. POLICY: Always include a link to file in 'inbox/' folder for user review.

Generate ONLY the formatted Slack message content. The workflow system will handle delivery."""
    
    notifier_response = ollama.generate(notifier_instruction, notifier_prompt, temperature=0.2)
    run_store.append_log(run_id, 'Generated notification')
    
    # Save notifier response
    notifier_path = run_store.write_artifact_text(run_id, 'notification.md', notifier_response)
    
    # Try to send Slack message
    try:
        messenger = MessengerClient()
        success = messenger.send_message(notifier_response)
        if success:
            run_store.append_log(run_id, 'Slack notification sent successfully')
        else:
            run_store.append_log(run_id, 'Failed to send Slack notification')
    except MessengerError as e:
        run_store.append_log(run_id, f'Messenger error: {e}')
    except Exception as e:
        run_store.append_log(run_id, f'Unexpected error sending notification: {e}')
    
    run_store.update_run(
        run_id,
        status='succeeded',
        artifacts={'notification': notifier_path},
    )
    run_store.append_log(run_id, 'Notifier workflow completed successfully')


def run_nostra_workflow(
    repo_root: Path,
    run_store: Any,
    ollama: Any,
    run_id: str,
    inputs: dict[str, Any]
) -> None:
    """Workflow for creative script generation using nostra and oracle agents."""
    prompt = inputs.get("prompt", "")
    constraints = inputs.get("constraints", "")

    run_store.update_run(run_id, status="running")
    run_store.append_log(run_id, "Starting Nostra-Oracle Creative Workflow")

    # Load agent instructions
    nostra_instruction = _load_agent_instruction(repo_root, "nostra")
    oracle_instruction = _load_agent_instruction(repo_root, "oracle")

    # Step 1: Generate 3 variants with Nostra
    variants_prompt = f"""Create 3 distinct script variants based on this prompt: {prompt}

Constraints: {constraints}

Follow the Nostra agent instructions exactly. Generate 3 different versions:
1. Future/Epic tone
2. Imminent/Urgent tone  
3. Historical/Tragic tone

Each variant must be exactly 230-240 words and follow the specified format."""

    variants_response = ollama.generate(nostra_instruction, variants_prompt, temperature=0.7)
    run_store.append_log(run_id, "Generated 3 script variants")

    # Step 2: Oracle selects best variant
    oracle_prompt = f"""You are the Oracle agent. Analyze these 3 script variants and select the one with highest viral success probability.

{variants_response}

Evaluate based on the oracle selection criteria:
- Viral Potential
- Narrative Cohesion
- Platform Suitability

Select the variant with optimal balance for maximum viral success. Return the selected variant's content only."""

    selected_response = ollama.generate(oracle_instruction, oracle_prompt, temperature=0.3)
    run_store.append_log(run_id, "Oracle selected best variant")

    # Step 3: Master the selected variant
    master_prompt = f"""Refine this selected script into an elite 235-word masterpiece:

{selected_response}

Refine following the Nostra agent instructions. Ensure it includes proper Century/Quatrain ID and hashtags."""

    final_response = ollama.generate(nostra_instruction, master_prompt, temperature=0.5)
    run_store.append_log(run_id, "Mastered final script")

    # Save all artifacts with Run ID
    variants_output = f"{variants_response}\n\n---\n**Run ID:** `{run_id}`"
    selected_output = f"{selected_response}\n\n---\n**Run ID:** `{run_id}`"
    final_output = f"{final_response}\n\n---\n**Run ID:** `{run_id}`"
    
    variants_path = run_store.write_artifact_text(run_id, "script_variants.md", variants_output)
    selected_path = run_store.write_artifact_text(run_id, "selected_variant.md", selected_output)
    final_path = run_store.write_artifact_text(run_id, "final_script.md", final_output)

    run_store.update_run(
        run_id,
        status="succeeded",
        artifacts={
            "script_variants": variants_path,
            "selected_variant": selected_path,
            "final_script": final_path,
        },
    )
    run_store.append_log(run_id, "Nostra-Oracle workflow completed successfully")
    # Don't send notification for nostra-oracle to reduce noise
    # _notify_completion("🎭 Creative Script Mastered and Ready for Review.")


def run_orchestrator_workflow(
    repo_root: Path,
    run_store: Any,
    ollama: Any,
    run_id: str,
    inputs: dict[str, Any]
) -> None:
    """Workflow for intelligent task routing and autonomous execution with self-improvement."""
    # Ground the prompt in reality if a quatrain is mentioned
    prompt = _enrich_with_quatrain_data(inputs.get('prompt', ''))
    inputs['prompt'] = prompt # Update inputs so downstream agents inherit the context
    
    run_store.update_run(run_id, status='running')
    run_store.append_log(run_id, 'Starting Autonomous Strategist with Learning')
    
    # Import self-improvement components
    try:
        from server.performance_tracker import PerformanceTracker
        from server.learning_system import LearningSystem
        from server.adaptive_optimizer import AdaptiveOptimizer
        
        # Initialize components
        tracker = PerformanceTracker(repo_root)
        learning_system = LearningSystem(repo_root)
        optimizer = AdaptiveOptimizer(repo_root)
    except ImportError as e:
        run_store.append_log(run_id, f'Learning system import failed: {e}')
        # Fallback to basic orchestrator
        return _basic_orchestrator_workflow(repo_root, run_store, ollama, run_id, inputs)
    
    
    # Run optimization cycle if needed
    if optimizer.should_optimize():
        run_store.append_log(run_id, 'Running adaptive optimization cycle')
        optimization_results = optimizer.run_optimization_cycle()
        run_store.append_log(run_id, f'Optimization completed: {optimization_results.get("status", "unknown")}')
    
    # Load orchestrator agent instructions
    orchestrator_instruction = _load_agent_instruction(repo_root, 'orchestrator')
    
    # Get intelligent routing recommendations
    routing_recommendations = learning_system.get_routing_recommendations(prompt)
    recommended_workflow = routing_recommendations.get("recommended_workflow", "orchestrator")
    confidence = routing_recommendations.get("confidence", 0.5)
    
    # Task type classification for override
    task_type = _classify_task_type(prompt)
    
    # Force scout workflow if task type is scout, even if orchestrator is recommended
    reasoning = routing_recommendations.get("reasoning", "")
    if task_type == 'scout' and recommended_workflow == 'orchestrator':
        recommended_workflow = 'scout'
        confidence = 0.9  # High confidence for manual override
        reasoning = "Forced scout workflow based on task type classification"
    
    run_store.append_log(run_id, f'Recommended workflow: {recommended_workflow} (confidence: {confidence:.2f})')
    
    # Generate orchestrator response with enhanced routing logic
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
    
    # Track performance
    tracker.track_routing_decision(task_type, recommended_workflow, prompt)
    tracker.track_task_performance(run_id, recommended_workflow, start_time, end_time, True)
    
    # Update learning patterns (simulate success for now)
    learning_system.update_patterns(
        successful_examples=[{
            "task_type": task_type,
            "workflow": recommended_workflow,
            "intent": prompt,
            "timestamp": datetime.now().isoformat()
        }],
        failed_examples=[]
    )
    
    # Save orchestrator response with routing metadata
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
    
    # Execute the recommended workflow autonomously
    run_store.append_log(run_id, f'Executing recommended workflow: {recommended_workflow}')
    
    workflow_map = {
        'notifier': run_notifier_workflow,
        'scout': run_scout_workflow,
        'research': run_research_workflow,
        'proposer': run_proposer_workflow,
        'nostra_oracle': run_nostra_workflow,
        'nostra-oracle': run_nostra_workflow,
        'agentic_pivot': run_agentic_pivot_workflow,
    }
    
    if 'run_flexible_mission_control' in globals():
        workflow_map['flexible_mission_control'] = globals()['run_flexible_mission_control']

    if recommended_workflow in workflow_map and workflow_map[recommended_workflow]:
        workflow_func = workflow_map[recommended_workflow]
        workflow_func(repo_root, run_store, ollama, run_id, inputs)
    else:
        # Route to Generic Agent Executor for specialized agents (like nostra_oracle)
        try:
            run_generic_agent_workflow(repo_root, run_store, ollama, run_id, inputs, recommended_workflow)
        except Exception as e:
            run_store.append_log(run_id, f'Generic execution failed: {str(e)}')
            run_store.update_run(run_id, status='failed', error=str(e))


def _basic_orchestrator_workflow(
    repo_root: Path,
    run_store: Any,
    ollama: Any,
    run_id: str,
    inputs: dict[str, Any]
) -> None:
    """Basic orchestrator workflow fallback without learning system."""
    prompt = inputs.get('prompt', '')
    
    run_store.append_log(run_id, 'Using basic orchestrator (learning system unavailable)')
    
    # Load orchestrator agent instructions
    orchestrator_instruction = _load_agent_instruction(repo_root, 'orchestrator')
    
    # Generate orchestrator response with routing logic
    orchestrator_prompt = f"""Analyze user request and route to appropriate workflows: {prompt}

Follow the Orchestrator agent instructions exactly. Analyze intent, select optimal workflows, and coordinate execution. POLICY: Zero manual workflow selection required.

Generate ONLY formatted intelligent routing report."""
    
    orchestrator_response = ollama.generate(orchestrator_instruction, orchestrator_prompt, temperature=0.2)
    run_store.append_log(run_id, 'Generated intelligent routing plan')
    
    # Save orchestrator response
    orchestrator_path = run_store.write_artifact_text(run_id, 'routing_plan.md', orchestrator_response)
    
    run_store.update_run(
        run_id,
        status='succeeded',
        artifacts={'routing_plan': orchestrator_path},
    )
    run_store.append_log(run_id, 'Basic autonomous routing completed')


def _classify_task_type(prompt: str) -> str:
    """Classify task type from prompt."""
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


def run_scout_workflow(
    repo_root: Path,
    run_store: Any,
    ollama: Any,
    run_id: str,
    inputs: dict[str, Any]
) -> None:
    """Workflow for intelligence gathering and trend spotting using scout agent."""
    prompt = inputs.get("prompt", "")
    constraints = inputs.get("constraints", "")
    
    run_store.update_run(run_id, status="running")
    run_store.append_log(run_id, "Starting Scout Workflow for signal detection")
    
    # Create inbox and images folders if they don't exist
    inbox_dir = repo_root / "inbox"
    inbox_dir.mkdir(exist_ok=True)
    
    images_dir = repo_root / "images"
    images_dir.mkdir(exist_ok=True)
    
    run_store.append_log(run_id, f"Inbox folder ready: {inbox_dir}")
    run_store.append_log(run_id, f"Images folder ready: {images_dir}")
    
    # Load scout agent instructions
    scout_instruction = _load_agent_instruction(repo_root, "scout")
    
    # Tool execution loop
    from server.tools import execute_tool
    from server.tool_evolution_engine import ToolEvolutionEngine
    evolver = ToolEvolutionEngine(repo_root, ollama, run_store)
    
    messages = [
        {"role": "system", "content": scout_instruction},
        {"role": "user", "content": prompt}
    ]
    
    max_iterations = 5
    response = ""
    
    for i in range(max_iterations):
        run_store.append_log(run_id, f"Scout iteration {i+1}...")
        response = ollama.chat(messages, temperature=0.7)
        messages.append({"role": "assistant", "content": response})
        
        # Check for tool calls
        # Expected format: TOOL_CALL: tool_name(arg1="val1", ...)
        tool_match = re.search(r'TOOL_CALL:\s*(\w+)\((.*)\)', response)
        
        if tool_match:
            tool_name = tool_match.group(1)
            args_str = tool_match.group(2)
            
            run_store.append_log(run_id, f"Executing tool: {tool_name}({args_str})")
            
            # Simple argument parser for key="value" pairs
            args = {}
            arg_pairs = re.findall(r'(\w+)=["\'](.*?)["\']', args_str)
            for k, v in arg_pairs:
                args[k] = v
            
            try:
                result = execute_tool(tool_name, **args)
            except ValueError as e:
                run_store.append_log(run_id, f"Tool '{tool_name}' missing. Attempting autonomous evolution...")
                success = evolver.evolve_tool(tool_name, args, prompt)
                if success:
                    run_store.append_log(run_id, f"Evolution successful. Retrying tool execution...")
                    try:
                        result = execute_tool(tool_name, **args)
                    except Exception as retry_e:
                        result = {"error": f"Tool evolved but execution failed: {str(retry_e)}"}
                else:
                    result = {"error": f"Tool '{tool_name}' missing and evolution failed."}
            except Exception as e:
                result = {"error": f"Tool execution failed: {str(e)}"}
            
            result_str = json.dumps(result, indent=2)
            run_store.append_log(run_id, f"Tool result received ({len(result_str)} bytes)")
            messages.append({"role": "user", "content": f"TOOL_RESULT: {result_str}"})
        else:
            # No tool call, we're done
            break
    
    # Save original response as mission brief with Run ID
    final_output = f"{response}\n\n---\n**Run ID:** `{run_id}`"
    brief_path = run_store.write_artifact_text(run_id, "mission_brief.md", final_output)
    
    # Also save to inbox folder with timestamp
    import datetime
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    inbox_filename = f"scout_brief_{timestamp}.md"
    inbox_path = inbox_dir / inbox_filename
    inbox_path.write_text(final_output, encoding="utf-8")
    run_store.append_log(run_id, f"Mission brief also saved to inbox: {inbox_filename}")
    
    # Prepare artifacts list
    artifacts = {"mission_brief": brief_path, "inbox_copy": str(inbox_path)}
    
    # Extract and download images from the response
    downloaded_images = _download_images_from_response(response, images_dir, run_store, run_id)
    
    if downloaded_images:
        artifacts.update(downloaded_images)
        run_store.append_log(run_id, f"Downloaded {len(downloaded_images)} images")
    
    run_store.update_run(
        run_id,
        status="succeeded",
        artifacts=artifacts,
    )
    run_store.append_log(run_id, "Scout workflow completed successfully")
    # Don't send notification for scout to reduce noise
    # _notify_completion(f"📡 Scout Mission Complete: Found {len(downloaded_images)} signals/images.")


def run_research_workflow(
    repo_root: Path,
    run_store: Any,
    ollama: Any,
    run_id: str,
    inputs: dict[str, Any]
) -> None:
    """Workflow for deep information retrieval and analysis using researcher agent."""
    prompt = inputs.get("prompt", "")
    
    run_store.update_run(run_id, status="running")
    run_store.append_log(run_id, "Starting Research Workflow")
    
    # Load researcher agent instructions
    researcher_instruction = _load_agent_instruction(repo_root, "researcher")
    
    # Tool execution loop
    from server.tools import execute_tool
    from server.tool_evolution_engine import ToolEvolutionEngine
    evolver = ToolEvolutionEngine(repo_root, ollama, run_store)
    
    messages = [
        {"role": "system", "content": researcher_instruction},
        {"role": "user", "content": prompt}
    ]
    
    max_iterations = 5
    response = ""
    
    for i in range(max_iterations):
        run_store.append_log(run_id, f"Research iteration {i+1}...")
        response = ollama.chat(messages, temperature=0.3)
        messages.append({"role": "assistant", "content": response})
        
        # Check for tool calls
        tool_match = re.search(r'TOOL_CALL:\s*(\w+)\((.*)\)', response)
        
        if tool_match:
            tool_name = tool_match.group(1)
            args_str = tool_match.group(2)
            
            run_store.append_log(run_id, f"Executing tool: {tool_name}({args_str})")
            
            # Simple argument parser
            args = {}
            arg_pairs = re.findall(r'(\w+)=["\'](.*?)["\']', args_str)
            for k, v in arg_pairs:
                args[k] = v
            
            try:
                result = execute_tool(tool_name, **args)
            except ValueError as e:
                run_store.append_log(run_id, f"Tool '{tool_name}' missing. Attempting autonomous evolution...")
                success = evolver.evolve_tool(tool_name, args, prompt)
                if success:
                    run_store.append_log(run_id, f"Evolution successful. Retrying tool execution...")
                    try:
                        result = execute_tool(tool_name, **args)
                    except Exception as retry_e:
                        result = {"error": f"Tool evolved but execution failed: {str(retry_e)}"}
                else:
                    result = {"error": f"Tool '{tool_name}' missing and evolution failed."}
            except Exception as e:
                result = {"error": f"Tool execution failed: {str(e)}"}
            
            result_str = json.dumps(result, indent=2)
            run_store.append_log(run_id, f"Tool result received ({len(result_str)} bytes)")
            messages.append({"role": "user", "content": f"TOOL_RESULT: {result_str}"})
        else:
            break
    
    # Save response with Run ID
    final_output = f"{response}\n\n---\n**Run ID:** `{run_id}`"
    research_path = run_store.write_artifact_text(run_id, "research_report.md", final_output)
    
    run_store.update_run(
        run_id,
        status="succeeded",
        artifacts={"research_report": research_path},
    )
    run_store.append_log(run_id, "Research workflow completed successfully")
    # Don't send notification for research to reduce noise
    # _notify_completion(f"🔬 Research Complete: {prompt[:50]}...")

def run_proposer_workflow(
    repo_root: Path,
    run_store: Any,
    ollama: Any,
    run_id: str,
    inputs: dict[str, Any]
) -> None:
    """Workflow for generating architectural mission proposals from signals."""
    prompt = inputs.get("prompt", "")
    run_store.update_run(run_id, status="running")
    run_store.append_log(run_id, "Starting Mission Proposer Workflow")
    
    # Create proposals folder if it doesn't exist
    proposals_dir = repo_root / "proposals"
    proposals_dir.mkdir(exist_ok=True)
    
    # Load proposer agent instructions
    proposer_instruction = _load_agent_instruction(repo_root, "proposer")
    
    proposer_prompt = f"""Based on this signal/intelligence, generate a detailed Mission Proposal:
    
    {prompt}
    
    Follow the Proposer agent instructions exactly. Create a complete architectural plan with a Mermaid diagram."""
    
    response = ollama.generate(proposer_instruction, proposer_prompt, temperature=0.4)
    run_store.append_log(run_id, "Generated mission proposal")
    
    # Save to artifacts
    final_output = f"{response}\n\n---\n**Run ID:** `{run_id}`"
    proposal_path = run_store.write_artifact_text(run_id, "mission_proposal.md", final_output)
    
    # Save to proposals folder
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    proposal_filename = f"proposal_{timestamp}.md"
    proposal_file = proposals_dir / proposal_filename
    proposal_file.write_text(final_output, encoding="utf-8")
    run_store.append_log(run_id, f"Proposal saved to proposals/ directory: {proposal_filename}")
    
    run_store.update_run(
        run_id,
        status="succeeded",
        artifacts={"mission_proposal": proposal_path, "proposal_file": str(proposal_file)},
    )
    
    # Don't send notification for proposals to reduce noise
    # _notify_completion(f"💡 New Mission Proposal Generated: {proposal_filename}\nCheck the proposals/ directory.")
    run_store.append_log(run_id, "Proposer workflow completed successfully")

def _notify_completion(message: str) -> None:
    """Helper to send Slack notifications on workflow completion."""
    try:
        messenger = MessengerClient()
        # Only send critical notifications, not all completions
        if "error" in message.lower() or "failed" in message.lower():
            messenger.send_message(f"❌ {message}")
        # Skip success notifications to reduce noise
    except Exception as e:
        print(f"Failed to send Slack notification: {e}")



def _download_images_from_response(response: str, images_dir: Path, run_store: Any, run_id: str) -> dict[str, str]:
    """Extract image URLs from response and download them."""
    import re
    import requests
    import uuid
    from urllib.parse import urlparse
    
    downloaded_images = {}
    
    # Find image URLs in the response using non-capturing groups
    image_url_pattern = r'https?://[^\s\)]+\.(?:jpg|jpeg|png|gif|webp|svg)(?:\?[^\s\)]*)?'
    full_image_urls = re.findall(image_url_pattern, response, re.IGNORECASE)
    
    if not full_image_urls:
        run_store.append_log(run_id, "No image URLs found in response")
        return downloaded_images
    
    run_store.append_log(run_id, f"Found {len(full_image_urls)} image URLs to download")
    
    for i, image_url in enumerate(full_image_urls):
        try:
            # Generate unique filename
            file_ext = image_url.split('.')[-1].split('?')[0]  # Extract extension without query params
            unique_id = str(uuid.uuid4())[:8]
            filename = f"scout_image_{unique_id}_{i+1}.{file_ext}"
            image_path = images_dir / filename
            
            # Download image
            run_store.append_log(run_id, f"Downloading image: {image_url}")
            response_img = requests.get(image_url, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
            response_img.raise_for_status()
            
            # Save image
            with open(image_path, 'wb') as f:
                f.write(response_img.content)
            
            # Add to artifacts
            artifact_name = f"image_{i+1}"
            downloaded_images[artifact_name] = str(image_path)
            run_store.append_log(run_id, f"Successfully downloaded: {filename}")
            
        except Exception as e:
            run_store.append_log(run_id, f"Error processing {image_url}: {str(e)}")
    
    return downloaded_images


def run_flexible_mission_control(
    repo_root: Path,
    run_store: Any,
    ollama: Any,
    run_id: str,
    inputs: dict[str, Any]
) -> None:
    """Main flexible workflow that routes to appropriate specialized workflows."""
    # Ground the prompt in reality if a quatrain is mentioned
    prompt = _enrich_with_quatrain_data(inputs.get('prompt', ''))
    inputs['prompt'] = prompt
    
    run_store.update_run(run_id, status='running')
    run_store.append_log(run_id, 'Starting mission')
    
    # Simple fallback to developer agent
    developer_instruction = _load_agent_instruction(repo_root, 'developer')
    response = ollama.generate(developer_instruction, prompt, temperature=0.3)
    
    response_path = run_store.write_artifact_text(run_id, 'response.md', response)
    run_store.update_run(
        run_id,
        status='succeeded',
        artifacts={'response': response_path},
    )
    run_store.append_log(run_id, 'Mission completed successfully')


def run_agentic_pivot_workflow(
    repo_root: Path,
    run_store: Any,
    ollama: Any,
    run_id: str,
    inputs: dict[str, Any]
) -> None:
    """
    Advanced state-aware workflow for multi-agent execution.
    Part of 'Project Agentic Pivot' Phase 1.
    """
    import asyncio
    
    prompt = inputs.get('prompt', '')
    run_store.update_run(run_id, status='running')
    run_store.append_log(run_id, 'Starting Agentic Pivot (State-Aware) Workflow')
    
    # Initialize Blackboard
    run_store.update_blackboard(run_id, {
        "initial_prompt": prompt,
        "mission_start": datetime.now().isoformat(),
        "status": "initializing"
    })
    
    orchestrator = StateOrchestrator(repo_root, run_store, ollama, run_id)
    
    try:
        # Step 1: Strategic Planning Turn
        run_store.append_log(run_id, "🧠 Initiating Strategic Planning...")
        asyncio.run(orchestrator.execute_turn(
            "strategist", 
            "Analyze the prompt and generate a multi-agent execution plan. Include HOTL checkpoints where necessary.",
            ["initial_prompt"]
        ))
        
        # Step 2: Retrieve the generated plan from the blackboard
        blackboard = orchestrator.get_blackboard()
        dynamic_sequence = blackboard.get("execution_plan")
        
        if not dynamic_sequence:
            run_store.append_log(run_id, "⚠️ Strategist failed to generate an execution plan. Falling back to default sequence.")
            dynamic_sequence = [
                {"agent": "developer", "task": "Implement the requested change.", "context": ["initial_prompt"]},
                {"type": "checkpoint", "reason": "Review changes."},
                {"agent": "reviewer", "task": "Verify the implementation.", "context": ["technical_output"]}
            ]
        
        # Step 3: Run the Dynamic Sequence
        final_content = asyncio.run(orchestrator.run_sequence(dynamic_sequence))
        
        if final_content == "PAUSED_FOR_APPROVAL":
            # Keep this notification as it requires user action
            _notify_completion("🛑 Mission paused at HOTL checkpoint. Approval required in Dashboard.")
            return

        # Save final report artifact
        artifact_path = run_store.write_artifact_text(run_id, "agentic_pivot_report.md", final_content)
        
        run_store.update_run(
            run_id,
            status="succeeded",
            artifacts={"agentic_pivot_report": artifact_path}
        )
        run_store.append_log(run_id, 'Agentic Pivot workflow completed successfully')
        # Don't send notification for agentic pivot success to reduce noise
        # _notify_completion("🔄 Agentic Pivot Workflow (Phase 1) executed successfully.")
        
    except Exception as e:
        run_store.append_log(run_id, f"Agentic Pivot failed: {str(e)}")
        run_store.update_run(run_id, status='failed', error=str(e))
