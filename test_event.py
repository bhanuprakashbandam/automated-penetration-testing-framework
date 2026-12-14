import asyncio
import pytest

from core.events import get_event_manager
from core.assessment_manager import AssessmentManager


@pytest.mark.asyncio
async def test():
    print("1. Starting")

    event_manager = get_event_manager()
    print("2. EventManager created")

    manager = AssessmentManager()
    print("3. AssessmentManager created")

    print("Same EventManager:", event_manager is manager.event_manager)

    queue = event_manager.subscribe("TEST-001")

    manager.publish_event(
        event_type="test_event",
        assessment_id="TEST-001",
        module="network_recon",
        status="RUNNING",
        progress=50,
        message="Test event"
    )

    event = await asyncio.wait_for(
        queue.get(),
        timeout=5
    )

    assert event["event_type"] == "test_event"
    assert event["assessment_id"] == "TEST-001"

    event_manager.unsubscribe("TEST-001", queue)