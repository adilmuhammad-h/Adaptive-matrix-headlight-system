import cv2
import numpy as np
import websocket
import time

# ==============================
# SETTINGS
# ==============================
ESP32_STREAM_URL = "http://192.168.4.1:81/stream"   # ESP32-CAM
ESP32_WS_URL = "ws://192.168.137.44:81"             # ESP32 (CHANGE THIS)

ZONES = 8

LOWER_YELLOW = np.array([20, 70, 70])
UPPER_YELLOW = np.array([45, 255, 255])

MIN_AREA = 800

# ==============================
# CONNECT WEBSOCKET
# ==============================
try:
    ws = websocket.WebSocket()
    ws.connect(ESP32_WS_URL)
    print("✅ WebSocket Connected")
except:
    print("❌ WebSocket Connection Failed")
    exit()

# ==============================
# VIDEO STREAM
# ==============================
cap = cv2.VideoCapture(ESP32_STREAM_URL, cv2.CAP_FFMPEG)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

#cap=cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Cannot open ESP32-CAM stream!")
    exit()

print("✅ ESP32-CAM Stream Opened")

# ==============================
# MAIN LOOP
# ==============================
while True:

    ret, frame = cap.read()

    # Auto reconnect
    if not ret:
        print("⚠ Frame lost... reconnecting")
        cap.release()
        time.sleep(1)
        cap = cv2.VideoCapture(ESP32_STREAM_URL, cv2.CAP_FFMPEG)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        continue

    # Resize (faster processing)
    frame = cv2.resize(frame, (640, 480))
    h, w, _ = frame.shape

    # HSV conversion
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Yellow mask
    mask = cv2.inRange(hsv, LOWER_YELLOW, UPPER_YELLOW)

    # Noise removal
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    detected_zones = [0] * ZONES

    if contours:
        largest = max(contours, key=cv2.contourArea)
        area = cv2.contourArea(largest)

        if area > MIN_AREA:
            x, y, bw, bh = cv2.boundingRect(largest)
            cx = x + bw // 2

            # Draw
            cv2.rectangle(frame, (x, y), (x + bw, y + bh), (0, 255, 0), 2)
            cv2.circle(frame, (cx, y + bh // 2), 5, (0, 0, 255), -1)

            # Zone mapping
            zone_width = w // ZONES
            zone_index = min(cx // zone_width, ZONES - 1)
            detected_zones[zone_index] = 1

            cv2.putText(frame, f"Zone: {zone_index}", (10, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    # Split zones
    left = detected_zones[:4]
    right = detected_zones[4:]

    # Convert to command
    left_cmd = "".join(["0" if x == 1 else "1" for x in left])
    right_cmd = "".join(["0" if x == 1 else "1" for x in right])

    command = f"L{left_cmd}R{right_cmd}"

    # Send via WebSocket
    try:
        ws.send(command)
    except:
        print("⚠ Reconnecting WebSocket...")
        ws = websocket.WebSocket()
        ws.connect(ESP32_WS_URL)

    # Draw zones
    zone_width = w // ZONES
    for i in range(1, ZONES):
        xline = i * zone_width
        cv2.line(frame, (xline, 0), (xline, h), (255, 0, 0), 1)

    cv2.putText(frame, f"CMD: {command}", (10, 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)

    # Show
    cv2.imshow("ESP32-CAM Stream", frame)
    cv2.imshow("Mask", mask)

    # Exit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# ==============================
# CLEANUP
# ==============================
cap.release()
cv2.destroyAllWindows()
ws.close()

print("✅ Closed Successfully")