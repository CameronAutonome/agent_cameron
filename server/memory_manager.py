import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional

class MemoryManager:
    """Autonomous memory management for daily notes and system state."""
    
    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        self.memory_dir = repo_root / "memory"
        self.memory_dir.mkdir(exist_ok=True)
        self.daily_notes_dir = self.memory_dir / "daily_notes"
        self.daily_notes_dir.mkdir(exist_ok=True)
        self.memory_file = self.memory_dir / "MEMORY.md"
        
    def create_daily_note(self, date: Optional[datetime] = None) -> str:
        """Create or update daily note automatically."""
        if date is None:
            date = datetime.now()
        
        date_str = date.strftime("%Y-%m-%d")
        note_file = self.daily_notes_dir / f"{date_str}.md"
        
        # Check if note already exists
        existing_content = ""
        if note_file.exists():
            with open(note_file, 'r', encoding='utf-8') as f:
                existing_content = f.read()
        
        # Generate daily note content
        note_content = self._generate_daily_note_content(date, existing_content)
        
        # Save daily note
        with open(note_file, 'w', encoding='utf-8') as f:
            f.write(note_content)
        
        return str(note_file)
        
    def _generate_daily_note_content(self, date: datetime, existing_content: str) -> str:
        """Generate daily note content based on system state."""
        date_str = date.strftime("%Y-%m-%d")
        
        # Extract existing sections
        existing_sections = self._parse_existing_sections(existing_content)
        
        # Generate new content
        new_content = f"""# Daily Note - {date_str}

## Done
{existing_sections.get('Done', '')}

## In-Progress
{existing_sections.get('In-Progress', '')}

## Decisions
{existing_sections.get('Decisions', '')}

## Blockers
{existing_sections.get('Blockers', '')}

## Lessons Learned
{existing_sections.get('Lessons Learned', '')}

## System State
- **Memory Manager:** Active and auto-updating
- **Performance Tracking:** Collecting metrics autonomously
- **Learning System:** Analyzing patterns and improving routing
- **Optimization Status:** Running adaptive cycles
- **SOUL.md Compliance:** Following startup rituals

## Autonomous Operations
- **Daily Note Creation:** Automated at {date.strftime('%H:%M:%S')}
- **Memory Consolidation:** Scanning for promotion opportunities
- **Performance Analysis:** Monitoring system metrics
- **Self-Improvement:** Learning from task execution patterns

---
*Note: This daily note was created automatically by the Memory Manager system.*
"""
        
        return new_content
        
    def _parse_existing_sections(self, content: str) -> Dict[str, str]:
        """Parse existing sections from daily note."""
        sections = {}
        current_section = None
        section_content = []
        
        for line in content.split('\n'):
            if line.startswith('## '):
                # Save previous section
                if current_section:
                    sections[current_section] = '\n'.join(section_content).strip()
                
                # Start new section
                current_section = line[3:].strip()
                section_content = []
            elif current_section:
                section_content.append(line)
        
        # Save last section
        if current_section:
            sections[current_section] = '\n'.join(section_content).strip()
        
        return sections
        
    def update_daily_note(self, section: str, content: str, date: Optional[datetime] = None) -> None:
        """Update specific section of daily note."""
        if date is None:
            date = datetime.now()
        
        date_str = date.strftime("%Y-%m-%d")
        note_file = self.daily_notes_dir / f"{date_str}.md"
        
        # Read existing content
        existing_content = ""
        if note_file.exists():
            with open(note_file, 'r', encoding='utf-8') as f:
                existing_content = f.read()
        
        # Update section
        updated_content = self._update_section_content(existing_content, section, content)
        
        # Save updated content
        with open(note_file, 'w', encoding='utf-8') as f:
            f.write(updated_content)
            
    def _update_section_content(self, content: str, section: str, new_content: str) -> str:
        """Update specific section in daily note content."""
        lines = content.split('\n')
        updated_lines = []
        in_target_section = False
        section_found = False
        
        for line in lines:
            if line.startswith('## '):
                current = line[3:].strip()
                if current == section:
                    in_target_section = True
                    section_found = True
                    updated_lines.append(line)
                    updated_lines.append(new_content)
                else:
                    in_target_section = False
                    updated_lines.append(line)
            elif not in_target_section:
                updated_lines.append(line)
        
        # If section was not found, add it to the end (before footer)
        if not section_found:
            # Find footer start
            footer_index = len(updated_lines)
            for i, line in enumerate(updated_lines):
                if line.startswith('---'):
                    footer_index = i
                    break
            
            new_section = [f"## {section}", new_content, ""]
            for i, val in enumerate(new_section):
                updated_lines.insert(footer_index + i, val)
        
        return '\n'.join(updated_lines)
        
    def consolidate_memory(self) -> List[str]:
        """Consolidate important insights from daily notes to long-term memory."""
        # Get recent daily notes (last 30 days)
        cutoff_date = datetime.now() - timedelta(days=30)
        recent_notes = []
        
        for note_file in self.daily_notes_dir.glob("*.md"):
            try:
                file_date = datetime.strptime(note_file.stem, "%Y-%m-%d")
                if file_date >= cutoff_date:
                    with open(note_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                        recent_notes.append((file_date, content))
            except:
                continue
        
        # Sort by date (newest first)
        recent_notes.sort(key=lambda x: x[0], reverse=True)
        
        # Extract consolidation candidates
        consolidation_candidates = []
        for date, content in recent_notes:
            sections = self._parse_existing_sections(content)
            
            # Look for important decisions and lessons
            if sections.get('Decisions'):
                consolidation_candidates.append({
                    'type': 'decision',
                    'date': date,
                    'content': sections['Decisions'].strip()
                })
            
            if sections.get('Lessons Learned'):
                consolidation_candidates.append({
                    'type': 'lesson',
                    'date': date,
                    'content': sections['Lessons Learned'].strip()
                })
        
        # Update MEMORY.md with consolidated insights
        self._update_memory_file(consolidation_candidates)
        
        return [f"Consolidated {c['type']}: {c['date'].strftime('%Y-%m-%d')}" for c in consolidation_candidates]
        
    def _update_memory_file(self, consolidation_candidates: List[Dict[str, Any]]) -> None:
        """Update MEMORY.md with consolidated insights."""
        # Read existing MEMORY.md
        existing_memory = ""
        if self.memory_file.exists():
            with open(self.memory_file, 'r', encoding='utf-8') as f:
                existing_memory = f.read()
        
        # Find insertion point (before ## Next Steps)
        lines = existing_memory.split('\n')
        insertion_point = len(lines)
        
        for i, line in enumerate(lines):
            if line.startswith('## Next Steps'):
                insertion_point = i
                break
        
        # Generate consolidation content
        consolidation_content = []
        for candidate in consolidation_candidates:
            date_str = candidate['date'].strftime('%Y-%m-%d')
            content = candidate['content'].strip()
            
            if candidate['type'] == 'decision':
                consolidation_content.append(f"**Decision ({date_str}):** {content}")
            elif candidate['type'] == 'lesson':
                consolidation_content.append(f"**Lesson ({date_str}):** {content}")
        
        # Insert into MEMORY.md
        if consolidation_content:
            lines.insert(insertion_point, "")
            lines.insert(insertion_point + 1, "## Recent Consolidations")
            lines.insert(insertion_point + 2, "")
            
            for line in consolidation_content:
                lines.insert(insertion_point + 3, f"- {line}")
                insertion_point += 1
        
        # Save updated MEMORY.md
        updated_memory = '\n'.join(lines)
        with open(self.memory_file, 'w', encoding='utf-8') as f:
            f.write(updated_memory)
            
    def auto_update_system_state(self) -> None:
        """Automatically update system state in daily note."""
        today = datetime.now()
        
        # Get system metrics (would integrate with performance tracker)
        system_state = self._collect_system_state()
        
        # Update daily note with system state
        state_content = f"""- **Performance Metrics:** {system_state.get('performance_metrics', 'N/A')}
- **Learning Status:** {system_state.get('learning_status', 'N/A')}
- **Optimization Cycles:** {system_state.get('optimization_cycles', 'N/A')}
- **Routing Accuracy:** {system_state.get('routing_accuracy', 'N/A')}
- **Memory Operations:** {system_state.get('memory_operations', 'N/A')}
"""
        
        self.update_daily_note("System State", state_content, today)
        
    def _collect_system_state(self) -> Dict[str, str]:
        """Collect current system state information."""
        state = {}
        
        # Check performance metrics file
        performance_file = self.repo_root / "server" / "performance_metrics.json"
        if performance_file.exists():
            try:
                with open(performance_file, 'r') as f:
                    metrics = json.load(f)
                    routing_metrics = metrics.get("routing_accuracy", {})
                    total_tasks = routing_metrics.get("total_tasks", 0)
                    successful_routes = routing_metrics.get("successful_routes", 0)
                    
                    if total_tasks > 0:
                        accuracy = (successful_routes / total_tasks) * 100
                        state["routing_accuracy"] = f"{accuracy:.1f}%"
                    else:
                        state["routing_accuracy"] = "No data"
                        
                    state["performance_metrics"] = f"Collected {total_tasks} task metrics"
            except:
                state["performance_metrics"] = "Error reading metrics"
        else:
            state["performance_metrics"] = "No metrics file"
        
        # Check learning system file
        learning_file = self.repo_root / "server" / "learning_patterns.json"
        if learning_file.exists():
            try:
                with open(learning_file, 'r') as f:
                    patterns = json.load(f)
                    rules_count = len(patterns.get("routing_rules", {}))
                    state["learning_status"] = f"Active with {rules_count} routing rules"
            except:
                state["learning_status"] = "Error reading patterns"
        else:
            state["learning_status"] = "No patterns file"
        
        # Check optimization file
        optimization_file = self.repo_root / "server" / "optimization_history.json"
        if optimization_file.exists():
            try:
                with open(optimization_file, 'r') as f:
                    history = json.load(f)
                    opt_count = history.get("optimization_count", 0)
                    state["optimization_cycles"] = f"Completed {opt_count} cycles"
            except:
                state["optimization_cycles"] = "Error reading history"
        else:
            state["optimization_cycles"] = "No optimization history"
        
        # Memory operations
        state["memory_operations"] = f"Auto-managing {len(list(self.daily_notes_dir.glob('*.md')))} daily notes"
        
        return state
        
    def get_memory_summary(self) -> Dict[str, Any]:
        """Get summary of memory management status."""
        daily_notes = list(self.daily_notes_dir.glob("*.md"))
        
        summary = {
            "total_daily_notes": len(daily_notes),
            "memory_file_exists": self.memory_file.exists(),
            "last_consolidation": None,
            "auto_updates_enabled": True
        }
        
        # Get last consolidation date
        if self.memory_file.exists():
            try:
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if "## Recent Consolidations" in content:
                        # Find last consolidation date
                        lines = content.split('\n')
                        for line in reversed(lines):
                            if line.startswith('**Lesson (') or line.startswith('**Decision ('):
                                date_str = line.split('(')[1].split(')')[0]
                                summary["last_consolidation"] = date_str
                                break
            except:
                pass
        
        return summary
        
    def run_automatic_memory_cycle(self) -> Dict[str, Any]:
        """Run complete automatic memory management cycle."""
        results = {
            "daily_note_created": False,
            "memory_consolidated": False,
            "system_state_updated": False,
            "errors": []
        }
        
        try:
            # Create/update daily note
            note_path = self.create_daily_note()
            results["daily_note_created"] = True
            results["daily_note_path"] = str(note_path)
            
            # Update system state
            self.auto_update_system_state()
            results["system_state_updated"] = True
            
            # Consolidate memory (run daily)
            today = datetime.now()
            if today.hour == 0:  # Run at midnight
                consolidations = self.consolidate_memory()
                results["memory_consolidated"] = True
                results["consolidations"] = consolidations
                
        except Exception as e:
            results["errors"].append(f"Memory cycle error: {e}")
        
        return results
