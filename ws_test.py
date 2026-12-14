import asyncio
import websockets
import json

async def main():
    assessment_id = input("Assessment ID: ")

    uri = f"ws://127.0.0.1:8000/ws/assessments/{assessment_id}"

    async with websockets.connect(uri) as websocket:
        print("Connected to WebSocket")
        print("Waiting for events...")

        while True:
            message = await websocket.recv()
            data = json.loads(message)
            print(json.dumps(data, indent=2))

asyncio.run(main())