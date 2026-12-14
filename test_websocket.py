import websocket
import json
import time


url = "ws://127.0.0.1:8000/ws/assessments/TEST-001"

print("Connecting to WebSocket...")

try:
    ws = websocket.create_connection(url)

    print("Connected!")

    message = ws.recv()

    print("Received:")
    print(json.dumps(
        json.loads(message),
        indent=2
    ))

    print("Waiting for events...")

    while True:
        message = ws.recv()

        print("\nEVENT RECEIVED:")
        print(json.dumps(
            json.loads(message),
            indent=2
        ))

except KeyboardInterrupt:
    print("\nStopped by user")

except Exception as e:
    print("WebSocket Error:", e)

finally:
    try:
        ws.close()
    except:
        pass