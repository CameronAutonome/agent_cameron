import json
import os
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional
from server.database import init_db, CoreMemory

class MemoryManager:
    """Autonomous memory management for Obsidian daily notes and system state."""

    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        self.memory_dir = repo_root / "memory"
        self.obsidian_dir = self.memory_dir / "Obsidian"
        self.daily_notes_dir = self.obsidian_dir / "06 - Daily Notes"
        self.decisions_dir = self.obsidian_dir / "03 - Decisions"
        self.lessons_dir = self.obsidian_dir / "04 - Lessons Learned"
        self.tests_dir = self.obsidian_dir / "05 - Tests & Experiments"
        self.roadmap_dir = self.obsidian_dir / "08 - Goals & Roadmap"

        # Ensure directories exist
        for d in [self.daily_notes_dir, self.decisions_dir, self.lessons_dir, self.tests_dir, self.roadmap_dir]:
            d.mkdir(parents=True, exist_ok=True)

        self.index_dir = self.obsidian_dir / "07 - Resources" / "Index"
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.memory_file = self.obsidian_dir / "Design.md"

        # Index management
        self.index_file = repo_root / "memory" / "index.json"
        self.index = self._load_index()

        # Phase 3: Sovereign Memory Vault
        from storage.vector_db import VectorStore
        from core.memory.knowledge_graph import KnowledgeGraph
        self.vector_store = VectorStore(self.memory_dir / "vector_store.json")
        self.knowledge_graph = KnowledgeGraph(self.memory_dir / "knowledge_graph.json")

    def _load_index(self) -> Dict[str, Any]:
        if self.index_file.exists():
            try:
                with open(self.index_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return {}

    def _save_index(self):
        with open(self.index_file, 'w') as f:
            json.dump(self.index, f, indent=2)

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

    def log_decision(self, title: str, context: str, alternatives: List[str], final_decision: str):
        """Logs a strategic decision to the Obsidian folder."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        filename = f"DECISION_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        content = f"""# Strategic Decision: {title}
**Date:** {timestamp}
**Status:** Decided

## Context
{context}

## Alternatives Considered
{chr(10).join([f"- {a}" for a in alternatives])}

## Final Decision
**{final_decision}**

## Impact Assessment
- **Sovereign Goals:** Aligned with Level 8 Optimization.
- **Complexity:** Minimal architectural debt introduced.
"""
        (self.decisions_dir / filename).write_text(content, encoding='utf-8')
        # Also update daily note
        self.update_daily_note("Decisions", f"- [[{filename[:-3]}|{title}]]", datetime.now())

    def log_test_result(self, test_name: str, objective: str, result: str, artifacts: List[str]):
        """Logs a test or experiment result to Obsidian."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        filename = f"TEST_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        content = f"""# Test Result: {test_name}
**Date:** {timestamp}
**Objective:** {objective}

## Outcome
{result}

## Artifacts
{chr(10).join([f"- {a}" for a in artifacts])}

---
*Verified by Cameron Autonomous Testing Engine*
"""
        (self.tests_dir / filename).write_text(content, encoding='utf-8')
        # Also update daily note
        self.update_daily_note("Done", f"- Executed test: [[{filename[:-3]}|{test_name}]]", datetime.now())

    def update_roadmap(self, milestone: str, status: str):
        """Updates the long-term roadmap in Obsidian."""
        roadmap_file = self.roadmap_dir / "ROADMAP.md"
        timestamp = datetime.now().strftime("%Y-%m-%d")

        if not roadmap_file.exists():
            roadmap_file.write_text("# Cameron Strategic Roadmap\n\n", encoding='utf-8')

        with open(roadmap_file, 'a', encoding='utf-8') as f:
            f.write(f"- [{timestamp}] **{milestone}** -> {status}\n")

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

    def update_topic_index(self, topic: str, content: str) -> str:
        """
        Updates (Tier 2) Associative Memory.
        Organizes content by topic to prevent information decay.
        """
        topic_slug = re.sub(r'[^\w\s-]', '', topic).strip().lower().replace(' ', '_')
        index_file = self.index_dir / f"{topic_slug}.md"

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

        if not index_file.exists():
            header = f"# Index: {topic.title()}\n\n*Initial creation: {timestamp}*\n\n"
            index_file.write_text(header, encoding='utf-8')

        with open(index_file, 'a', encoding='utf-8') as f:
            f.write(f"\n## Entry ({timestamp})\n{content}\n")

        return str(index_file)

    def run_retroactive_indexing(self, days: int = 30):
        """Scans recent daily notes to seed the initial Topic Index files."""
        cutoff = datetime.now() - timedelta(days=days)
        for note_file in self.daily_notes_dir.glob("*.md"):
            file_date = datetime.strptime(note_file.stem, "%Y-%m-%d")
            if file_date >= cutoff:
                try:
                    with open(note_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                        sections = self._parse_existing_sections(content)

                        # Define keyword mapping for auto-indexing
                        topic_map = {
                            "gmail": "gmail_recovery",
                            "restart": "deployment_logic",
                            "deployment": "deployment_logic",
                            "bella": "bella_school"
                        }

                        for sec_name, sec_content in sections.items():
                            for keyword, topic in topic_map.items():
                                if keyword in sec_content.lower() or keyword in sec_name.lower():
                                    self.update_topic_index(topic, f"Retroactive Index from {note_file.stem} ({sec_name}):\n{sec_content}")
                except Exception:
                    continue

    def distill_index_to_core(self, topic: str) -> bool:
        """
        Promotes (Tier 2) Associative Memory to (Tier 3) Distilled Core.
        Scans a topic index for 'Patterns' or 'Finalized' tags to update the database.
        """
        topic_slug = re.sub(r'[^\w\s-]', '', topic).strip().lower().replace(' ', '_')
        index_file = self.index_dir / f"{topic_slug}.md"

        if not index_file.exists():
            return False

        content = index_file.read_text(encoding='utf-8')

        # Look for content marked for promotion (e.g., under a ## Protocol or ## Finalized header)
        match = re.search(r"## (?:Protocol|Finalized|Immutable Truths)\n(.*?)(?=\n##|$)", content, re.S)
        if match:
            distilled_insight = match.group(1).strip()
            self._update_core_memory([{
                'type': 'architectural_shift',
                'content': f"[{topic.title()}] {distilled_insight}"
            }])
            return True

        return False

    def consolidate_memory(self) -> List[str]:
        """Consolidate important insights from daily notes to long-term memory in DB."""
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

        recent_notes.sort(key=lambda x: x[0], reverse=True)

        consolidation_candidates = []
        for date, content in recent_notes:
            sections = self._parse_existing_sections(content)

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

        self._update_core_memory(consolidation_candidates)

        return [f"Consolidated {c['type']}: {c['date'].strftime('%Y-%m-%d') if 'date' in c else 'N/A'}" for c in consolidation_candidates]

    def _update_core_memory(self, candidates: List[Dict[str, Any]]) -> None:
        """Update CoreMemory table in database."""
        from server.database import init_db, CoreMemory, atomic_session
        db_path = self.repo_root / "server" / "cameron.db"
        Session = init_db(db_path)

        try:
            with atomic_session(Session) as session:
                for c in candidates:
                    memory = CoreMemory(
                        topic=c.get('topic', 'General'),
                        content=c['content'],
                        memory_type=c['type'],
                        confidence=100
                    )
                    session.add(memory)
        except Exception as e:
            print(f"Error updating core memory: {e}")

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

        if not section_found:
            footer_index = len(updated_lines)
            for i, line in enumerate(updated_lines):
                if line.startswith('---'):
                    footer_index = i
                    break

            new_section = [f"## {section}", new_content, ""]
            for i, val in enumerate(new_section):
                updated_lines.insert(footer_index + i, val)

        return '\n'.join(updated_lines)

    def auto_update_system_state(self) -> None:
        """Automatically update system state in daily note."""
        today = datetime.now()

        system_state = self._collect_system_state()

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

        state["memory_operations"] = f"Auto-managing {len(list(self.daily_notes_dir.glob('*.md')))} daily notes"

        return state

    def get_memory_summary(self) -> Dict[str, Any]:
        """Get summary of memory management status."""
        daily_notes = list(self.daily_notes_dir.glob("*.md"))

        summary = {
            "total_daily_notes": len(daily_notes),
            "db_memory_active": True,
            "last_consolidation": None,
            "auto_updates_enabled": True
        }

        # Get last consolidation date from DB
        try:
            from server.database import init_db, CoreMemory
            db_path = self.repo_root / "server" / "cameron.db"
            Session = init_db(db_path)
            session = Session()
            last_mem = session.query(CoreMemory).order_by(CoreMemory.created_at.desc()).first()
            if last_mem:
                summary["last_consolidation"] = last_mem.created_at.strftime("%Y-%m-%d")
            session.close()
        except Exception:
            pass

        return summary

    def run_automatic_memory_cycle(self) -> Dict[str, Any]:
        """Run complete automatic memory management cycle."""
        results = {
            "daily_note_created": False,
            "memory_consolidated": False,
            "system_state_updated": False,
            "vector_sync_completed": False,
            "errors": []
        }

        try:
            note_path = self.create_daily_note()
            results["daily_note_created"] = True
            results["daily_note_path"] = str(note_path)

            self.auto_update_system_state()
            results["system_state_updated"] = True

            # Sync to Vector Store
            self.sync_notes_to_vector_vault()
            results["vector_sync_completed"] = True

            today = datetime.now()
            if today.hour == 0:
                consolidations = self.consolidate_memory()
                results["memory_consolidated"] = True
                results["consolidations"] = consolidations

        except Exception as e:
            results["errors"].append(f"Memory cycle error: {e}")

        return results

    def sync_notes_to_vector_vault(self):
        """Vectorizes and indexes memory entries using differential sync."""
        from server.ollama_client import OllamaClient
        ollama = OllamaClient()

        # 1. Get last sync timestamp from index
        last_sync = self.index.get("last_vector_sync", 0)
        current_sync_time = datetime.now().timestamp()

        processed_count = 0

        # 2. Sync Daily Notes
        for note_file in self.daily_notes_dir.glob("*.md"):
            # Only process if modified since last sync
            if note_file.stat().st_mtime > last_sync:
                content = note_file.read_text(encoding='utf-8')
                sections = self._parse_existing_sections(content)
                for sec_name, sec_content in sections.items():
                    if not sec_content: continue

                    text_to_vectorize = f"[{note_file.stem}] {sec_name}: {sec_content}"
                    vector = ollama.embeddings(text_to_vectorize)
                    if vector:
                        # Unique ID based on file and section to allow updates
                        sync_id = f"{note_file.stem}:{sec_name}"
                        self.vector_store.upsert(text_to_vectorize, vector, {
                            "sync_id": sync_id,
                            "source": "daily_note",
                            "date": note_file.stem,
                            "section": sec_name
                        })
                        processed_count += 1

        # 3. Update last sync timestamp in index
        self.index["last_vector_sync"] = current_sync_time
        self._save_index()

        # 4. Sync Knowledge Graph (Self-Discovery) - Keeps existing static seeding
        self.knowledge_graph.add_node("cameron", "System", {"description": "Sovereign Intelligence"})
        self.knowledge_graph.add_node("odin", "User", {"description": "Primary Strategic Partner"})
        self.knowledge_graph.add_edge("cameron", "odin", "SERVES")

        return processed_count