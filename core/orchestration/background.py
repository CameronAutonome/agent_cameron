# MANDATE: This file accesses Gmail services and must adhere to mandates in gmail.md.
import asyncio
import logging
import sys
import os
import time
from datetime import datetime, timedelta
from pathlib import Path
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from typing import List, Dict, Any

# Ensure the current script's directory is in the system path for imports
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(REPO_ROOT))
sys.path.append(str(REPO_ROOT / "gmail"))

# Importing existing system components
from server.run_store import RunStore
from server.ollama_client import OllamaClient
from core.workflows.flexible import run_orchestrator_workflow, run_scout_workflow, run_proposer_workflow
from server.messenger import MessengerClient, MessengerError
from server.life_sync_engine import LifeSyncEngine
from server.shadow_swarm_engine import ShadowSwarmEngine
from server.blocker_resolution_engine import BlockerResolutionEngine
from .system_pulse import SystemPulse
from .strategic_auditor import StrategicAuditor
from .prioritization_engine import PrioritizationEngine
from .attention_model import AttentionModel
from .autonomy_gradient import AutonomyGradient, GradientLevel, GovernedAction
from .mission_governor import MissionGovernor
from server.health_ritual_engine import HealthRitualEngine

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(REPO_ROOT / "logs" / "system.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("AutonomousHeartbeat")

def notify_user_sync(message: str):
    """Wrapper for synchronous notification with encoding safety."""
    try:
        MessengerClient().send_message(message)
    except Exception as e:
        # Use a sanitized version of the error for logging to avoid recursive charmap errors
        err_msg = str(e).encode('ascii', 'ignore').decode('ascii')
        logger.error(f"Failed to notify user: {err_msg}")

        if "charmap" in err_msg.lower() or "encode" in err_msg.lower():
            try:
                sanitized = message.encode('ascii', 'ignore').decode('ascii')
                MessengerClient().send_message(sanitized)
            except:
                pass

class AutonomousOrchestrator:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.run_store = RunStore(REPO_ROOT)
        self.life_sync = LifeSyncEngine(REPO_ROOT)
        self.shadow_swarm = ShadowSwarmEngine(REPO_ROOT, self.run_store)
        self.blocker_resolver = BlockerResolutionEngine(REPO_ROOT)
        self.pulse_engine = SystemPulse(REPO_ROOT)
        self.auditor = StrategicAuditor(REPO_ROOT)
        self.prioritizer = PrioritizationEngine()
        self.attention_model = AttentionModel()
        self.gradient = AutonomyGradient()
        self.governor = MissionGovernor(self.run_store)
        self.health_engine = HealthRitualEngine(REPO_ROOT, self.run_store, self.ollama)
        # Using your default model from app.py logic
        self.ollama = OllamaClient(
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
            model=os.getenv("OLLAMA_MODEL", "gemma4:31b-cloud")
        )
        # Initialize Gmail agent (L5: Omniscient Integration)
        self.gmail_agent = None
        try:
            from gmail.gmail_agent import GmailAgent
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
                    from core.workflows.flexible import run_agentic_pivot_workflow
                    await asyncio.to_thread(run_agentic_pivot_workflow, REPO_ROOT, self.run_store, self.ollama, r_id, i_data)
                elif w_name == "optimization":
                    from core.workflows.optimization import run_optimization_workflow
                    await asyncio.to_thread(run_optimization_workflow, REPO_ROOT, self.run_store, self.ollama, r_id, i_data)
                elif w_name == "evolution":
                    from server.evolution_workflow import evolution_workflow
                    await evolution_workflow(REPO_ROOT, self.ollama, self.run_store)
                elif w_name == "prototype":
                    from core.workflows.prototype import run_prototype_workflow
                    await asyncio.to_thread(run_prototype_workflow, REPO_ROOT, self.run_store, self.ollama, r_id, i_data)
                elif w_name == "simulation":
                    from core.workflows.simulation import run_simulation_workflow
                    await asyncio.to_thread(run_simulation_workflow, REPO_ROOT, self.run_store, self.ollama, r_id, i_data)
                elif w_name == "recursive_loop":
                    from core.workflows.recursive_loop import run_recursive_intelligence_loop
                    await asyncio.to_thread(run_recursive_intelligence_loop, REPO_ROOT, self.run_store, self.ollama, r_id, i_data)
                elif w_name == "aspiration":
                    from core.workflows.aspiration import run_aspiration_workflow
                    await asyncio.to_thread(run_aspiration_workflow, REPO_ROOT, self.run_store, self.ollama, r_id, i_data)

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
                # Phase 4: Dependency Self-Healing
                await self.health_engine.run_dependency_healing(str(e))

        # 1. Main Run
        asyncio.create_task(_execute(workflow_name, run_id, final_inputs))

        # 2. Shadow Run
        if "parent_run_id" not in final_inputs:
            shadow_run_id = self.shadow_swarm.trigger_shadow_mission(workflow_name, final_inputs, run_id)
            if shadow_run_id:
                asyncio.create_task(_execute(workflow_name, shadow_run_id, final_inputs))

    async def execute_governed_action(self, action: GovernedAction):
        """Executes a mission according to the autonomy gradient."""
        logger.info(f"Executing Governed Action: {action.workflow} (Level: {action.level.name})")
        logger.info(f"Reasoning: {action.reasoning}")

        if action.level == GradientLevel.L4:
            # Fully Autonomous: Silent execution
            await self.run_autonomous_mission(action.workflow, action.prompt, action.evidence)

        elif action.level == GradientLevel.L3:
            # Semi-Autonomous: Execute and notify
            await self.run_autonomous_mission(action.workflow, action.prompt, action.evidence)
            notify_user_sync(f"⚙️ Autonomous Action: Triggered {action.workflow} to resolve a detected gap.")

        elif action.level == GradientLevel.L2:
            # Propose: Create a mission to draft a proposal
            await self.run_autonomous_mission("proposer",
                f"PROPOSAL REQUIRED: I have detected a strategic gap in {action.workflow}. \n"
                f"Details: {action.prompt}\nEvidence: {action.evidence}\n"
                f"Please draft a formal proposal for Odin's approval.")

        elif action.level == GradientLevel.L1:
            # Inform: Just log it
            logger.info(f"L1 Observation: {action.prompt}")
            self.run_store.append_log("system", f"Strategic Gap Observation: {action.prompt}")

    async def perform_pulse(self):
        """The core logic of the goal-directed heartbeat."""
        try:
            # Heartbeat Logging: Record the pulse start to a file for observability
            with open(REPO_ROOT / "logs" / "heartbeat.log", "a", encoding="utf-8") as f:
                f.write(f"{datetime.now().isoformat()} - Pulse Started\n")

            logger.info("Starting Cognitive Pulse execution...")

            # 1. Sense
            pulse = await self.pulse_engine.capture(
                gmail_agent=self.gmail_agent,
                startup_service=None # Avoid circular import, pass None or a factory
            )

            # 2. Audit
            gaps = self.auditor.analyze(pulse)

            # 3. Prioritize
            missions = self.prioritizer.rank(gaps)
            
            # Obsidian Logging: Record the results of this pulse
            from server.memory_manager import MemoryManager
            MemoryManager(REPO_ROOT).log_test_result(
                test_name=f"Cognitive Pulse: {len(missions)} Missions",
                objective="Perform autonomous system audit and prioritize strategic gaps.",
                result=f"Detected {len(gaps)} gaps, prioritized into {len(missions)} missions.",
                artifacts=[f"Missions: {', '.join([m.workflow for m in missions])}"]
            )

            # 4. Govern & Execute
            for mission in missions:
                # Safety: Deduplication and Cooldown
                if self.governor.is_duplicate(mission.workflow, mission.prompt):
                    logger.info(f"Skipping duplicate mission: {mission.workflow}")
                    continue
                if self.governor.check_cooldown(mission.workflow):
                    logger.info(f"Workflow {mission.workflow} is in cooldown. Skipping.")
                    continue

                # Determine the action level
                action = self.gradient.govern(mission)

                # Safety: Loop Breaker (Check if we've failed this gap too many times)
                if self.governor.should_downgrade_gradient(mission.gap_id):
                    logger.warning(f"Loop Breaker triggered for gap {mission.gap_id}. Downgrading to L2.")
                    action.level = GradientLevel.L2
                    action.reasoning += " (Loop Breaker: Repeated failure)"

                await self.execute_governed_action(action)

                # Mark as executed to start cooldown
                self.governor.record_execution(mission.workflow)

                # Small delay between missions to prevent congestion
                await asyncio.sleep(2)

            logger.info(f"Cognitive Pulse completed. Processed {len(missions)} strategic gaps.")

            with open(REPO_ROOT / "logs" / "heartbeat.log", "a", encoding="utf-8") as f:
                f.write(f"{datetime.now().isoformat()} - Pulse Completed. Missions: {len(missions)}\n")

            return len(missions)
        except Exception as e:
            logger.error(f"Error in cognitive pulse execution: {e}")
            with open(REPO_ROOT / "logs" / "heartbeat.log", "a", encoding="utf-8") as f:
                f.write(f"{datetime.now().isoformat()} - Pulse Failed: {e}\n")
            return 0

    async def cognitive_pulse(self):
        """The goal-directed heartbeat of the system with variable pulse."""
        while True:
            # 1. Perform the pulse logic
            processed_count = await self.perform_pulse()
            
            # 2. Capture the fresh pulse for the attention model
            # We skip Gmail/Health for speed in interval calculation
            snapshot = await self.pulse_engine.capture()
            
            # 3. Calculate dynamic interval
            interval = self.attention_model.calculate_interval(snapshot.data)
            
            # Pulse interval: Dynamic based on AttentionModel
            await asyncio.sleep(interval)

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
        prompt = "Review today's logs and update the core memory database with distilled insights."
        await self.run_autonomous_mission("orchestrator", prompt)

    async def scheduled_memory_vault_ritual(self):
        """Synchronizes and optimizes the long-term Sovereign Memory Vault."""
        logger.info("Executing Scheduled Memory Vault Ritual...")
        from server.memory_manager import MemoryManager
        memory_manager = MemoryManager(REPO_ROOT)
        
        # 1. Sync and Vectorize
        result = await asyncio.to_thread(memory_manager.run_automatic_memory_cycle)
        logger.info(f"Memory Vault Sync: {result}")
        
        # 2. Strategic Discovery (Graph)
        # We can trigger an orchestrator mission to find new relationships
        await self.run_autonomous_mission("orchestrator", "Analyze the knowledge graph and identify missing strategic relationships.")

    async def scheduled_aspiration_ritual(self):
        """Dream up new multi-step strategic projects autonomously."""
        logger.info("Executing Scheduled Aspiration Ritual...")
        await self.run_autonomous_mission("aspiration", "Synthesize a new long-term strategic mission.")

    async def scheduled_blocker_ritual(self):
        """Analyzes current blockers and generates advisory proposals for Odin."""
        logger.info("Executing Scheduled Blocker Ritual...")
        blockers = self.blocker_resolver.get_stale_blockers()

        if not blockers:
            logger.info("No active blockers detected.")
            return

        for blocker in blockers:
            logger.info(f"Analyzing blocker: {blocker['name']}")
            proposal_path = self.blocker_resolver.synthesize_resolution_proposal(blocker)
            if proposal_path:
                notify_user_sync(f"🚨 IMPORTANT BLOCKER DETECTED: {blocker['name']}\nProposal generated: {Path(proposal_path).name}")

    async def scheduled_gmail_ritual(self):
        """Scans Gmail for signals, cleans up the inbox, and notifies user of high-signal messages."""
        if not self.gmail_agent:
            logger.info("Gmail Agent not available, skipping Gmail ritual.")
            return

        logger.info("Executing Scheduled Gmail Ritual...")

        try:
            # 1. Cleanup & Organize
            await asyncio.to_thread(self.gmail_agent.cleanup_inbox)

            # 2. Signal Detection
            signals = await asyncio.to_thread(self.gmail_agent.detect_signals, 20)

            if not signals:
                logger.info("No high-signal emails detected.")
                return

            logger.info(f"Detected {len(signals)} high-signal emails.")

            for signal in signals:
                # MANDATE (gmail.md): Flag sensitive topics
                if signal.get('is_sensitive'):
                    logger.warning(f"⚠️ SENSITIVE EMAIL DETECTED: {signal['subject']} from {signal['sender']}")
                    notify_user_sync(f"⚠️ SENSITIVE EMAIL: {signal['subject']}\nPlease review in Gmail.")

                # 3. Notification (If highly critical)
                critical_keywords = ["urgent", "critical", "bella", "odin", "school"]
                is_critical = any(kw in signal['keywords'] for kw in critical_keywords)

                if is_critical:
                    notify_message = f"🚨 URGENT GMAIL SIGNAL:\nFrom: {signal['sender']}\nSubject: {signal['subject']}\nKeywords: {', '.join(signal['keywords'])}\nSnippet: {signal['snippet']}"
                    notify_user_sync(notify_message)

                    # Also send an internal "alert" email if configured (e.g., to Odin's primary)
                    # self.gmail_agent.send_email("primary@example.com", f"ALERT: {signal['subject']}", notify_message)

                # 4. Agentic Briefing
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

    async def scheduled_optimization_ritual(self):
        """Closed-loop recursive learning ritual: Detect -> Synthesize -> Validate -> Promote."""
        logger.info("Executing Scheduled Optimization Ritual...")
        from server.adaptive_optimizer import AdaptiveOptimizer
        optimizer = AdaptiveOptimizer(REPO_ROOT)

        result = optimizer.run_optimization_cycle()
        if result.get("status") == "completed":
            logger.info(f"Optimization opportunities detected. Triggering evolution workflow.")
            await self.run_autonomous_mission("evolution", "Execute the highest priority adaptive optimization.")
        else:
            logger.info(f"Optimization cycle: {result.get('reason', 'No action needed')}")

    async def scheduled_health_ritual(self):
        """High-frequency health check for system services with autonomous recovery."""
        logger.info("Executing Scheduled Health Ritual...")

        try:
            from server.startup_service import StartupService
            from server.restart_manager import RestartManager

            startup_service = StartupService(REPO_ROOT)
            restart_manager = RestartManager(REPO_ROOT)

            # 1. Self-Pruning (Phase 4)
            self.health_engine.run_self_pruning()

            # 2. Predictive Recovery (Phase 4)
            await self.health_engine.run_predictive_recovery()

            # 3. Standard Health Check
            health_status = await startup_service.check_system_health()

            if health_status.get("status") != "operational":
                logger.warning(f"System health degraded: {health_status['services']}")

                can_restart, reason = restart_manager.can_restart()
                if not can_restart:
                    logger.error(f"Recovery suppressed: {reason}")
                    notify_user_sync(f"🛑 RECOVERY LIMIT REACHED: {reason}\nSystem health is degraded. Manual intervention required.")
                    return

                # Attempt recovery via autostart.py (Phase 3 logic)
                logger.info("Triggering autonomous recovery sequence via autostart.py...")
                restart_manager.record_restart()

                # MANDATE: Log self-healing events
                self.run_store.append_log("system", f"SELF-HEALING EVENT: System degraded. Restarting services. Health: {health_status['services']}")

                # MANDATE: Notify Odin if > 3 healing events in 24 hours
                restarts_24h = [ts for ts in restart_manager._load_log() if time.time() - ts < 86400]
                if len(restarts_24h) > 3:
                    notify_user_sync(f"⚠️ STABILITY WARNING: {len(restarts_24h)} self-healing events in the last 24 hours. System may be unstable.")

                # Run autostart.py as a separate process to avoid blocking or circular issues
                process = await asyncio.create_subprocess_exec(
                    sys.executable, str(REPO_ROOT / "autostart.py"),
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                stdout, stderr = await process.communicate()

                if process.returncode == 0:
                    logger.info("Autonomous recovery successful.")
                else:
                    logger.error(f"Autonomous recovery failed with code {process.returncode}.")
                    if stderr:
                        logger.error(f"Recovery error: {stderr.decode()}")
            else:
                logger.info("System health: Operational.")

        except Exception as e:
            logger.error(f"Failure in scheduled health ritual: {str(e)}")

    async def start(self):
        # 0. Startup Health Check (Wait 30s for server stability)
        self.scheduler.add_job(self.scheduled_health_ritual, 'date', run_date=datetime.now() + timedelta(seconds=30))

        # 0.0 Recurring Health Check (Every 5 minutes)
        self.scheduler.add_job(self.scheduled_health_ritual, 'interval', minutes=5)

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

        # 4.1 Memory Vault Ritual (Every 12 hours)
        self.scheduler.add_job(self.scheduled_memory_vault_ritual, 'interval', hours=12)

        # 5. Optimization Ritual (Every 24 hours)
        self.scheduler.add_job(self.scheduled_optimization_ritual, 'interval', hours=24)

        # 6. Aspiration Ritual (Every 48 hours)
        self.scheduler.add_job(self.scheduled_aspiration_ritual, 'interval', hours=48)

        # Start the Goal-Directed Cognitive Pulse in the background
        asyncio.create_task(self.cognitive_pulse())

        logger.info("Autonomous Orchestrator started. Schedules active and Cognitive Pulse running.")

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
