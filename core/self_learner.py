# core/self_learner.py
"""
Simple but real Self-Learning System
"""

from dataclasses import dataclass
import time
import json
from pathlib import Path
from typing import Dict, List

from core.llm import llm


@dataclass
class Lesson:
    topic: str
    lesson: str
    outcome: str          # "good" or "bad"
    timestamp: float
    times_seen: int = 1


class SelfLearner:
    def __init__(self):
        self.lessons: Dict[str, Lesson] = {}
        self.lessons_file = Path("memory/lessons_learned.json")
        self._load_lessons()

    def _load_lessons(self):
        if self.lessons_file.exists():
            try:
                with open(self.lessons_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for item in data:
                        self.lessons[item['topic']] = Lesson(**item)
            except:
                pass

    def _save_lessons(self):
        try:
            data = [vars(lesson) for lesson in self.lessons.values()]
            with open(self.lessons_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except:
            pass

    async def record_lesson(self, topic: str, lesson: str, outcome: str = "good"):
        """Record what worked or what failed"""
        if topic in self.lessons:
            self.lessons[topic].times_seen += 1
            self.lessons[topic].lesson = lesson  # update with better version
        else:
            self.lessons[topic] = Lesson(
                topic=topic,
                lesson=lesson,
                outcome=outcome,
                timestamp=time.time()
            )
        
        self._save_lessons()
        print(f"🧠 Learned: {topic} ({outcome})")

    def get_relevant_lessons(self, topic: str) -> List[str]:
        """Retrieve applicable past lessons"""
        relevant = []
        for key, lesson in self.lessons.items():
            if key.lower() in topic.lower() or topic.lower() in key.lower():
                relevant.append(lesson.lesson)
        return relevant


# Global instance
self_learner = SelfLearner()
