import cv2
import numpy as np
import serial
import time

# ==============================
# SETTINGS
# ==============================
ESP32_STREAM_URL = "http://192.168.4.1:81/stream"
SERIAL_PORT = "COM20"
BAUD_RATE = 9600

ZONES = 8

# White light detection range
# (detect bright white headlights)
LOWER_WHITE = np.array([0, 0, 200])
UPPER_WHITE = np.array([180, 60, 255])

MIN_AREA = 80

# ==============================
# SERIAL SETUP
# ==============================
arduino = serial.Serial(SERIAL_PORT, BAUD_RATE)
time.sleep(2)

print("✅ Serial Connected:", SERIAL_PORT)

# ==============================
# VIDEO STREAM SETUP
# ==============================
cap = cv2.VideoCapture(ESP32_STREAM_URL, cv2.CAP_FFMPEG)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

# cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Cannot open ESP32-CAM stream!")
    exit()

print("✅ ESP32-CAM Stream Opened")

# ==============================
# MAIN LOOP
# ==============================
while True:

    ret, frame = cap.read()

    # ---- Auto Reconnect ----
    if not ret:
        print("⚠ Frame lost... reconnecting")
        cap.release()
        time.sleep(1)

        cap = cv2.VideoCapture(ESP32_STREAM_URL, cv2.CAP_FFMPEG)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        continue

    frame = cv2.resize(frame, (640, 480))
    frame = cv2.flip(frame, 1)

    h, w, _ = frame.shape

    # ==============================
    # WHITE LIGHT DETECTION
    # ==============================
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    mask = cv2.inRange(hsv, LOWER_WHITE, UPPER_WHITE)

    # Remove noise
    kernel = np.ones((5, 5), np.uint8)

    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    contours, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    detected_zones = [0] * ZONES

    centers = []

    # ==============================
    # FIND TWO WHITE LIGHTS
    # ==============================
    for cnt in contours:

        area = cv2.contourArea(cnt)

        if area > MIN_AREA:

            x, y, bw, bh = cv2.boundingRect(cnt)

            cx = x + bw // 2
            cy = y + bh // 2

            centers.append((cx, cy, area))

            # Draw contour box
            cv2.rectangle(
                frame,
                (x, y),
                (x + bw, y + bh),
                (0, 255, 0),
                2
            )

            cv2.circle(frame, (cx, cy), 5, (0, 0, 255), -1)

    # ==============================
    # PROCESS CENTER OF 2 LIGHTS
    # ==============================
    if len(centers) >= 2:

        # Sort by area (largest first)
        centers = sorted(centers, key=lambda c: c[2], reverse=True)

        # Take two brightest/largest lights
        (cx1, cy1, _) = centers[0]
        (cx2, cy2, _) = centers[1]

        # Midpoint between two headlights
        final_cx = (cx1 + cx2) // 2
        final_cy = (cy1 + cy2) // 2

        # Draw line between headlights
        cv2.line(frame, (cx1, cy1), (cx2, cy2), (255, 0, 255), 2)

        # Draw center point
        cv2.circle(frame, (final_cx, final_cy), 8, (0, 255, 255), -1)

        cv2.putText(
            frame,
            f"Center: {final_cx}",
            (10, 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 255),
            2
        )

        # ==============================
        # ZONE PROCESSING
        # ==============================
        zone_width = w // ZONES

        zone_index = min(final_cx // zone_width, ZONES - 1)

        detected_zones[zone_index] = 1

        cv2.putText(
            frame,
            f"Zone: {zone_index}",
            (10, 110),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

    # ==============================
    # SERIAL COMMAND
    # ==============================
    left = detected_zones[:4]
    right = detected_zones[4:]

    left_cmd = "".join(["0" if x == 1 else "1" for x in left])
    right_cmd = "".join(["0" if x == 1 else "1" for x in right])

    command = f"L{left_cmd}R{right_cmd}\n"

    arduino.write(command.encode())

    # ==============================
    # DRAW ZONES
    # ==============================
    zone_width = w // ZONES

    for i in range(1, ZONES):

        xline = i * zone_width

        cv2.line(
            frame,
            (xline, 0),
            (xline, h),
            (255, 0, 0),
            2
        )

    cv2.putText(
        frame,
        f"CMD: {command.strip()}",
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 0, 0),
        2
    )

    # ==============================
    # DISPLAY
    # ==============================
    cv2.imshow("ESP32-CAM Stream", frame)
    cv2.imshow("White Mask", mask)

    # Press Q to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# ==============================
# CLEANUP
# ==============================
cap.release()
cv2.destroyAllWindows()

arduino.close()

print("✅ Closed Successfully")