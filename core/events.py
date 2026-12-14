from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Dict, Any, Optional, List, Set, Callable
from core.module_registry import ModuleRegistry
from core.module_runner import ModuleRunner
import json
import threading
import asyncio
import logging

logger = logging.getLogger("SurakshaNetra.Events")


@dataclass
class AssessmentEvent:
    """
    Standardized event entity representing progress or state changes in an assessment.
    Decoupled from FastAPI and transport layers.
    """
    event_type: str  # assessment_started, module_started, progress, module_completed, module_failed, assessment_completed, assessment_failed, partial_completed
    assessment_id: str
    module: Optional[str] = None
    status: Optional[str] = None
    progress: Optional[int] = None
    message: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    data: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert event to dictionary."""
        payload = {
            "event": self.event_type,
            "event_type": self.event_type,
            "assessment_id": self.assessment_id,
            "module": self.module,
            "status": self.status,
            "progress": self.progress,
            "message": self.message,
            "timestamp": self.timestamp,
        }
        if self.data:
            payload["data"] = self.data
        return payload

    def to_json(self) -> str:
        """Convert event to JSON string."""
        return json.dumps(self.to_dict())

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AssessmentEvent":
        """Deserialize from dictionary."""
        return cls(
            event_type=data.get("event") or data.get("event_type", "unknown"),
            assessment_id=data.get("assessment_id", ""),
            module=data.get("module"),
            status=data.get("status"),
            progress=data.get("progress"),
            message=data.get("message"),
            timestamp=data.get("timestamp") or datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            data=data.get("data")
        )


class EventManager:
    """
    Thread-safe in-memory pub-sub event broker for SurakshaNetra assessments.
    Facilitates decoupling between AssessmentManager / modules and WebSocket / API consumers.
    """

    def __init__(self):
        self._lock = threading.Lock()
        self._subscribers: Dict[str, Set[asyncio.Queue]] = {}
        self._history: Dict[str, List[AssessmentEvent]] = {}
        self._progress_snapshots: Dict[str, Dict[str, Any]] = {}
        self._callbacks: List[Callable[[AssessmentEvent], None]] = []
        

        self.module_registry = ModuleRegistry()
        self.module_runner = ModuleRunner(self.module_registry)
    def subscribe(self, assessment_id: str) -> asyncio.Queue:
        """
        Subscribes an asyncio.Queue to receive events for a specific assessment.
        Must be called from an async context where the running event loop is active.
        """
        loop = asyncio.get_running_loop()
        queue: asyncio.Queue = asyncio.Queue()
        # Attach reference to loop on the queue for cross-thread dispatching
        setattr(queue, "_loop", loop)

        with self._lock:
            if assessment_id not in self._subscribers:
                self._subscribers[assessment_id] = set()
            self._subscribers[assessment_id].add(queue)

        return queue

    def unsubscribe(self, assessment_id: str, queue: asyncio.Queue):
        """Unsubscribe and clean up an asyncio.Queue."""
        with self._lock:
            if assessment_id in self._subscribers:
                self._subscribers[assessment_id].discard(queue)
                if not self._subscribers[assessment_id]:
                    del self._subscribers[assessment_id]

    def add_callback(self, callback: Callable[[AssessmentEvent], None]):
        """Register a synchronous event listener callback."""
        with self._lock:
            if callback not in self._callbacks:
                self._callbacks.append(callback)

    def remove_callback(self, callback: Callable[[AssessmentEvent], None]):
        """Remove a registered callback."""
        with self._lock:
            if callback in self._callbacks:
                self._callbacks.remove(callback)

    def publish(self, event: AssessmentEvent):
        """
        Thread-safe event publication. Can be invoked safely from synchronous background worker
        threads or asynchronous event loops.
        """
        assessment_id = event.assessment_id

        # 1. Update internal state & snapshots under lock
        with self._lock:
            if assessment_id not in self._history:
                self._history[assessment_id] = []
            self._history[assessment_id].append(event)
            # Keep last 50 events per assessment to prevent memory growth
            if len(self._history[assessment_id]) > 50:
                self._history[assessment_id] = self._history[assessment_id][-50:]

            # Update progress snapshot
            current_snap = self._progress_snapshots.get(assessment_id, {
                "assessment_id": assessment_id,
                "overall_progress": 0,
                "current_module": None,
                "modules": {}
            })
            if event.progress is not None:
                current_snap["overall_progress"] = event.progress
            if event.module:
                current_snap["current_module"] = event.module
                mod_state = current_snap["modules"].get(event.module, {"status": "PENDING", "progress": 0})
                if event.status:
                    mod_state["status"] = event.status
                if event.progress is not None:
                    mod_state["progress"] = event.progress
                current_snap["modules"][event.module] = mod_state

            self._progress_snapshots[assessment_id] = current_snap

            # Copy queues to dispatch outside lock
            target_queues = list(self._subscribers.get(assessment_id, set()))
            active_callbacks = list(self._callbacks)

        # 2. Fire registered synchronous callbacks
        for cb in active_callbacks:
            try:
                cb(event)
            except Exception as cb_err:
                logger.warning(f"Error in event callback: {cb_err}")

        # 3. Dispatch to async WebSocket queues
        event_dict = event.to_dict()
        for q in target_queues:
            loop = getattr(q, "_loop", None)
            try:
                if loop and loop.is_running():
                    loop.call_soon_threadsafe(q.put_nowait, event_dict)
                else:
                    q.put_nowait(event_dict)
            except Exception as q_err:
                logger.debug(f"Could not push event to queue: {q_err}")

    def get_history(self, assessment_id: str) -> List[AssessmentEvent]:
        """Retrieve recent events for an assessment."""
        with self._lock:
            return list(self._history.get(assessment_id, []))

    def get_progress_snapshot(self, assessment_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve latest in-memory progress snapshot for an assessment."""
        with self._lock:
            snap = self._progress_snapshots.get(assessment_id)
            return dict(snap) if snap else None

    def clear(self, assessment_id: Optional[str] = None):
        """Clear memory cache for assessment or entire broker."""
        with self._lock:
            if assessment_id:
                self._history.pop(assessment_id, None)
                self._progress_snapshots.pop(assessment_id, None)
                self._subscribers.pop(assessment_id, None)
            else:
                self._history.clear()
                self._progress_snapshots.clear()
                self._subscribers.clear()


# Global Singleton instance
_GLOBAL_EVENT_MANAGER: Optional[EventManager] = None
_INIT_LOCK = threading.Lock()


def get_event_manager() -> EventManager:
    """Retrieve global EventManager singleton."""
    global _GLOBAL_EVENT_MANAGER
    if _GLOBAL_EVENT_MANAGER is None:
        with _INIT_LOCK:
            if _GLOBAL_EVENT_MANAGER is None:
                _GLOBAL_EVENT_MANAGER = EventManager()
    return _GLOBAL_EVENT_MANAGER


__all__ = ["AssessmentEvent", "EventManager", "get_event_manager"]
