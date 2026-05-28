import os
import sys
import time
import asyncio
from pathlib import Path
from dotenv import load_dotenv

# Add server directory to path
sys.path.append(str(Path(__file__).parent))

from agents_registry import get_agent
from ollama_client import OllamaClient
from server.run_store import RunStore
from server.flexible_workflows import run_orchestrator_workflow

# Load environment variables
load_dotenv()

REPO_ROOT = Path(__file__).resolve().parent.parent
AGENTS_DIR = os.getenv("AGENTS_DIR", "agents")
RUNS_DIR = os.getenv("RUNS_DIR", "runs")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma4:31b-cloud")

class StartupService:
    """Service responsible for automatic system startup and SOUL.md ritual execution."""
    
    def __init__(self, repo_root: Path = None):
        self.repo_root = repo_root or REPO_ROOT
        self.run_store = RunStore(self.repo_root / RUNS_DIR)
        self.ollama = OllamaClient(OLLAMA_BASE_URL, OLLAMA_MODEL)
        
    async def execute_startup_rituals(self):
        """Execute SOUL.md startup rituals automatically."""
        print("🚀 Starting Cameron System Startup Rituals...")
        
        try:
            # Create startup run
            run_data = self.run_store.create_run(
                "orchestrator", 
                {"prompt": "Execute SOUL.md startup rituals and system initialization", "constraints": "Automatic system startup"}
            )
            run_id = run_data["id"]
            
            # Load orchestrator agent
            orchestrator_instruction = get_agent(self.repo_root, "orchestrator")
            
            # Generate startup execution
            startup_prompt = """Execute SOUL.md startup rituals and system initialization:

Follow Orchestrator agent instructions exactly. Read SOUL.md and reasoning.md, then execute startup procedures. Monitor system status and update memory autonomously. POLICY: Zero permission asking for memory updates.

Startup Tasks:
1. Read SOUL.md and extract operational blueprint
2. Read reasoning.md and extract epistemic standards
3. Execute startup rituals as specified in SOUL.md
4. Apply reasoning standards from reasoning.md
5. Check system health and service status
6. Update daily notes with system state
7. Report system readiness status

Generate ONLY formatted startup execution report."""
            
            self.run_store.append_log(run_id, "Executing SOUL.md startup rituals")
            
            # Execute orchestrator for startup
            orchestrator_response = self.ollama.generate(
                orchestrator_instruction, 
                startup_prompt, 
                temperature=0.2
            )
            
            self.run_store.append_log(run_id, "Generated startup execution plan")
            
            # Save startup report
            startup_path = self.run_store.write_artifact_text(run_id, "startup_report.md", orchestrator_response)
            
            self.run_store.update_run(
                run_id,
                status="succeeded",
                artifacts={"startup_report": startup_path},
            )
            
            print("✅ SOUL.md startup rituals completed successfully")
            print(f"📋 Startup report saved: {startup_path}")
            
        except Exception as e:
            print(f"❌ Startup ritual execution failed: {e}")
            
    async def check_system_health(self):
        """Check health of system services."""
        print("🔧 Checking system health...")
        
        health_status = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "services": {},
            "status": "operational"
        }
        
        # Check backend service (could be expanded)
        try:
            import httpx
            response = httpx.get("http://localhost:8000/api/agents", timeout=5.0)
            if response.status_code == 200:
                health_status["services"]["backend"] = "running"
            else:
                health_status["services"]["backend"] = "degraded"
        except:
            health_status["services"]["backend"] = "unknown"
            health_status["status"] = "degraded"
            
        # Check frontend service (could be expanded)
        try:
            response = httpx.get("http://localhost:5173", timeout=5.0)
            if response.status_code == 200:
                health_status["services"]["frontend"] = "running"
            else:
                health_status["services"]["frontend"] = "degraded"
        except:
            health_status["services"]["frontend"] = "unknown"
            health_status["status"] = "degraded"
            
        print(f"📊 System Health: {health_status['status']}")
        return health_status
        
    async def run_startup_sequence(self):
        """Execute complete startup sequence with full autonomy."""
        print("🎯 Cameron System Initializing...")
        
        # Step 1: Execute SOUL.md startup rituals
        await self.execute_startup_rituals()
        
        # Step 2: Initialize autonomous systems
        await self._initialize_autonomous_systems()
        
        # Step 3: Check system health
        health_status = await self.check_system_health()
        
        # Step 4: Start background autonomous processes
        await self._start_autonomous_processes()
        
        # Step 5: Report system readiness
        print("🚀 Cameron System Ready")
        print(f"📋 Services: {health_status['services']}")
        print("📝 Autonomous operations enabled")
        print("💡 System is now fully operational")
        
    async def _initialize_autonomous_systems(self):
        """Initialize all autonomous systems."""
        print("🔧 Initializing autonomous systems...")
        
        try:
            # Initialize memory manager
            from memory_manager import MemoryManager
            memory_manager = MemoryManager(self.repo_root)
            
            # Create today's daily note
            memory_manager.create_daily_note()
            print("📝 Memory manager initialized")
            
            # Initialize performance tracking
            from performance_tracker import PerformanceTracker
            tracker = PerformanceTracker(self.repo_root)
            print("📊 Performance tracker initialized")
            
            # Initialize learning system
            from learning_system import LearningSystem
            learning_system = LearningSystem(self.repo_root)
            print("🧠 Learning system initialized")
            
            # Initialize adaptive optimizer
            from adaptive_optimizer import AdaptiveOptimizer
            optimizer = AdaptiveOptimizer(self.repo_root)
            print("⚡ Adaptive optimizer initialized")
            
        except ImportError as e:
            print(f"⚠️ Failed to initialize autonomous system: {e}")
            
    async def _start_autonomous_processes(self):
        """Start background autonomous processes."""
        print("🔄 Starting background autonomous processes...")
        
        try:
            # Start autonomous scheduler
            import asyncio
            from autonomous_scheduler import AutonomousScheduler
            
            # Create scheduler task
            scheduler = AutonomousScheduler(self.repo_root)
            scheduler_task = asyncio.create_task(scheduler.start_scheduler())
            
            print("📅 Autonomous scheduler started")
            
            # Schedule initial autonomous tasks
            await self._schedule_initial_tasks()
            
        except ImportError as e:
            print(f"⚠️ Failed to start autonomous processes: {e}")
            
    async def _schedule_initial_tasks(self):
        """Schedule initial autonomous tasks."""
        try:
            from autonomous_scheduler import AutonomousScheduler
            from memory_manager import MemoryManager
            
            scheduler = AutonomousScheduler(self.repo_root)
            memory_manager = MemoryManager(self.repo_root)
            
            # Schedule daily memory management
            scheduler.schedule_task(
                "Daily Memory Management",
                "memory_management",
                data={"auto_create": True}
            )
            
            # Schedule performance optimization
            scheduler.schedule_task(
                "Performance Optimization",
                "performance_optimization"
            )
            
            # Schedule system health checks
            scheduler.schedule_task(
                "System Health Monitor",
                "health_check"
            )
            
            print("📋 Initial autonomous tasks scheduled")
            
        except ImportError as e:
            print(f"⚠️ Failed to schedule initial tasks: {e}")

async def main():
    """Main startup service entry point."""
    startup_service = StartupService()
    
    try:
        await startup_service.run_startup_sequence()
    except KeyboardInterrupt:
        print("\n🛑 Startup service interrupted by user")
    except Exception as e:
        print(f"💥 Startup service failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
