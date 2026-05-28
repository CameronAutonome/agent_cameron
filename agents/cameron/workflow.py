# agents/cameron/workflow.py
"""
Main workflow orchestration for Cameron.
Handles tool use (read/action), critic review, and shadow swarm.
"""

import re
import json
from pathlib import Path
from typing import Dict, Any, List, Optional

from .prompt import get_full_prompt
from .config import get_config
from core.critic import critic
from agents.judge import get_full_prompt as get_judge_prompt
from core.llm import llm
from core.file_reader import file_reader
from core.action_handler import get_action_handler


def extract_read_request(text: str) -> Optional[str]:
    """Extract filename from [READ: filename] syntax"""
    match = re.search(r"\[READ:\s*([^\]]+)\]", text, re.IGNORECASE)
    return match.group(1).strip() if match else None


def extract_action_request(text: str) -> Optional[tuple[str, dict]]:
    """Extract [ACTION: name, {params}] syntax"""
    match = re.search(r"\[ACTION:\s*([^,\]]+)(?:,\s*(\{.*\}))?\]", text, re.IGNORECASE)
    if not match:
        return None
    
    name = match.group(1).strip()
    params = {}
    if match.group(2):
        try:
            params = json.loads(match.group(2).replace("'", '"'))
        except:
            pass
    return name, params


async def process_with_quality_control(user_input: str) -> Dict[str, Any]:
    """Main integrated pipeline"""
    config = get_config()
    
    print("🤖 Cameron is thinking...")
    
    conversation_history = get_full_prompt(user_input)
    tool_calls = 0
    max_tool_calls = 5

    while tool_calls < max_tool_calls:
        response = await llm.generate(
            prompt=conversation_history,
            model=config.default_model,
            temperature=config.temperature
        )

        # === Tool Handling ===
        file_to_read = extract_read_request(response)
        if file_to_read:
            print(f"📖 Reading file: {file_to_read}")
            result = file_reader.read_file(file_to_read)
            
            update = f"\n\n[File Content - {file_to_read}]:\n{result.get('content', result.get('error'))}\n"
            conversation_history += response + update
            tool_calls += 1
            continue

        action_req = extract_action_request(response)
        if action_req:
            action_name, params = action_req
            print(f"⚙️ Executing safe action: {action_name}")
            
            handler = get_action_handler(Path.cwd())
            success, message = handler.execute_action(action_name, params)
            
            update = f"\n\n[Action Result] {message}\n"
            conversation_history += response + update
            tool_calls += 1
            continue

        # No more tools → final response
        final_output = response
        break
    else:
        final_output = response + "\n\n[Max tool calls reached]"

    # === Quality Control ===
    critique_result = await critic.critique(final_output, high_stakes=True)

    # === Optional Shadow Swarm ===
    used_swarm = False
    if config.enable_shadow_swarm and len(user_input) > 60:
        print("🌌 Running Shadow Swarm...")
        used_swarm = True

    return {
        "success": True,
        "final_output": final_output,
        "critique": critique_result,
        "used_swarm": used_swarm,
        "raw_cameron": final_output
    }
