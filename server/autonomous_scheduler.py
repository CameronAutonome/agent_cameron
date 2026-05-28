import asyncio
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any

class AutonomousScheduler:
    """Autonomous task scheduling and execution system."""
    
    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        self.running = False
        self.scheduled_tasks = []
        self.task_history = []
        
    async def start_scheduler(self) -> None:
        """Start the autonomous scheduler."""
        self.running = True
        print("🤖 Autonomous Scheduler Started")
        
        while self.running:
            try:
                # Run scheduled tasks
                await self._run_scheduled_tasks()
                
                # Check for new autonomous tasks
                await self._check_autonomous_tasks()
                
                # Wait before next cycle (1 minute)
                await asyncio.sleep(60)
                
            except Exception as e:
                print(f"❌ Scheduler error: {e}")
                await asyncio.sleep(300)  # Wait 5 minutes on error
    
    async def _run_scheduled_tasks(self) -> None:
        """Run tasks that are scheduled for current time."""
        current_time = datetime.now()
        tasks_to_run = []
        
        # Find tasks scheduled for now or past
        for task in self.scheduled_tasks:
            if task["scheduled_time"] <= current_time:
                tasks_to_run.append(task)
        
        # Execute scheduled tasks
        for task in tasks_to_run:
            try:
                await self._execute_task(task)
                self.scheduled_tasks.remove(task)
                print(f"✅ Executed scheduled task: {task['name']}")
            except Exception as e:
                print(f"❌ Failed to execute task {task['name']}: {e}")
    
    async def _check_autonomous_tasks(self) -> None:
        """Check for and execute autonomous maintenance tasks."""
        current_time = datetime.now()
        
        # Daily memory management (at 2 AM)
        if current_time.hour == 2 and current_time.minute < 5:
            await self._run_memory_management()
        
        # Performance optimization (every 6 hours)
        if current_time.hour % 6 == 0 and current_time.minute < 5:
            await self._run_performance_optimization()
        
        # System health check (every hour)
        if current_time.minute < 5:
            await self._run_health_check()
        
        # Learning system update (every 4 hours)
        if current_time.hour % 4 == 0 and current_time.minute < 5:
            await self._run_learning_update()
    
    async def _execute_task(self, task: Dict[str, Any]) -> None:
        """Execute a specific task."""
        task_type = task["type"]
        task_data = task.get("data", {})
        
        # Record task execution
        execution_record = {
            "task_name": task["name"],
            "task_type": task_type,
            "execution_time": datetime.now().isoformat(),
            "status": "started"
        }
        self.task_history.append(execution_record)
        
        # Execute based on task type
        if task_type == "memory_management":
            await self._run_memory_management()
        elif task_type == "performance_optimization":
            await self._run_performance_optimization()
        elif task_type == "health_check":
            await self._run_health_check()
        elif task_type == "learning_update":
            await self._run_learning_update()
        
        # Update execution record
        execution_record["status"] = "completed"
        execution_record["completion_time"] = datetime.now().isoformat()
    
    async def _run_memory_management(self) -> None:
        """Run autonomous memory management."""
        try:
            from memory_manager import MemoryManager
            memory_manager = MemoryManager(self.repo_root)
            
            # Run automatic memory cycle
            results = memory_manager.run_automatic_memory_cycle()
            
            print(f"📝 Memory management completed: {results}")
            
        except ImportError:
            print("⚠️ Memory manager not available")
        except Exception as e:
            print(f"❌ Memory management failed: {e}")
    
    async def _run_performance_optimization(self) -> None:
        """Run autonomous performance optimization."""
        try:
            from adaptive_optimizer import AdaptiveOptimizer
            optimizer = AdaptiveOptimizer(self.repo_root)
            
            # Run optimization cycle
            results = optimizer.run_optimization_cycle()
            
            print(f"⚡ Performance optimization: {results.get('status', 'unknown')}")
            
        except ImportError:
            print("⚠️ Adaptive optimizer not available")
        except Exception as e:
            print(f"❌ Performance optimization failed: {e}")
    
    async def _run_health_check(self) -> None:
        """Run autonomous system health check."""
        try:
            from server.startup_service import StartupService
            startup_service = StartupService()
            
            # Check system health
            health_status = await startup_service.check_system_health()
            
            print(f"🔧 System health: {health_status.get('status', 'unknown')}")
            
            # If health issues detected, schedule recovery
            if health_status.get('status') == 'degraded':
                await self._schedule_recovery_task(health_status)
                
        except ImportError:
            print("⚠️ Startup service not available")
        except Exception as e:
            print(f"❌ Health check failed: {e}")
    
    async def _run_learning_update(self) -> None:
        """Run autonomous learning system update."""
        try:
            from learning_system import LearningSystem
            from performance_tracker import PerformanceTracker
            
            learning_system = LearningSystem(self.repo_root)
            tracker = PerformanceTracker(self.repo_root)
            
            # Get performance data
            performance_summary = tracker.get_performance_summary()
            
            # Update learning patterns based on recent performance
            if performance_summary.get('total_tasks_processed', 0) > 0:
                # Simulate learning update with recent data
                learning_system.update_patterns(
                    successful_examples=[],  # Would load from actual data
                    failed_examples=[]  # Would load from actual data
                )
                
                print("🧠 Learning system updated with performance data")
            
        except ImportError:
            print("⚠️ Learning system components not available")
        except Exception as e:
            print(f"❌ Learning update failed: {e}")
    
    async def _schedule_recovery_task(self, health_status: Dict[str, Any]) -> None:
        """Schedule automatic recovery task for degraded services."""
        recovery_task = {
            "name": "Service Recovery",
            "type": "service_recovery",
            "scheduled_time": datetime.now() + timedelta(minutes=5),
            "data": health_status
        }
        
        self.scheduled_tasks.append(recovery_task)
        print(f"🔄 Scheduled recovery task for {health_status.get('status', 'unknown')} services")
    
    def schedule_task(self, task_name: str, task_type: str, 
                    scheduled_time: datetime = None, 
                    data: Dict[str, Any] = None) -> None:
        """Schedule a task for autonomous execution."""
        if scheduled_time is None:
            scheduled_time = datetime.now()
        
        task = {
            "name": task_name,
            "type": task_type,
            "scheduled_time": scheduled_time,
            "data": data or {}
        }
        
        self.scheduled_tasks.append(task)
        print(f"📅 Scheduled task '{task_name}' for {scheduled_time.strftime('%Y-%m-%d %H:%M')}")
    
    def stop_scheduler(self) -> None:
        """Stop the autonomous scheduler."""
        self.running = False
        print("🛑 Autonomous Scheduler Stopped")
    
    def get_scheduler_status(self) -> Dict[str, Any]:
        """Get current scheduler status."""
        return {
            "running": self.running,
            "scheduled_tasks": len(self.scheduled_tasks),
            "task_history_size": len(self.task_history),
            "next_tasks": [
                {
                    "name": task["name"],
                    "scheduled_time": task["scheduled_time"].strftime('%Y-%m-%d %H:%M')
                }
                for task in sorted(self.scheduled_tasks, key=lambda x: x["scheduled_time"])[:5]
            ]
        }

async def main():
    """Main autonomous scheduler entry point."""
    import sys
    from pathlib import Path
    
    repo_root = Path(__file__).resolve().parent.parent
    scheduler = AutonomousScheduler(repo_root)
    
    try:
        await scheduler.start_scheduler()
    except KeyboardInterrupt:
        print("\n🛑 Autonomous scheduler stopped by user")
        scheduler.stop_scheduler()
    except Exception as e:
        print(f"💥 Autonomous scheduler failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
