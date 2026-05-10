import cv2
import time
import mediapipe as mp
from gesture import classify, pinch_distance
from actions import trigger, trigger_swipe, scroll, zoom

# ── MediaPipe ─────────────────────────────────────────────────────────────────
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.6,
)
mp_draw = mp.solutions.drawing_utils

# ── Webcam ────────────────────────────────────────────────────────────────────
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH,  320)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)

# ── Constants ─────────────────────────────────────────────────────────────────
BUFFER_SIZE      = 9
COOLDOWN         = 1.5
SWIPE_THRESHOLD  = 0.12
SWIPE_COOLDOWN   = 1.0
SCROLL_THRESHOLD = 0.04   # how far index must move to trigger scroll
SCROLL_COOLDOWN  = 0.3    # seconds between scroll ticks
PINCH_THRESHOLD  = 0.03   # how much pinch distance must change for zoom
PINCH_COOLDOWN   = 0.6
FPS_LIMIT        = 0.05

# ── State ─────────────────────────────────────────────────────────────────────
gesture_buffer   = []
last_fired       = None
last_fired_time  = 0.0

swipe_start_x    = None
last_swipe_time  = 0.0

scroll_start_y   = None
last_scroll_time = 0.0

pinch_start_dist = None
last_pinch_time  = 0.0

frame_count      = 0
result           = None


def try_fire(gesture):
    global last_fired_time
    if time.time() - last_fired_time > COOLDOWN:
        trigger(gesture)
        last_fired_time = time.time()


print("Gesture Controller running. Press Q to quit.")
print("Emergency stop: move mouse to top-left corner.")
print()
print("Gestures:")
print("  FIST          = reset")
print("  OPEN PALM     = close tab")
print("  INDEX + up    = scroll up")
print("  INDEX + down  = scroll down")
print("  PINCH in      = zoom out")
print("  PINCH out     = zoom in")
print("  THREE + right = next tab")
print("  THREE + left  = prev tab")
print("  V SHAPE       = new tab")
print("  PINKY         = show all tabs")
print("  ROCK          = screenshot")
print("  THUMBS UP     = volume up")

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Camera read failed. Try VideoCapture(1).")
            break

        frame_count += 1
        frame = cv2.flip(frame, 1)

        # Run MediaPipe every other frame to save CPU
        if frame_count % 2 == 0:
            rgb    = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = hands.process(rgb)

        gesture = "UNKNOWN"

        if result and result.multi_hand_landmarks and result.multi_handedness:
            hl         = result.multi_hand_landmarks[0]
            hand_label = result.multi_handedness[0].classification[0].label
            lm         = hl.landmark
            mp_draw.draw_landmarks(frame, hl, mp_hands.HAND_CONNECTIONS)
            gesture    = classify(lm, hand_label)

            now = time.time()

            # ── Scroll: INDEX finger up/down movement ─────────────────────────
            if gesture == "INDEX":
                current_y = lm[8].y
                if scroll_start_y is None:
                    scroll_start_y = current_y
                else:
                    delta = current_y - scroll_start_y
                    if abs(delta) > SCROLL_THRESHOLD and now - last_scroll_time > SCROLL_COOLDOWN:
                        scroll("DOWN" if delta > 0 else "UP")
                        scroll_start_y   = current_y
                        last_scroll_time = now
            else:
                scroll_start_y = None

            # ── Swipe: THREE fingers left/right ───────────────────────────────
            if gesture == "THREE":
                current_x = lm[9].x
                if swipe_start_x is None:
                    swipe_start_x = current_x
                else:
                    delta = current_x - swipe_start_x
                    if abs(delta) > SWIPE_THRESHOLD and now - last_swipe_time > SWIPE_COOLDOWN:
                        trigger_swipe("SWIPE_RIGHT" if delta > 0 else "SWIPE_LEFT")
                        swipe_start_x   = current_x
                        last_swipe_time = now
            else:
                swipe_start_x = None

            # ── Pinch: zoom in/out ────────────────────────────────────────────
            if gesture == "UNKNOWN":
                dist = pinch_distance(lm)
                if pinch_start_dist is None:
                    pinch_start_dist = dist
                else:
                    delta = dist - pinch_start_dist
                    if abs(delta) > PINCH_THRESHOLD and now - last_pinch_time > PINCH_COOLDOWN:
                        zoom("IN" if delta > 0 else "OUT")
                        pinch_start_dist = dist
                        last_pinch_time  = now
            else:
                pinch_start_dist = None

        # ── Buffer + fire for static gestures ─────────────────────────────────
        if gesture not in ("THREE", "INDEX"):
            gesture_buffer.append(gesture)
            if len(gesture_buffer) > BUFFER_SIZE:
                gesture_buffer.pop(0)

            stable = (
                len(gesture_buffer) == BUFFER_SIZE and
                gesture_buffer.count(gesture) == BUFFER_SIZE
            )

            if stable:
                if gesture == "FIST":
                    last_fired = None
                elif gesture != "UNKNOWN" and gesture != last_fired:
                    try_fire(gesture)
                    last_fired = gesture

        # ── HUD ───────────────────────────────────────────────────────────────
        color = (0, 255, 100) if gesture not in ("UNKNOWN", "FIST") else (120, 120, 120)
        cv2.putText(frame, gesture, (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2, cv2.LINE_AA)

        cv2.imshow("Gesture Controller", frame)
        time.sleep(FPS_LIMIT)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

finally:
    cap.release()
    cv2.destroyAllWindows()
    print("Stopped.")