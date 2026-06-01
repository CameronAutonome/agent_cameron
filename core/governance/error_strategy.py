from __future__ import annotations
from enum import Enum, auto
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional, Dict, List
import json
import logging
from datetime import datetime

logger = logging.getLogger("ErrorStrategy")

class ErrorSeverity(Enum):
    LOW = auto()       # Minor annoyance, no impact on primary goal
    MEDIUM = auto()    # Degraded performance, but goal attainable
    HIGH = auto()      # Primary goal blocked, requires manual intervention
    CRITICAL = auto()  # Systemic failure, risk of data loss or total crash

class ErrorCategory(Enum):
    TRANSIENT = auto()    # Network glitch, temporary file lock (Retryable)
    LOGIC = auto()        # Bug in code, unexpected state (Needs Fix)
    ENVIRONMENT = auto() # Missing dependency, wrong config (Needs Setup)
    RESOURCE = auto()     # OOM, Disk full, API limit (Needs Scaling)
    COMPETENCE_GAP = auto() # System doesn't know how to do the task (Needs Learning)
    UNKNOWN = auto()      # Unclassified error

@dataclass
class ErrorContext:
    """Detailed context surrounding an error."""
    error_id: str
    message: str
    severity: ErrorSeverity
    category: ErrorCategory
    timestamp: str = ""
    module: str = ""
    function: str = ""
    exception: str = ""
    traceback: Optional[str] = None
    metadata: Dict[str, Any] = None

# Backward-compat alias: consumer code (e.g. core/workflows/orchestrator.py)
# uses the name ErrorEvent. Keep both names referring to the same type so the
# centralizer can be extended without churning call sites.
ErrorEvent = ErrorContext

class ErrorStrategy:
    """Centralized strategy for classifying and responding to system errors."""

    def __init__(self, repo_root: Any):
        self.repo_root = repo_root
        self.error_log_path = Path(repo_root) / "server" / "error_strategy_log.json"

    def classify(self, exception: Exception, module: str, function: str, metadata: Dict = None) -> ErrorContext:
        """Analyze an exception and assign severity and category."""
        # Default values
        severity = ErrorSeverity.MEDIUM
        category = ErrorCategory.UNKNOWN

        exc_type = type(exception).__name__
        msg = str(exception).lower()

        # Transient Errors
        if any(kw in msg for kw in ["timeout", "connection reset", "429", "temporary"]):
            category = ErrorCategory.TRANSIENT
            severity = ErrorSeverity.LOW

        # Competence Gaps
        elif any(kw in msg for kw in ["modulenotfounderror", "not implemented", "unknown intent", "routing error", "unsupported"]):
            category = ErrorCategory.COMPETENCE_GAP
            severity = ErrorSeverity.MEDIUM

        # Resource Errors
        elif any(kw in msg for kw in ["memoryerror", "disk full", "quota"]):
            category = ErrorCategory.RESOURCE
            severity = ErrorSeverity.HIGH

        # Logic/Critical Errors
        elif any(kw in msg for kw in ["critical", "corruption", "security"]):
            category = ErrorCategory.LOGIC
            severity = ErrorSeverity.CRITICAL

        else:
            category = ErrorCategory.LOGIC
            severity = ErrorSeverity.MEDIUM

        return ErrorContext(
            error_id=f"ERR-{int(datetime.now().timestamp())}",
            timestamp=datetime.now().isoformat(),
            module=module,
            function=function,
            exception=exc_type,
            message=str(exception),
            severity=severity,
            category=category,
            metadata=metadata or {}
        )

    def report_error(self, event: ErrorContext) -> None:
        """Consumer-facing reporter. Translates the legacy `context` kwarg
        used by core/workflows/orchestrator.py into the canonical `metadata`
        field. This is the only adapter in the file.
        """
        if event.metadata is None:
            event.metadata = {}
        self.log_error(event)

    def handle(self, context: ErrorContext) -> str:
        """Determine the action to take based on the error context."""
        if context.category == ErrorCategory.TRANSIENT:
            return "RETRY_WITH_BACKOFF"

        if context.severity == ErrorSeverity.CRITICAL:
            # No caller yet for HALT_AND_NOTIFY_ODIN. Per KISS, return LOG_AND_CONTINUE
            # so critical errors are at least persisted until a notifier is wired up.
            return "LOG_AND_CONTINUE"

        return "LOG_AND_CONTINUE"

    def log_error(self, context: ErrorContext):
        """Append the error context to the central error log (JSON Lines)."""
        record = {
            "error_id": context.error_id,
            "timestamp": context.timestamp,
            "module": context.module,
            "function": context.function,
            "exception": context.exception,
            "message": context.message,
            "severity": context.severity.name,
            "category": context.category.name,
            "traceback": context.traceback,
            "metadata": context.metadata or {},
        }
        try:
            self.error_log_path.parent.mkdir(parents=True, exist_ok=True)
            with self.error_log_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(record) + "\n")
        except OSError as exc:
            # Last-resort: don't let the logger itself crash the system.
            logger.error("Failed to persist error log entry: %s", exc)
