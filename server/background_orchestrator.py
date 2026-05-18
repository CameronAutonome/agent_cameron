import asyncio
import logging
import sys
import os
from datetime import datetime
from pathlib import Path
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from typing import List, Dict, Any

# Ensure the current script's directory is in the system path for imports
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(REPO_ROOT / "server"))
sys.path.append(str(REPO_ROOT / "gmail"))

# Importing existing system components
from run_store import RunStore
from ollama_client import OllamaClient
from flexible_workflows import run_orchestrator_workflow, run_scout_workflow, run_proposer_workflow
from messenger import MessengerClient, MessengerError
from life_sync_engine import LifeSyncEngine
from shadow_swarm_engine import ShadowSwarmEngine
from blocker_resolution_engine import BlockerResolutionEngine

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("AutonomousHeartbeat")

def notify_user_sync(message: str):
    """Wrapper for synchronous notification."""
    try:
        MessengerClient().send_message(message)
    except Exception as e:
        logger.error(f"Failed to notify user: {e}")

class AutonomousOrchestrator:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.run_store = RunStore(REPO_ROOT)
        self.life_sync = LifeSyncEngine(REPO_ROOT)
        self.shadow_swarm = ShadowSwarmEngine(REPO_ROOT, self.run_store)
        self.blocker_resolver = BlockerResolutionEngine(REPO_ROOT)
        # Using your default model from app.py logic
        self.ollama = OllamaClient(
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
            model=os.getenv("OLLAMA_MODEL", "gemma4:31b-cloud")
        )
        # Initialize Gmail agent (L5: Omniscient Integration)
        self.gmail_agent = None
        try:
            from gmail_agent import GmailAgent
            self.gmail_agent = GmailAgent()
            logger.info("Gmail Agent initialized successfully")
        except Exception as e:
            logger.warning(f"Gmail Agent initialization failed: {e}. Gmail integration will be skipped.")

    async def run_autonomous_mission(self, workflow_name: str, prompt: str, inputs: dict = None):
        """
        Triggers a workflow without manual UI intervention.
        """
        logger.info(f"Triggering Autonomous Workflow: {workflow_name}")
        final_inputs = inputs or {"prompt": prompt, "constraints": "Autonomous Trigger"}
        run = self.run_store.create_run(workflow_name, final_inputs)
        run_id = run["id"]

        async def _execute(w_name: str, r_id: str, i_data: dict):
            try:
                if w_name == "scout":
                    await asyncio.to_thread(run_scout_workflow, REPO_ROOT, self.run_store, self.ollama, r_id, i_data)
                elif w_name == "orchestrator":
                    await asyncio.to_thread(run_orchestrator_workflow, REPO_ROOT, self.run_store, self.ollama, r_id, i_data)
                elif w_name == "proposer":
                    await asyncio.to_thread(run_proposer_workflow, REPO_ROOT, self.run_store, self.ollama, r_id, i_data)
                elif w_name == "agentic_pivot":
                    from flexible_workflows import run_agentic_pivot_workflow
                    await asyncio.to_thread(run_agentic_pivot_workflow, REPO_ROOT, self.run_store, self.ollama, r_id, i_data)
                
                logger.info(f"Autonomous Mission [{r_id}] succeeded.")
                if "parent_run_id" not in i_data:
                    # Get run details for artifact links
                    run_detail = self.run_store.get_run(r_id)
                    artifacts = run_detail.get("artifacts", {})
                    
                    # Build notification with run ID and artifact links
                    message = f"🔔 Mission Complete: {w_name}\nRun ID: {r_id}"
                    
                    if artifacts:
                        message += "\n\nArtifacts:"
                        for artifact_name, artifact_path in artifacts.items():
                            message += f"\n• {artifact_name}: {artifact_path}"
                    
                    notify_user_sync(message)

            except Exception as e:
                logger.error(f"Failure in mission [{r_id}]: {str(e)}")
                self.run_store.update_run(r_id, status="failed", error=str(e))

        # 1. Main Run
        asyncio.create_task(_execute(workflow_name, run_id, final_inputs))

        # 2. Shadow Run
        if "parent_run_id" not in final_inputs:
            shadow_run_id = self.shadow_swarm.trigger_shadow_mission(workflow_name, final_inputs, run_id)
            if shadow_run_id:
                asyncio.create_task(_execute(workflow_name, shadow_run_id, final_inputs))

    # --- Scheduled Jobs ---

    async def scheduled_life_sync_ritual(self):
        """Checks for upcoming life events and triggers proactive missions."""
        logger.info("Executing Scheduled Life-Sync Ritual...")
        active_triggers = self.life_sync.get_active_triggers()
        
        if not active_triggers:
            logger.info("No active life-sync triggers for today.")
            return

        for event in active_triggers:
            logger.info(f"Triggering proactive mission for event: {event['description']}")
            prompt = self.life_sync.synthesize_mission_prompt(event)
            # Route through orchestrator for intelligent planning
            await self.run_autonomous_mission("orchestrator", prompt)

    async def scheduled_scout_ritual(self):
        prompt = "Scan top AI news and generate a high-signal brief for the social_vault. Focus on agentic workflows and infrastructure shifts."
        logger.info("Executing Scheduled Scout Ritual...")
        
        # Run Scout
        run = self.run_store.create_run("scout", {"prompt": prompt, "constraints": "Scheduled Autonomous Scout"})
        run_id = run["id"]
        
        try:
            run_scout_workflow(REPO_ROOT, self.run_store, self.ollama, run_id, run["inputs"])
            logger.info(f"Scout Mission [{run_id}] succeeded.")
            
            # Extract the brief for the Proposer
            run_detail = self.run_store.get_run(run_id)
            artifacts = run_detail.get("artifacts", {})
            brief_path = artifacts.get("mission_brief")
            
            if brief_path:
                content = (REPO_ROOT / brief_path).read_text(encoding="utf-8")
                logger.info("Triggering Proposer for the new signal...")
                await self.run_autonomous_mission("proposer", f"Transform this scout brief into a Mission Proposal:\n\n{content}")
            
        except Exception as e:
            logger.error(f"Failure in scheduled scout: {str(e)}")
            self.run_store.update_run(run_id, status="failed", error=str(e))

    async def scheduled_memory_ritual(self):
        prompt = "Review today's logs and update MEMORY.md with distilled insights."
        await self.run_autonomous_mission("orchestrator", prompt)

    async def scheduled_blocker_ritual(self):
        """Analyzes current blockers and triggers resolution missions."""
        logger.info("Executing Scheduled Blocker Ritual...")
        blockers = self.blocker_resolver.get_stale_blockers()
        
        if not blockers:
            logger.info("No active blockers detected in daily notes.")
            return

        for blocker in blockers:
            logger.info(f"Attempting to resolve blocker: {blocker['name']}")
            prompt = self.blocker_resolver.synthesize_resolution_prompt(blocker)
            # Route to research or orchestrator based on complexity
            await self.run_autonomous_mission("orchestrator", prompt)

    async def scheduled_gmail_ritual(self):
        """Scans Gmail for high-signal emails and generates intelligence briefs."""
        if not self.gmail_agent:
            logger.info("Gmail Agent not available, skipping Gmail ritual.")
            return

        logger.info("Executing Scheduled Gmail Ritual...")
        
        try:
            signals = self.gmail_agent.detect_signals(max_results=10)
            
            if not signals:
                logger.info("No high-signal emails detected.")
                return

            logger.info(f"Detected {len(signals)} high-signal emails.")
            
            for signal in signals:
                # Generate intelligence brief from email signal
                prompt = f"""
                Generate a scout brief from this email signal:
                
                Subject: {signal['subject']}
                From: {signal['sender']}
                Keywords: {', '.join(signal['keywords'])}
                Snippet: {signal['snippet']}
                
                Format the output as a standard scout brief with Signal, Source, Relevance, Action, and Confidence sections.
                """
                
                await self.run_autonomous_mission("scout", prompt)
                
        except Exception as e:
            logger.error(f"Failure in scheduled Gmail ritual: {str(e)}")

    async def start(self):
        # 0. Startup Life-Sync Check (Run once on start)
        self.scheduler.add_job(self.scheduled_life_sync_ritual, 'date', run_date=datetime.now())
        
        # 0.1 Startup Blocker Check (Run once on start)
        self.scheduler.add_job(self.scheduled_blocker_ritual, 'date', run_date=datetime.now())

        # 0.2 Startup Gmail Check (Run once on start)
        self.scheduler.add_job(self.scheduled_gmail_ritual, 'date', run_date=datetime.now())

        # 1. Scout Ritual (Every 4 hours)
        self.scheduler.add_job(self.scheduled_scout_ritual, 'interval', hours=4)

        # 2. Gmail Ritual (Every 2 hours)
        self.scheduler.add_job(self.scheduled_gmail_ritual, 'interval', hours=2)

        # 3. Life-Sync Ritual (Daily at 8:00 AM)
        self.scheduler.add_job(self.scheduled_life_sync_ritual, 'cron', hour=8, minute=0)
        
        # 3.1 Blocker Ritual (Daily at 9:00 AM)
        self.scheduler.add_job(self.scheduled_blocker_ritual, 'cron', hour=9, minute=0)

        # 4. Shutdown Ritual (Every night at 11:59 PM)
        self.scheduler.add_job(self.scheduled_memory_ritual, 'cron', hour=23, minute=59)

        self.scheduler.start()
        logger.info("Autonomous Orchestrator started. Schedules active.")

if __name__ == "__main__":
    async def main():
        orchestrator = AutonomousOrchestrator()
        await orchestrator.start()

        # Keep the process alive indefinitely
        while True:
            await asyncio.sleep(3600)

    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass
