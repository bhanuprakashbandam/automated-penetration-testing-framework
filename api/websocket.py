from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from core.events import get_event_manager

router = APIRouter(tags=["WebSocket"])

event_manager = get_event_manager()


@router.websocket("/ws/assessments/{assessment_id}")
async def assessment_websocket(
    websocket: WebSocket,
    assessment_id: str
):
    await websocket.accept()

    queue = event_manager.subscribe(assessment_id)

    try:
        await websocket.send_json({
            "type": "connected",
            "assessment_id": assessment_id,
            "message": "Connected to assessment stream"
        })

        while True:
            event = await queue.get()

            await websocket.send_json({
                "type": event.get("event_type"),
                "assessment_id": event.get("assessment_id"),
                "module": event.get("module"),
                "status": event.get("status"),
                "progress": event.get("progress"),
                "message": event.get("message"),
                "timestamp": event.get("timestamp"),
                "data": event.get("data")
            })

    except WebSocketDisconnect:
        pass

    finally:
        event_manager.unsubscribe(
            assessment_id,
            queue
        )