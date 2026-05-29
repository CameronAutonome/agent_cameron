import logging
from datetime import datetime, time
from typing import Dict, Any

logger = logging.getLogger("AttentionModel")

class AttentionModel:
    """
    Drives the 'Variable Pulse' of the system.
    Adjusts the orchestration interval based on activity levels, time of day, and strategic urgency.
    """
    def __init__(self):
        self.base_interval = 1800  # 30 minutes
        self.min_interval = 300   # 5 minutes (High activity)
        self.max_interval = 7200  # 2 hours (Rest period)

    def calculate_interval(self, pulse_data: Dict[str, Any]) -> int:
        """Determines the next pulse interval in seconds."""
        score = 0.5  # Neutral starting point
        
        # 1. Activity Multiplier (Current Runs)
        log_volume = pulse_data.get("memory_debt", {}).get("log_volume", 0)
        if log_volume > 50:
            score += 0.3
        elif log_volume > 20:
            score += 0.1
            
        # 2. Strategic Urgency (Blockers & Signals)
        blockers = pulse_data.get("blockers", [])
        if any(b.get("priority") == "High" for b in blockers):
            score += 0.4
        elif blockers:
            score += 0.2
            
        gmail_signals = pulse_data.get("gmail_signals", [])
        if gmail_signals:
            score += 0.2
            
        # 3. Time of Day (Circadian Rhythm)
        now = datetime.now().time()
        if time(9, 0) <= now <= time(18, 0):  # Working hours
            score += 0.1
        elif time(0, 0) <= now <= time(6, 0):  # Deep night
            score -= 0.3
            
        # 4. Map score to interval
        # Score ranges roughly from 0.0 to 1.5
        # Higher score = shorter interval
        if score >= 1.2:
            interval = self.min_interval
        elif score >= 0.8:
            interval = self.base_interval // 2
        elif score >= 0.4:
            interval = self.base_interval
        elif score >= 0.2:
            interval = self.base_interval * 2
        else:
            interval = self.max_interval
            
        logger.info(f"Attention Model calculated interval: {interval}s (Score: {score:.2f})")
        return interval
