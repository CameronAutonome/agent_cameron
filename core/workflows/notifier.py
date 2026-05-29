from __future__ import annotations
from pathlib import Path
from typing import Any
from server.messenger import MessengerClient, MessengerError
from .utils import _load_agent_instruction

def run_notifier_workflow(
    repo_root: Path,
    run_store: Any,
    ollama: Any,
    run_id: str,
    inputs: dict[str, Any]
) -> None:
    prompt = inputs.get('prompt', '')
    constraints = inputs.get('constraints', '')

    try:
        run_store.update_run(run_id, status='running')
        run_store.append_log(run_id, 'Starting Notifier Workflow')

        notifier_instruction = _load_agent_instruction(repo_root, 'notifier')
        notifier_prompt = f"""Generate a Slack notification for this task: {prompt}

        Constraints: {constraints}

        Follow the Notifier agent instructions exactly. Extract ACTUAL content/data from previous tasks and format it for Slack. POLICY: Always include a link to file in 'inbox/' folder for user review.

        Generate ONLY the formatted Slack message content. The workflow system will handle delivery."""

        notifier_response = ollama.generate(notifier_instruction, notifier_prompt, temperature=0.2)
        run_store.append_log(run_id, 'Generated notification')
        notifier_path = run_store.write_artifact_text(run_id, 'notification.md', notifier_response)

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
    except Exception as e:
        run_store.update_run(run_id, status='failed', error=str(e))
        run_store.append_log(run_id, f'CRITICAL FAILURE: {str(e)}')
        raise
